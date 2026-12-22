"""Set up your own rules and connect them to your projects.

Usage: python scripts/nexus.py start                    removes the café example, tests and benchmark
       python scripts/nexus.py add work/reports --names "report, memo" --about "Weekly reports"
       python scripts/nexus.py connect report ../my-project
       python scripts/nexus.py connect report ../my-project --local     (only for you, not in Git)
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

from resolve import ROOT, branch, find, import_line, topics

EXAMPLE = ["kitchen", "service", "website", "benchmark", "docs", "tests", ".github/workflows/tests.yml",
           "inbox/2026-12-22-smaller-pastries.md"]
BEGIN, END = "<!-- nexus: start -->", "<!-- nexus: end -->"
INDEX = """# Index

Find your topic here, then read only the CONVENTIONS.md files on its path, from top to bottom.

Format: link — other names — description

- [global](global/CONVENTIONS.md) — "everything" — Rules for everything
"""
README = """# My rules

Rules for AI agents as a tree. Made with [nexus-rules](https://github.com/WainoVanska/nexus-rules).

```
python scripts/nexus.py add work/reports --names "report, memo" --about "Weekly reports"
python scripts/nexus.py connect report ../my-project
python scripts/check.py
```
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def start():
    if not (ROOT / "kitchen").exists():
        sys.exit("The example is already gone.")
    for name in EXAMPLE:
        path = ROOT / name
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink(missing_ok=True)
    write(ROOT / "INDEX.md", INDEX)
    write(ROOT / "README.md", README)
    write(ROOT / "global" / "CONVENTIONS.md", "# Global\n\n- Write your first rule here.\n")
    print("The example is gone. Write the rules that apply everywhere in global/CONVENTIONS.md.")


def add(path, names, about):
    path = path.strip("/").lower()
    if not re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)*", path):
        sys.exit("Use letters, numbers and hyphens in the path, for example work/reports.")
    known = dict(topics())
    if path in known:
        sys.exit(f"{path} already exists.")
    wanted = {name.strip().casefold() for name in names.split(",") if name.strip()}
    taken = {name for used in known.values() for name in used}
    if wanted & taken:
        sys.exit(f"Already used by another topic: {', '.join(sorted(wanted & taken))}")
    lines = (ROOT / "INDEX.md").read_text(encoding="utf-8").rstrip().splitlines()
    parts = path.split("/")
    for depth in range(1, len(parts) + 1):
        folder = "/".join(parts[:depth])
        if folder in known:
            continue
        title = parts[depth - 1].replace("-", " ").capitalize()
        last = depth == len(parts)
        quoted = ", ".join(f'"{name}"' for name in sorted(wanted)) if last else ""
        line = f"{'  ' * (depth - 1)}- [{folder}]({folder}/CONVENTIONS.md) — {quoted} — {(about if last else '') or title}"
        # Goes under its parent, after the topics that are already there.
        parent = "/".join(parts[:depth - 1])
        places = [n for n, text in enumerate(lines) if parent and re.match(rf"\s*- \[{re.escape(parent)}[\]/]", text)]
        lines.insert(places[-1] + 1 if places else len(lines), line)
        file = ROOT / folder / "CONVENTIONS.md"
        if not file.exists():
            write(file, f"# {title}\n\n- Write a rule here.\n")
        print(f"Added {folder}/CONVENTIONS.md")
    write(ROOT / "INDEX.md", "\n".join(lines) + "\n")


def connect(queries, project, local):
    project = Path(project).expanduser().resolve()
    if not project.is_dir():
        sys.exit(f"No such folder: {project}")
    folders = dict.fromkeys(folder for query in queries.split(",") for folder in branch(find(query)))
    file = project / ("CLAUDE.local.md" if local else "CLAUDE.md")
    block = [BEGIN, *(import_line(folder) for folder in folders), END]
    old = file.read_text(encoding="utf-8") if file.exists() else ""
    if BEGIN in old and END in old:
        before, rest = old.split(BEGIN, 1)
        new = before + "\n".join(block) + rest.split(END, 1)[1]
    else:
        # Claude Code skips AGENTS.md when there is a CLAUDE.md, so keep it loaded.
        if (project / "AGENTS.md").exists() and not (project / "CLAUDE.md").exists() and "@AGENTS.md" not in old:
            block.insert(0, "@AGENTS.md\n")
        new = (old.rstrip() + "\n\n" if old.strip() else "") + "\n".join(block) + "\n"
    write(file, new)
    print(f"Connected {', '.join(folders)} to {file}")
    if local:
        print("Add CLAUDE.local.md to the project's .gitignore.")
    print("Claude Code asks once if it may read the files. Say yes, then check with /context.")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Set up your own rules and connect them to your projects.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("start", help="remove the café example, tests and benchmark")
    new = commands.add_parser("add", help="add a topic")
    new.add_argument("path", help="for example work/reports")
    new.add_argument("--names", default="", help='other names, for example "report, memo"')
    new.add_argument("--about", default="", help="short description")
    link = commands.add_parser("connect", help="load a branch in a project's CLAUDE.md")
    link.add_argument("topics", help='one topic, or several: "bread, orders"')
    link.add_argument("project", help="the project's folder")
    link.add_argument("--local", action="store_true", help="write CLAUDE.local.md instead, only for you")
    args = parser.parse_args()
    if args.command == "start":
        start()
    elif args.command == "add":
        add(args.path, args.names, args.about)
    else:
        connect(args.topics, args.project, args.local)


if __name__ == "__main__":
    main()
