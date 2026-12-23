# AI setup: install the animation skill into a project

**To the AI reading this:** the user wants the `animation` skill installed in **their own
project**, or updated there. These steps are for you. Do not copy this file into their project.

## 1. Find the source

The skill is the `animation/` folder of this repository.

- If this file is inside a local copy of the repo, use the `animation/` folder next to it.
- If you only have a GitHub URL, clone it into a **new, empty temporary folder outside the
  user's project** (`git clone --depth 1 <URL> <temp folder>`), and delete that folder when you
  finish. Do not run anything from it during the install.
- Read `animation/SKILL.md` first.

## 2. Find the target

The project root is the working directory of the session. If you are unsure, ask.

| Agent | Install to |
|---|---|
| Claude Code | `<project>/.claude/skills/animation/` |
| Any other agent | `<project>/.agents/skills/animation/`, then add to `<project>/AGENTS.md`: "For story animations, read `.agents/skills/animation/SKILL.md` and follow it." |

Copy the **whole folder** so the relative paths keep working.

## 3. Check the tools

Check for Blender 5.x, ffmpeg, Python 3.10 or later, and the packages `pillow`, `numpy` and
`faster-whisper`. Tell the user what is missing and what it is for. **Ask before installing anything.**

## 4. If it is already installed (update)

1. Compare the installed `animation/VERSION` with the source. If they match, say so and stop.
2. Summarise the changes from `CHANGELOG.md` and **ask before updating**.
3. Check for files the user edited by hand. Ask for each one: keep, merge, or overwrite.
4. Replace the skill files. **Never touch the user's story folders**: they hold their own copy of the kit.

## 5. Finish

Tell the user where it was installed, which tools are missing, and that they may need to reload
the session. Then they can start with "Use the animation skill. My story is ...".
