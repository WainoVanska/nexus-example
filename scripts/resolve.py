"""Print the rules for one topic, from global down to the topic itself.

Usage: python scripts/resolve.py <topic or other name>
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


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    query = " ".join(sys.argv[1:]).strip().strip("/").casefold()
    hits = [path for path, names in topics() if query in names]
    if len(hits) != 1:
        known = ", ".join(path for path, _ in topics())
        sys.exit(f"No single topic called '{query}'. Topics: {known}")
    for folder in branch(hits[0]):
        text = (ROOT / folder / "CONVENTIONS.md").read_text(encoding="utf-8")
        print(f"--- {folder} ---\n{text.strip()}\n")


if __name__ == "__main__":
    main()
