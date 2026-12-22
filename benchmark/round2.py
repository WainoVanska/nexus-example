"""Round 2: finding the branch, and tasks that need two branches.

Usage: python benchmark/round2.py make <folder>
       python benchmark/round2.py score <folder>
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from make_prompts import AREAS, GLOBAL, GLOBAL_RULES, TOPICS, area_rules, long_file, section, topic_rules
from score import checks, foreign

AREA_INFO = {"kitchen": ("food", "cooking and serving food"), "service": ("customers", "serving people at the tables"),
             "website": ("site", "texts on our web pages"), "events": ("shows", "concerts, classes and other events"),
             "delivery": ("couriers", "orders taken to the customer"), "training": ("onboarding", "teaching the staff"),
             "suppliers": ("wholesale", "companies we buy from"), "social": ("posts", "Instagram and other channels"),
             "shop": ("retail", "beans, mugs and other things to take home"), "cleaning": ("hygiene", "keeping the place clean")}
TOPIC_INFO = {"mornings": "before noon", "evenings": "after 17", "weekends": "Saturday and Sunday",
              "holidays": "public holidays and Christmas", "groups": "parties of eight or more"}

# (everyday request, the topics it needs)
REQUESTS = [
    ("What do we tell a new barista who starts with the 7 am shift?", ["training/mornings"]),
    ("Write an Instagram caption for Saturday's pancakes.", ["social/weekends"]),
    ("A class of 20 pupils wants to sit down for lunch. How do we seat them?", ["service/groups"]),
    ("Who mops the floor once we have closed at nine?", ["cleaning/evenings"]),
    ("Can a bike bring my order on Sunday?", ["delivery/weekends"]),
    ("Add our Christmas opening times to the home page.", ["website/holidays"]),
    ("The flour truck comes at 6 am. What should be ready?", ["suppliers/mornings"]),
    ("Plan the menu for a company dinner of 15.", ["kitchen/groups"]),
    ("We are selling gift boxes with mugs for Christmas.", ["shop/holidays"]),
    ("Set up the stage for tonight's jazz trio at eight.", ["events/evenings"]),
    ("Which eggs go on the plate at breakfast?", ["kitchen/mornings"]),
    ("Someone wants to buy a bag of beans on Sunday.", ["shop/weekends"]),
    ("Is the dairy open on Independence Day, or do we order earlier?", ["suppliers/holidays"]),
    ("Teach the night shift how to lock up.", ["training/evenings"]),
    ("A pottery class for ten people.", ["events/groups"]),
    ("Take 12 lunch boxes to an office across town.", ["delivery/groups"]),
    ("Post a photo of tonight's soup, and tell the cook how to plate it.", ["social/evenings", "kitchen/evenings"]),
    ("Saturday brunch: a text for the web page and a plan for who waits on the tables.", ["website/weekends", "service/weekends"]),
    ("Wipe down the counters and take in the milk delivery before we open.", ["cleaning/mornings", "suppliers/mornings"]),
    ("A Christmas concert, and an Instagram post about it.", ["events/holidays", "social/holidays"]),
]
PAIRS = [((0, 0), (3, 1), "breakfast plates", "a jazz night"), ((1, 2), (2, 2), "a brunch table", "an online brunch menu"),
         ((4, 4), (0, 4), "lunch boxes for an office", "a group dinner"), ((7, 3), (8, 3), "a photo contest", "a gift box"),
         ((9, 1), (5, 0), "a cleaning day for volunteers", "a barista course"), ((6, 0), (4, 1), "a farm visit", "evening deliveries")]


def index(described):
    lines = []
    for area in AREAS:
        for topic in TOPICS:
            other, about = AREA_INFO[area]
            lines.append(f"- {area}/{topic}" + (f" — \"{other}\" — {about}, {TOPIC_INFO[topic]}" if described else ""))
    return "\n".join(lines)


def two_branches(a, b):
    parts = [section("global", GLOBAL_RULES)]
    for i in dict.fromkeys([a[0], b[0]]):
        parts.append(section(AREAS[i], area_rules(i)[1]))
    return "\n\n".join(parts + [section(f"{AREAS[i]}/{TOPICS[j]}", topic_rules(i, j)[1]) for i, j in (a, b)])


def make(folder):
    (folder / "prompts").mkdir(parents=True, exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    key, names = {}, random.Random(2)
    for setup, described, repeat in [("names only", False, 1), ("names only", False, 2), ("described", True, 1), ("described", True, 2)]:
        order = list(range(len(REQUESTS)))
        names.shuffle(order)
        name = f"{names.getrandbits(32):08x}"
        text = ("Below is a list of a café's rule topics and then 20 requests. For each request, choose the topic whose "
                "rules are needed. Choose two only if the request clearly has two different jobs.\n"
                "Answer with 20 lines like `1: area/topic` or `1: area/topic, area/topic` and nothing else.\n\n"
                f"{index(described)}\n\nRequests:\n" + "\n".join(f"{n}. {REQUESTS[r][0]}" for n, r in enumerate(order, 1)) + "\n")
        (folder / "prompts" / f"{name}.txt").write_text(text, encoding="utf-8")
        key[name] = {"test": "find", "setup": setup, "order": order, "words": len(index(described).split())}
    everything = long_file(10, 5)
    for a, b, first, second in PAIRS:
        for setup, rules in (("two branches", two_branches(a, b)), ("long300", everything)):
            name = f"{names.getrandbits(32):08x}"
            topics = [f"{AREAS[i]}/{TOPICS[j]}" for i, j in (a, b)]
            text = ("You write short texts for a café.\n\nFollow the rules of each notice's own topic: global, then the area, "
                    "then the topic itself. If two rules disagree, the more specific one wins.\n\n" + rules +
                    f"\n\nTask: write two separate customer notices in English, with a line of ===== between them.\n"
                    f"Notice 1, topic {topics[0]}: {first}.\nNotice 2, topic {topics[1]}: {second}.\n"
                    "Both start on the fifth of March 2027 at half past two in the afternoon and cost four and a half euros. "
                    "Say the date, the time and the price as numbers. Each notice has a list of exactly three things the customer gets.\n")
            (folder / "prompts" / f"{name}.txt").write_text(text, encoding="utf-8")
            want = [{**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]} for i, j in (a, b)]
            key[name] = {"test": "two", "setup": setup, "want": want, "words": len(rules.split())}
    (folder / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


def score(folder):
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    find, two, misses = defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0, 0, 0]), []
    for name, info in key.items():
        text = (folder / "answers" / f"{name}.txt").read_text(encoding="utf-8")
        if info["test"] == "find":
            answers = dict(line.split(":", 1) for line in text.splitlines() if ":" in line)
            row = find[info["setup"]]
            row[2] = info["words"]
            for n, r in enumerate(info["order"], 1):
                got = {t.strip(" `") for t in answers.get(str(n), "").split(",")}
                row[0] += 1
                row[1] += got == set(REQUESTS[r][1])
                if got != set(REQUESTS[r][1]):
                    misses.append(f"{info['setup']}: {REQUESTS[r][0]} -> {', '.join(sorted(got))}")
        else:
            notices = (text.split("=====") + ["", ""])[:2]
            row = two[info["setup"]]
            row[4] = info["words"]
            for notice, want, other in zip(notices, info["want"], reversed(info["want"])):
                result = checks(notice, want)
                row[0] += len(result)
                row[1] += sum(result.values())
                row[2] += all(result.values())
                row[3] += foreign(notice, want)
                misses += [f"{info['setup']} {name}: {check}" for check, ok in result.items() if not ok]
    print("| Index | Right topics | Words read |\n|---|---|---|")
    for setup, (n, ok, words) in find.items():
        print(f"| {setup} | {ok}/{n} ({ok / n:.0%}) | {words} |")
    print("\n| Setup | Rules followed | Perfect notices | Wrong-branch rules used | Words of rules read |\n|---|---|---|---|---|")
    for setup, (n, ok, perfect, wrong, words) in two.items():
        print(f"| {setup} | {ok}/{n} ({ok / n:.0%}) | {perfect}/{n // 11} | {wrong} | {words} |")
    print("\nMisses:\n" + ("\n".join(misses) or "none"))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]](Path(sys.argv[2]))
