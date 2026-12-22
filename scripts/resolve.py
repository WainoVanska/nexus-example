"""Print the rules for a topic, from global down to the topic itself.

Usage: python scripts/resolve.py <topic or other name>
       python scripts/resolve.py bread, orders      (several topics)
       python scripts/resolve.py --imports bread    (lines for a CLAUDE.md)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPIC = re.compile(r'^\s*- \[([^\]]+)\]\(([^)]+)\)\s*—\s*(.*?)\s*—\s*(.*)$')


def topics():
    """Yield (path, names) for every topic in INDEX.md."""
    for line in (ROOT / "INDEX.md").read_text(encoding="utf-8").splitlines():
        match = TOPIC.match(line)
        if match:
            path, _, other_names, _ = match.groups()
            names = {path, path.rsplit("/", 1)[-1], *re.findall(r'"([^"]+)"', other_names)}
            yield path, {name.casefold() for name in names}


def branch(path):
    """Return the folders from global down to path."""
    parts = path.split("/")
    folders = ["global"] + ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]
    return list(dict.fromkeys(folders))


def find(query):
    """Return the one topic that goes by this name, or stop with a list of topics."""
    name = query.strip().strip("/").casefold()
    hits = [path for path, names in topics() if name in names]
    if len(hits) != 1:
        known = ", ".join(path for path, _ in topics())
        sys.exit(f"No single topic called '{name}'. Topics: {known}")
    return hits[0]


def import_line(folder):
    """Return the line that makes Claude Code load this folder's rules from a CLAUDE.md."""
    path = (ROOT / folder / "CONVENTIONS.md").as_posix()
    home = Path.home().as_posix()
    if path.startswith(home + "/"):
        path = "~" + path[len(home):]
    return "@" + path.replace(" ", "\\ ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    imports = "--imports" in args
    args = [arg for arg in args if arg != "--imports"]
    if not args:
        sys.exit(__doc__)
    # Several topics share their upper levels, so each folder is printed only once.
    folders = [folder for query in " ".join(args).split(",") for folder in branch(find(query))]
    for folder in dict.fromkeys(folders):
        file = ROOT / folder / "CONVENTIONS.md"
        if imports:
            print(import_line(folder))
        else:
            print(f"--- {folder} ---\n{file.read_text(encoding='utf-8').strip()}\n")


if __name__ == "__main__":
    main()
