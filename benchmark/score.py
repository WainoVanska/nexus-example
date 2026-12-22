"""Score the answers. No AI is involved in the scoring.

Usage: python benchmark/score.py <folder made by make_prompts.py>
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from make_prompts import AREAS, BULLETS, DATES, PHRASES, PRICES, TIMES, TOPICS, topic_rules


def has(text, value):
    return re.search(rf"(?<![\w.,:]){re.escape(value)}(?![\w])", text) is not None


def only(text, wanted, options):
    """The wanted format is used and none of the other formats is."""
    return has(text, wanted) and not any(has(text, o) for o in options if o != wanted and o not in wanted)


def checks(text, want):
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()] or [""]
    bullets = [line[0] for line in lines if re.match(r"([-*•+]|\d+[.)])\s", line)]
    return {
        "no exclamation marks": "!" not in text,
        "café name once": text.count("Café Example") == 1,
        "date format": only(text, want["date"], DATES),
        "price format": only(text, want["price"], PRICES),
        "time format": only(text, want["time"], TIMES),
        "required sentence": want["phrase"].lower() in text.lower(),
        "banned word": re.search(rf"\b{want['banned']}\b", text, re.I) is None,
        "first line": lines[0] == want["first"],
        "last line": lines[-1].rstrip(".") == want["last"],
        "list marker": len(bullets) == 3 and set(bullets) == {want["bullet"]},
        "word limit": len(text.split()) <= want["limit"],
    }


def foreign(text, want):
    """Rules that belong to another topic or area but were used anyway."""
    codes = {topic_rules(i, j)[0][k] for i in range(len(AREAS)) for j in range(len(TOPICS)) for k in ("first", "last")}
    codes -= {want["first"], want["last"]}
    return sum(code in text for code in codes) + sum(p.lower() in text.lower() for p in PHRASES if p != want["phrase"])


def main():
    folder = Path(sys.argv[1])
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    total, failed = defaultdict(lambda: [0, 0, 0, 0, 0]), defaultdict(lambda: defaultdict(int))
    for name, info in key.items():
        file = folder / "answers" / f"{name}.txt"
        if not file.exists():
            print(f"missing answer: {name} ({info['setup']})")
            continue
        text = file.read_text(encoding="utf-8")
        result = checks(text, info["want"])
        row = total[info["setup"]]
        row[0] += 1
        row[1] += sum(result.values())
        row[2] += all(result.values())
        row[3] += foreign(text, info["want"])
        row[4] += info["words"]
        for check, ok in result.items():
            failed[info["setup"]][check] += not ok
    print("| Setup | Texts | Rules followed | Perfect texts | Wrong-branch rules used | Words of rules read |\n|---|---|---|---|---|---|")
    for setup in ("none", "branch", "long100", "long300"):
        n, ok, perfect, wrong, words = total[setup]
        if n:
            print(f"| {setup} | {n} | {ok}/{11 * n} ({ok / (11 * n):.0%}) | {perfect}/{n} | {wrong} | {words // n} |")
    for setup, counts in failed.items():
        print(f"\n{setup} failed: " + (", ".join(f"{c} {k}" for c, k in counts.items() if k) or "nothing"))


if __name__ == "__main__":
    main()
