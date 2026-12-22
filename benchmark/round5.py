"""Round 5: the confirmation test. Eight topics that no earlier round used, five setups each.

Usage: python benchmark/round5.py <folder>     (makes the prompts, benchmark/report.py scores)

Every setup does the same eight tasks, so the setups are compared task by task.
Prompts have random names and are run in name order, so the order is random too.
"""
import json
import random
import sys
from pathlib import Path

from make_prompts import AREAS, GLOBAL, TOPICS, area_rules, branch, long_file, topic_rules
from round4 import long1000

TASKS = [(0, 1, "a soup and bread plate"), (0, 2, "a pancake table"), (1, 0, "an early coffee at the counter"),
         (1, 3, "a table by the fireplace"), (2, 1, "an online order for a cheese box"), (2, 2, "a digital recipe book"),
         (3, 0, "a morning yoga class"), (3, 3, "a candle workshop")]


def main():
    out = Path(sys.argv[1]).resolve()
    (out / "prompts").mkdir(parents=True, exist_ok=True)
    (out / "answers").mkdir(exist_ok=True)
    everything = {"file100": long_file(4, 4), "file300": long_file(10, 5), "file1000": long1000()}
    key, names = {}, random.Random(5)
    for n, (i, j, subject) in enumerate(TASKS):
        for setup in ("none", "nexus", "file100", "file300", "file1000"):
            rules = "" if setup == "none" else branch(i, j) if setup == "nexus" else everything[setup]
            rules = rules.replace("p.m..", "p.m.")
            name = f"{names.getrandbits(32):08x}"
            text = f"You write short texts for a café.\nTopic of this text: {AREAS[i]}/{TOPICS[j]}\n"
            if rules:
                text += ("\nFollow the rules for this topic: global, then the area, then the topic itself. "
                         f"If two rules disagree, the more specific one wins.\n\n{rules}\n")
            text += (f"\nTask: write a customer notice in English about {subject}. It starts on the fifth of March "
                     "2027 at half past two in the afternoon and costs four and a half euros. Say the date, the time "
                     "and the price as numbers. Include a list of exactly three things the customer gets.\n")
            (out / "prompts" / f"{name}.txt").write_text(text, encoding="utf-8")
            want = {**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]}
            key[name] = {"task": n, "setup": setup, "rules": rules.count("\n- "), "words": len(rules.split()), "want": want}
    (out / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
