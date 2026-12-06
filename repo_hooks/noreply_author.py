"""noreply-author: block a push whose commits carry a non-noreply email.

Checks `git config user.email` and the author and committer email of every
outgoing commit. Allowed: $NOREPLY_AUTHOR_RE, else any GitHub noreply address
(which covers bots), plus GitHub's own web-flow committer.
"""

from __future__ import annotations

import os
import re
import subprocess

from repo_hooks._git import commits_in, git, outgoing_range

DEFAULT_RE = r"@users\.noreply\.github\.com$"
WEB_FLOW = "noreply@github.com"


def main() -> int:
    allowed = re.compile(os.environ.get("NOREPLY_AUTHOR_RE", DEFAULT_RE))
    problems: list[str] = []
    try:
        configured = git("config", "user.email").strip()
    except subprocess.CalledProcessError:
        configured = ""
    if not allowed.search(configured):
        problems.append("git config user.email is unset or not a noreply address")
    for sha in commits_in(outgoing_range()):
        author, committer = git("log", "-1", "--format=%ae%n%ce", sha).split("\n")[:2]
        if not allowed.search(author):
            problems.append(f"commit {sha[:12]}: author email is not a noreply address")
        if committer != WEB_FLOW and not allowed.search(committer):
            problems.append(f"commit {sha[:12]}: committer email is not a noreply address")
    if problems:
        print("noreply-author: push blocked.")
        print("\n".join(f"  {p}" for p in problems))
        print("Fix with: git config user.email <id>+<login>@users.noreply.github.com")
        print("then rewrite the listed commits (git rebase -i --exec 'git commit --amend --reset-author --no-edit').")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
