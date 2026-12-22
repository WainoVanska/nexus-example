"""Check the repo. Exit code 1 if something is wrong.

- links between files work
- every folder with rules is in INDEX.md, and the other way round
- no two topics share a name
- no branch is longer than MAX_WORDS, so the tree keeps saving tokens
"""
import re
import sys
from collections import Counter
from pathlib import Path

from resolve import ROOT, branch, topics

MAX_WORDS = 500
LINK = re.compile(r"\]\(([^)\s]+)\)")


def broken_links():
    for file in sorted(ROOT.rglob("*.md")):
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            for target in LINK.findall(line):
                if re.match(r"[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (file.parent / target.split("#")[0]).exists():
                    yield f"{file.relative_to(ROOT).as_posix()}:{number}: broken link {target}"


def index_errors():
    index = list(topics())
    indexed = {path for path, _ in index}
    folders = {f.parent.relative_to(ROOT).as_posix() for f in ROOT.rglob("CONVENTIONS.md")}
    for path in sorted(folders - indexed):
        yield f"{path}: has rules but is missing from INDEX.md"
    for path in sorted(indexed - folders):
        yield f"{path}: is in INDEX.md but has no CONVENTIONS.md"
    counts = Counter(name for _, names in index for name in names)
    for name in sorted(name for name, count in counts.items() if count > 1):
        yield f"INDEX.md: '{name}' is used by more than one topic"


def long_branches():
    for path, _ in topics():
        files = [ROOT / folder / "CONVENTIONS.md" for folder in branch(path)]
        words = sum(len(file.read_text(encoding="utf-8").split()) for file in files if file.exists())
        if words > MAX_WORDS:
            yield f"{path}: branch has {words} words, the limit is {MAX_WORDS}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    errors = [*broken_links(), *index_errors(), *long_branches()]
    print("\n".join(errors) or f"OK: {len(list(topics()))} topics")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
