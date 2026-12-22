"""Build the benchmark: made-up café rules, eight writing tasks and four setups.

Usage: python benchmark/make_prompts.py <output folder>

Setups: none (no rules), branch (only the rules on the topic's path),
long100 and long300 (all rules in one file, about 100 and 300 of them).
Prompt files get random names, so the one who answers can't see the setup.
"""
import json
import random
import sys
from pathlib import Path

AREAS = ["kitchen", "service", "website", "events", "delivery", "training", "suppliers", "social", "shop", "cleaning"]
TOPICS = ["mornings", "evenings", "weekends", "holidays", "groups"]
DATES = ["2027-03-05", "05.03.2027", "5 March 2027", "Mar 5, 2027"]
PRICES = ["EUR 4.50", "4,50 €", "€4.50", "4.50 euros"]
TIMES = ["14:30", "14.30", "2:30 pm", "2.30 p.m."]
BULLETS = ["-", "*", "•", "+"]
BANNED = ["fresh", "delicious", "new", "special", "best"]
PHRASES = ["Ask us about allergens", "Bring your own cup", "Cards are welcome", "Dogs may come in",
           "Tables can be reserved", "Wifi is free", "Please keep your receipt", "Lost items are kept for a week",
           "Tap water is free", "The lift is on the left"]
LIMITS = [60, 70, 80, 90]

GLOBAL = {"date": DATES[0], "price": PRICES[0], "time": TIMES[0], "limit": 100}
GLOBAL_RULES = ["Never use exclamation marks.", "Mention the name Café Example once.",
                f"Write dates like {DATES[0]}.", f"Write prices like {PRICES[0]}.",
                f"Write times like {TIMES[0]}.", "Use at most 100 words."]


def area_rules(i):
    values = {"price": PRICES[1 + i % 3], "phrase": PHRASES[i], "banned": BANNED[i % 5], "date": DATES[1 + i % 3]}
    return values, [f"Write prices like {values['price']}.", f"Include the sentence: {values['phrase']}.",
                    f"Never use the word \"{values['banned']}\".", f"Write dates like {values['date']}."]


def topic_rules(i, j):
    code = f"{AREAS[i][:2].upper()}-{17 + 13 * i + 7 * j}"
    values = {"first": f"{AREAS[i].capitalize()} note {code}", "last": f"Checked by {code}",
              "bullet": BULLETS[(i + j) % 4], "time": TIMES[1 + (i + j) % 3], "limit": LIMITS[(i + 2 * j) % 4]}
    return values, [f"The first line is: {values['first']}", f"The last line is: {values['last']}",
                    f"Start list items with {values['bullet']}", f"Write times like {values['time']}.",
                    f"Use at most {values['limit']} words."]


def section(name, rules):
    return f"## {name}\n" + "\n".join(f"- {rule}" for rule in rules)


def branch(i, j):
    return "\n\n".join([section("global", GLOBAL_RULES), section(AREAS[i], area_rules(i)[1]),
                        section(f"{AREAS[i]}/{TOPICS[j]}", topic_rules(i, j)[1])])


def long_file(areas, topics):
    parts = [section("global", GLOBAL_RULES)]
    for i in range(areas):
        parts.append(section(AREAS[i], area_rules(i)[1]))
        parts += [section(f"{AREAS[i]}/{TOPICS[j]}", topic_rules(i, j)[1]) for j in range(topics)]
    return "\n\n".join(parts)


# Dates, prices and times are spelled out so that the task never shows the right format.
TASKS = [(0, 0, "breakfast plates"), (0, 3, "cakes to order"), (1, 1, "a quiet reading corner"), (1, 2, "a brunch table"),
         (2, 0, "an online coffee subscription"), (2, 3, "a gift card"), (3, 1, "a jazz night"), (3, 2, "a baking class")]


def main():
    out = Path(sys.argv[1])
    (out / "prompts").mkdir(parents=True, exist_ok=True)
    (out / "answers").mkdir(exist_ok=True)
    rules = {"long100": long_file(4, 4), "long300": long_file(10, 5)}
    key, names = {}, random.Random(20261222)
    for n, (i, j, subject) in enumerate(TASKS):
        for setup in ("none", "branch", "long100", "long300"):
            text = "" if setup == "none" else branch(i, j) if setup == "branch" else rules[setup]
            head = f"You write short texts for a café.\nTopic of this text: {AREAS[i]}/{TOPICS[j]}\n"
            if text:
                head += ("\nFollow the rules for this topic: global, then the area, then the topic itself. "
                         f"If two rules disagree, the more specific one wins.\n\n{text}\n")
            task = (f"\nTask: write a customer notice in English about {subject}. It starts on the fifth of March "
                    "2027 at half past two in the afternoon and costs four and a half euros. Say the date, the time "
                    "and the price as numbers. Include a list of exactly three things the customer gets.\n")
            name = f"{names.getrandbits(32):08x}"
            (out / "prompts" / f"{name}.txt").write_text(head + task, encoding="utf-8")
            effective = {**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]}
            key[name] = {"task": n, "setup": setup, "rules": text.count("\n- "), "words": len(text.split()), "want": effective}
    (out / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
