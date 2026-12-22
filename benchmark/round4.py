"""Round 4: does it keep saving tokens when the rules grow?

Usage: python benchmark/round4.py make <folder>
       python benchmark/round4.py score <folder>     (needs answers/ and usage.json)

start: the branches the session needs are in the context from the start, shared levels once.
long1000: all of about 1,000 rules are in the context from the start.
Tasks and wording are the same as in round 3, so its results are the comparison.
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from make_prompts import AREAS, GLOBAL, GLOBAL_RULES, TASKS, TOPICS, area_rules, long_file, section, topic_rules
from round3 import SESSIONS
from score import checks


def branches(tasks):
    parts = {"global": GLOBAL_RULES}
    for i, j, _ in (TASKS[t] for t in tasks):
        parts[AREAS[i]] = area_rules(i)[1]
        parts[f"{AREAS[i]}/{TOPICS[j]}"] = topic_rules(i, j)[1]
    return "\n\n".join(section(name, rules) for name, rules in parts.items())


def long1000():
    """The 300 real rules plus the same kind of rules for 24 more areas."""
    parts = [long_file(10, 5)]
    for n in range(10, 34):
        i = n % 10
        parts.append(section(f"branch-{n}", area_rules(i)[1]))
        for j, topic in enumerate(TOPICS):
            rules = [rule.replace(AREAS[i].capitalize(), f"Branch {n}").replace(f"{AREAS[i][:2].upper()}-", f"B{n}-")
                     for rule in topic_rules(i, j)[1]]
            parts.append(section(f"branch-{n}/{topic}", rules))
    return "\n\n".join(parts)


def make(folder):
    folder = folder.resolve()
    (folder / "prompts").mkdir(parents=True, exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    key, names, everything = {}, random.Random(4), long1000()
    for session, runs in SESSIONS.items():
        for tasks in runs:
            for setup, rules in (("start", branches(tasks)), ("long1000", everything)):
                name = f"{names.getrandbits(32):08x}"
                text = ("You write short texts for a café.\n\nFollow the rules for each notice's topic: global, then the area, then the "
                        f"topic itself. If two rules disagree, the more specific one wins.\n\n{rules}\n"
                        "\nWrite these customer notices in English, one at a time. Finish and save one before you start the next.\n")
                for n, t in enumerate(tasks, 1):
                    i, j, subject = TASKS[t]
                    text += f"{n}. Topic {AREAS[i]}/{TOPICS[j]}: {subject}. Save it to {folder}/answers/{name}-{n}.txt\n"
                text += ("\nEach one starts on the fifth of March 2027 at half past two in the afternoon and costs four and a half "
                         "euros. Say the date, the time and the price as numbers. Include a list of exactly three things the customer gets.\n")
                (folder / "prompts" / f"{name}.txt").write_text(text, encoding="utf-8")
                want = [{**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]} for i, j, _ in (TASKS[t] for t in tasks)]
                key[name] = {"session": session, "setup": setup, "rules": rules.count("\n- "), "words": len(rules.split()), "want": want}
    (folder / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


def score(folder):
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    usage = json.loads((folder / "usage.json").read_text(encoding="utf-8"))
    old = Path(__file__).parent / "run3"
    old_key, old_usage = (json.loads((old / f"{f}.json").read_text(encoding="utf-8")) for f in ("key", "usage"))
    base = {}
    for session in SESSIONS:
        tokens = [old_usage[n][0] for n, info in old_key.items() if (info["session"], info["setup"]) == (session, "none")]
        base[session] = sum(tokens) / len(tokens)
    rows, misses = defaultdict(lambda: [0, 0, 0, 0, 0, 0]), []
    for name, info in key.items():
        row = rows[info["session"], info["setup"]]
        row[0] += 1
        row[3] += usage[name][0]
        row[4] += usage[name][1]
        row[5] += info["words"]
        for n, want in enumerate(info["want"], 1):
            result = checks((folder / "answers" / f"{name}-{n}.txt").read_text(encoding="utf-8"), want)
            row[1] += sum(result.values())
            row[2] += len(result)
            misses += [f"{info['session']} {info['setup']} {name}-{n}: {c}" for c, ok in result.items() if not ok]
    print("| Session | Setup | Rules followed | Words of rules | Extra tokens in context | Tool calls |\n|---|---|---|---|---|---|")
    for (session, setup), (n, ok, total, tokens, calls, words) in rows.items():
        print(f"| {session} | {setup} | {ok}/{total} ({ok / total:.0%}) | {words // n:,} | {tokens / n - base[session]:,.0f} | {calls / n:.1f} |")
    print("\nMisses:\n" + ("\n".join(misses) or "none"))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]](Path(sys.argv[2]))
