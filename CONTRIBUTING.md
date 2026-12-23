# Contributing

Thank you for helping improve the skill. Small, focused changes are easiest to review.

## What to change

- **Rules** (`animation/SKILL.md`, `animation/references/`): short, specific, and not repeated in another file. List a new file in `animation/SKILL.md`.
- **Kit** (`animation/scripts/kit/`): general tools only. Nothing that belongs to one story.
- **No media.** Recordings, renders and story projects stay out of the repository.

## Before you open a pull request

1. Run `python scripts/validate_skill.py` and `python scripts/smoke_test.py` (needs ffmpeg, `pillow`, `numpy`).
2. For changes to `kit.py`, render a few frames of `scene_template.py` in a throwaway project and look at them.
3. Update `CHANGELOG.md` under `## [Unreleased]`.

## Commits and releases

- Use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `ci:`) with a short body.
- Do not add co-author or AI attribution lines.
- Maintainers bump `animation/VERSION` and the README badge, date the changelog, and tag when a change
  reaches `main`. A minor or major version creates a GitHub Release once CI passes.

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
