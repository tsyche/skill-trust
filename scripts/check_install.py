#!/usr/bin/env python3
"""Compare the installed skill with this repo's skill/ folder. Read-only.

Exit codes: 0 they match, 1 they differ, 2 the skill is not installed.
"""

import argparse
import difflib
import os
import re
import sys
from pathlib import Path

REPO_SKILL = Path(__file__).resolve().parent.parent / "skill"
# Local-only: it calls a script that this repo does not ship.
LOCAL_SECTION = re.compile(r"^## Model preflight\n.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL)


def files(root: Path) -> dict[str, str]:
    """Map relative path to text, leaving out hidden files and Python caches."""
    found = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part.startswith(".") or part == "__pycache__" for part in rel.parts):
            continue
        if path.is_file():
            found[rel.as_posix()] = path.read_text()
    return found


def differences(repo: Path, installed: Path) -> list[str]:
    ours, theirs = files(repo), files(installed)
    if "SKILL.md" in theirs:
        theirs["SKILL.md"] = LOCAL_SECTION.sub("", theirs["SKILL.md"], count=1)
    out = []
    for name in sorted(ours.keys() | theirs.keys()):
        if name not in theirs:
            out.append(f"only in repo: {name}")
        elif name not in ours:
            out.append(f"only in installed: {name}")
        elif ours[name] != theirs[name]:
            diff = difflib.unified_diff(
                ours[name].splitlines(),
                theirs[name].splitlines(),
                f"repo/{name}",
                f"installed/{name}",
                lineterm="",
            )
            # Text that differs only in line endings yields an empty diff.
            out.append("\n".join(diff) or f"line endings differ: {name}")
    return out


def main(argv: list[str] | None = None) -> int:
    root = Path(os.environ.get("SKILL_TRUST_HOME") or Path.home() / ".claude")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("installed", type=Path, nargs="?", default=root / "skills" / "skill-trust")
    args = ap.parse_args(argv)
    if not (args.installed / "SKILL.md").is_file():
        print(f"no installed skill at {args.installed}", file=sys.stderr)
        return 2
    found = differences(REPO_SKILL, args.installed)
    print("\n".join(found) or f"{args.installed} matches the repo")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
