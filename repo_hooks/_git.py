"""Shared git helpers: which commits a push is about to send."""

from __future__ import annotations

import os
import subprocess


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


def outgoing_range() -> str | None:
    """The rev range a push sends, or None when nothing can be worked out.

    pre-commit sets PRE_COMMIT_FROM_REF and PRE_COMMIT_TO_REF at the pre-push
    stage. Run by hand, fall back to the upstream, then to commits that no
    remote has yet.
    """
    from_ref = os.environ.get("PRE_COMMIT_FROM_REF")
    to_ref = os.environ.get("PRE_COMMIT_TO_REF")
    if from_ref and to_ref:
        return f"{from_ref}..{to_ref}"
    try:
        git("rev-parse", "--verify", "-q", "@{upstream}")
        return "@{upstream}..HEAD"
    except subprocess.CalledProcessError:
        pass
    commits = git("rev-list", "HEAD", "--not", "--remotes").split()
    if not commits:
        return None
    return " ".join(commits)


def commits_in(rev_range: str | None) -> list[str]:
    if not rev_range:
        return []
    if ".." in rev_range:
        return git("rev-list", rev_range).split()
    return rev_range.split()
