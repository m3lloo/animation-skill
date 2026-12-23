# Instructions for AI agents in this repository

This repository contains the `animation` skill. Decide which of two jobs the user wants.

## A. The user wants the skill installed in their own project

Read [AI-SETUP.md](AI-SETUP.md) and follow it. Install into the user's project, not here.

## B. The user is working on this repository

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing anything.
- Run `python scripts/validate_skill.py` and `python scripts/smoke_test.py` before finishing. Both must pass.
- Never add story projects, recordings, renders or story characters.
- Every push or merge to `main` needs a version bump in `animation/VERSION` and a dated
  `CHANGELOG.md` entry. Topic branches only add lines under `Unreleased`.
- Do not add a co-author or AI attribution line to commits or pull requests.
- Never commit, push, or tag unless the user asks.
