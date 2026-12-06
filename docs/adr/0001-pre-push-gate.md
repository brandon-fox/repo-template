# ADR 0001: Pre-push gate published as pre-commit hooks

- Status: accepted
- Date: 2026-12-06

## Context

Public repositories must not carry local filesystem paths, machine names, usernames or personal emails, and every commit must use a GitHub noreply address. These were checked only by the principles audit, after the fact, and by hand.

## Decision

Two hooks run at the `pre-push` stage, before anything leaves the machine:

- `leak-scan` scans the files being pushed and the outgoing commit messages for user-home paths, personal email domains and private terms.
- `noreply-author` checks `git config user.email` and every outgoing author and committer email.

They are published from this repository through `.pre-commit-hooks.yaml`, so any repository uses them by pinning `rev` to a commit SHA. One definition, no copies.

Private terms (username, machine names) live in a file outside every repository (`~/.config/leak-scan/terms.txt` or `$LEAK_SCAN_TERMS`). A scanner that spelled them out would publish what it guards.

The hooks report file and line but never the matched text, so CI logs do not leak either.

## Consequences

- Pre-push, not pre-commit: commits stay fast; the gate runs once per push.
- Repositories without a pre-commit config can still run the hooks with `pre-commit try-repo`, which is what the dotfiles `mise run pre-push` task does.
- A deliberate match (a test fixture, this kind of document) is marked inline with `leak-scan: allow`.
- Kill criterion: if over a month the gate blocks more legitimate pushes than it catches leaks, narrow the built-in patterns or drop the hook.

## Behaviour

[specs/pre-push-gate.feature](../../specs/pre-push-gate.feature)
