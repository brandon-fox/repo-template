# AGENTS.md

Rules here are enforced by hooks and CI, not by this file. Read these before changing anything:

- [CONTRIBUTING.md](CONTRIBUTING.md): signed, signed-off, conventional commits; spec before code.
- [docs/adr/](docs/adr/): the decisions. A change that contradicts one needs a new ADR first.
- [specs/](specs/): behaviour, as `.feature` files.
- [.pre-commit-config.yaml](.pre-commit-config.yaml): the checks. Install both hook types with `pre-commit install`; never bypass them with `--no-verify`.
