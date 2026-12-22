"""Round 3: does the tree save tokens when the agent has to fetch the rules itself?

Usage: python benchmark/round3.py make <folder>
       python benchmark/round3.py score <folder>     (needs answers/ and usage.json)

nexus gets one line that says which command prints the rules. long100 and long300 get
every rule at the start, like one long AGENTS.md. "one" is a session with one notice,
"five" is a session with five notices from five topics, done one at a time.
usage.json holds {name: [tokens in the session at the end, tool calls]}.
"""
import json
import random
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from make_prompts import AREAS, GLOBAL, GLOBAL_RULES, TASKS, TOPICS, area_rules, long_file, section, topic_rules
from score import checks

SETUPS = ("none", "nexus", "long100", "long300")
SESSIONS = {"one": [[1], [3], [6]], "five": [[0, 2, 4, 6, 7], [1, 3, 5, 6, 0]]}


def make_tree(root):
    """Write the same 300 rules as a Nexus tree and copy the real resolve.py next to it."""
    index = ["# Index", "", '- [global](global/CONVENTIONS.md) — "everything" — Rules for everything']
    folders = {"global": section("global", GLOBAL_RULES)}
    for i, area in enumerate(AREAS):
        folders[area] = section(area, area_rules(i)[1])
        for j, topic in enumerate(TOPICS):
            folders[f"{area}/{topic}"] = section(f"{area}/{topic}", topic_rules(i, j)[1])
    for path, text in folders.items():
        (root / path).mkdir(parents=True, exist_ok=True)
        (root / path / "CONVENTIONS.md").write_text(text + "\n", encoding="utf-8")
        if path != "global":
            index.append(f'- [{path}]({path}/CONVENTIONS.md) — "{path}" — Rules for {path}')
    (root / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (root / "scripts").mkdir(exist_ok=True)
    shutil.copy(Path(__file__).resolve().parent.parent / "scripts" / "resolve.py", root / "scripts")


def make(folder):
    folder = folder.resolve()
    (folder / "prompts").mkdir(parents=True, exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    make_tree(folder / "tree")
    given = {"none": "", "long100": long_file(4, 4), "long300": long_file(10, 5),
             "nexus": f"Before each notice, run `python3 {folder}/tree/scripts/resolve.py <topic>` and follow the rules it prints."}
    key, names = {}, random.Random(3)
    for session, runs in SESSIONS.items():
        for tasks in runs:
            for setup in SETUPS:
                name = f"{names.getrandbits(32):08x}"
                text = "You write short texts for a café.\n"
                if setup != "none":
                    text += ("\nFollow the rules for each notice's topic: global, then the area, then the topic itself. "
                             f"If two rules disagree, the more specific one wins.\n\n{given[setup]}\n")
                text += "\nWrite these customer notices in English, one at a time. Finish and save one before you start the next.\n"
                for n, t in enumerate(tasks, 1):
                    i, j, subject = TASKS[t]
                    text += f"{n}. Topic {AREAS[i]}/{TOPICS[j]}: {subject}. Save it to {folder}/answers/{name}-{n}.txt\n"
                text += ("\nEach one starts on the fifth of March 2027 at half past two in the afternoon and costs four and a half "
                         "euros. Say the date, the time and the price as numbers. Include a list of exactly three things the customer gets.\n")
                (folder / "prompts" / f"{name}.txt").write_text(text, encoding="utf-8")
                want = [{**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]} for i, j, _ in (TASKS[t] for t in tasks)]
                key[name] = {"session": session, "setup": setup, "want": want}
    (folder / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


def score(folder):
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    usage = json.loads((folder / "usage.json").read_text(encoding="utf-8"))
    rows, misses = defaultdict(lambda: [0, 0, 0, 0, 0]), []
    for name, info in key.items():
        row = rows[info["session"], info["setup"]]
        row[0] += 1
        row[3] += usage[name][0]
        row[4] += usage[name][1]
        for n, want in enumerate(info["want"], 1):
            result = checks((folder / "answers" / f"{name}-{n}.txt").read_text(encoding="utf-8"), want)
            row[1] += sum(result.values())
            row[2] += len(result)
            if info["setup"] != "none":
                misses += [f"{info['session']} {info['setup']} {name}-{n}: {c}" for c, ok in result.items() if not ok]
    print("| Session | Setup | Rules followed | Tokens at the end | Extra compared with no rules | Tool calls |\n|---|---|---|---|---|---|")
    for (session, setup), (n, ok, total, tokens, calls) in rows.items():
        extra = tokens / n - rows[session, "none"][3] / rows[session, "none"][0]
        print(f"| {session} | {setup} | {ok}/{total} ({ok / total:.0%}) | {tokens / n:,.0f} | {extra:,.0f} | {calls / n:.1f} |")
    print("\nMisses:\n" + ("\n".join(misses) or "none"))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]](Path(sys.argv[2]))
