"""leak-scan: block a push that carries local paths, personal emails or private terms.

Scans the files pre-commit passes in, plus the messages of the outgoing
commits. Fails with file:line for every match.

Private terms (your username, machine names, anything else that must never be
public) are read from a file OUTSIDE the repository, so the scanner never
publishes what it guards: $LEAK_SCAN_TERMS, else ~/.config/leak-scan/terms.txt.
One regular expression per line; blank lines and lines starting with # skipped.

A line that must keep a match on purpose carries the marker `leak-scan: allow`.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from repo_hooks._git import commits_in, git, outgoing_range

ALLOW_MARKER = "leak-scan: allow"

BUILTIN = {
    "windows user path": r"\b[A-Za-z]:[\\/]+Users[\\/]+(?!<|Public\b|Default\b)[^\\/\s\"'<>]+",
    "unix home path": r"/home/(?!<|user\b|runner\b|ubuntu\b|\$)[a-z_][a-z0-9_.-]*",
    "macos or wsl user path": r"/Users/(?!<|Shared\b|\$)[A-Za-z0-9_.-]+",
    "personal email": (
        r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|outlook|hotmail|live|yahoo|icloud|me|aol"
        r"|proton|protonmail|pm)\.(?:com|me|net)\b"
    ),
}


def terms_file() -> Path:
    env = os.environ.get("LEAK_SCAN_TERMS")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".config" / "leak-scan" / "terms.txt"


def load_patterns() -> dict[str, re.Pattern[str]]:
    patterns = {name: re.compile(rx) for name, rx in BUILTIN.items()}
    path = terms_file()
    if path.is_file():
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if line and not line.startswith("#"):
                patterns[f"private term {n}"] = re.compile(line, re.IGNORECASE)
    return patterns


def scan_text(label: str, text: str, patterns: dict[str, re.Pattern[str]]) -> list[str]:
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARKER in line:
            continue
        for name, rx in patterns.items():
            if rx.search(line):
                hits.append(f"{label}:{lineno}: {name}")
    return hits


def main(argv: list[str] | None = None) -> int:
    files = sys.argv[1:] if argv is None else argv
    patterns = load_patterns()
    hits: list[str] = []
    for name in files:
        path = Path(name)
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        hits += scan_text(name, text, patterns)
    for sha in commits_in(outgoing_range()):
        hits += scan_text(f"commit {sha[:12]} message", git("log", "-1", "--format=%B", sha), patterns)
    if not terms_file().is_file():
        print("leak-scan: no private terms file (~/.config/leak-scan/terms.txt or $LEAK_SCAN_TERMS); built-in patterns only.")
    if hits:
        print("leak-scan: push blocked. Matches (the matched text is not printed):")
        print("\n".join(f"  {h}" for h in hits))
        print(f"Remove them, or mark a deliberate line with '{ALLOW_MARKER}'.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
