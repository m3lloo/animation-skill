# animation-skill

[![CI](https://github.com/m3lloo/animation-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/m3lloo/animation-skill/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

A skill that makes an AI coding agent produce short 3D story animations with you: it writes the
script, tells you what to record, designs block-style characters for their roles, builds the
world in Blender, times everything to your voice recordings, and renders the video.

## Quick start

Point your AI at this repository from inside the folder where you want your stories:

> Read https://github.com/m3lloo/animation-skill/blob/main/AI-SETUP.md and install the
> animation skill into this project.

Then start with: **"Use the animation skill. My story is ..."**

## How a video gets made

1. **You give the story.** One sentence is enough. The AI keeps your plot and retells it in short, spoken lines with planned pauses.
2. **You get the script** and one text file per voice, ready to record or paste into a voice generator.
3. **You send the MP3s** and answer one short checklist.
4. **You approve the look** from still pictures and a small moving preview.
5. **You choose the quality** from a list with the estimated hours for each option, measured on your computer.
6. **It renders once.** If it is interrupted, it continues from the last finished frame.

Everything for a story is saved in that story's own folder, never inside the skill.

## Requirements

| Tool | Needed for |
|---|---|
| [Blender](https://www.blender.org/) 5.x | Characters, sets, rendering |
| [ffmpeg](https://ffmpeg.org/) with libass | Audio, captions, final video |
| Python 3.10 or later with `pillow` and `numpy` | Faces, voice timing, sound |
| `faster-whisper` (Python package) | Finding when each word is spoken |

A graphics card that Blender supports makes rendering much faster. Without one it works, but a
10-second video can take hours.

## What is inside

| Part | Covers |
|---|---|
| `animation/SKILL.md` | The full workflow and its rules |
| `animation/references/` | Storytelling format, visual quality, tools, lip-sync, genres, export settings, common failures |
| `animation/scripts/kit/` | Reusable rig, faces, walking, rain, captions, sound and render tools |
| `animation/scripts/build_character.py` | Example character in the official style |

## Good to know

- Talking mouths follow the loudness of the voice, not exact letter sounds.
- Word timing comes from speech recognition. Watch the final video once with sound.
- Characters, clothes and sets are modelled for each story. The kit gives the parts, not finished people.
- Tested on Windows with Blender 5.3. Other systems should work but are not tested yet.

## Repository layout

```
animation/                  The skill (this is what gets installed)
AI-SETUP.md                 Instructions the AI follows to install or update it
AGENTS.md, CLAUDE.md        Instructions for agents working on this repository
scripts/validate_skill.py   Checks that the skill files are consistent
scripts/smoke_test.py       Runs the kit's face, voice and sound tools on generated audio
.github/                    CI, release workflow, and templates
```

## Contributing, security, licence

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Licensed under [MIT](LICENSE).
