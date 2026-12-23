# Tools and Pipeline

Pick what is actually available in the session. Check before promising anything.

## Tool options

| Job | Options |
|---|---|
| 3D scenes and animation | Blender (Python scripting), a game engine, a Studio-style scene tool via MCP |
| Reference images | Any image generator; keep seeds/reference images for consistency |
| Transcription and timing | Whisper / faster-whisper, WhisperX or Montreal Forced Aligner for word-level alignment |
| Speaker separation | pyannote diarization, or user-supplied per-character tracks |
| Assembly and encoding | ffmpeg |
| Audio inspection | ffprobe, sox, librosa |

If none of the 3D options exist, fall back to a motion-comic preview and label it as one (see §14 of SKILL.md).

## Common commands

Inspect audio:
```bash
ffprobe -hide_banner -show_entries stream=codec_name,sample_rate,channels:format=duration -of default=nw=1 input.mp3
ffmpeg -i input.mp3 -af "silencedetect=noise=-35dB:d=0.3" -f null - 2>&1 | grep silence
ffmpeg -i input.mp3 -af ebur128 -f null - 2>&1 | tail -n 12
```

Transcribe with word timestamps (WhisperX or Whisper):
```bash
whisper input.mp3 --model small --word_timestamps True --output_format json
```

faster-whisper script for several files at once (run with `python -I script.py <model> <out.json> a.mp3 b.mp3 ...`, from the folder holding the MP3s; keep the script in a different folder):
```python
import sys, json
from faster_whisper import WhisperModel
LANG = None  # set the code, e.g. "en"; None auto-detects
model = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
out = {}
for p in sys.argv[3:]:
    segs, _ = model.transcribe(p, language=LANG, word_timestamps=True, beam_size=5)
    out[p] = [{"s": s.start, "e": s.end, "t": s.text,
               "w": [{"w": w.word, "s": w.start, "e": w.end} for w in s.words]} for s in segs]
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
```
Recognition may merge several lines into one segment and spell names oddly ("Leah" for Lia); use the word timestamps and the silences to split lines, and use the script's spelling in captions.

Image sequence to MP4 (9:16, 30 fps):
```bash
ffmpeg -framerate 30 -i frames/%05d.png -i audio.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -shortest out.mp4
```

Still image with slow push-in (preview):
```bash
ffmpeg -loop 1 -i shot.png -vf "zoompan=z='min(zoom+0.0008,1.15)':d=120:s=1080x1920:fps=30" -t 4 -c:v libx264 -pix_fmt yuv420p shot.mp4
```

Burn in subtitles:
```bash
ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='Fontname=Arial,Bold=1,Fontsize=18,Outline=2,Alignment=2,MarginV=180'" -c:a copy out.mp4
```

Mix dialogue over ducked music:
```bash
ffmpeg -i dialogue.wav -i music.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.05:ratio=8[m];[0:a][m]amix=inputs=2:normalize=0" mix.wav
```

Loudness normalize to about -14 LUFS:
```bash
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 mix_norm.wav
```

SRT format:
```
1
00:00:00,620 --> 00:00:03,100
The last ferry never waits.
```

## Project folder layout

One folder per story, in the user's working folder. Never inside the skill folder.

```
project-name/
  script/        full-animation-script.md, timing-sheet.md
    voices/      <name>.md (words only), <name>_delivery.md (feeling and pauses), <name>.mp3 (from the user)
  bible/         characters.md, environments.md, palette.md
  assets/        characters/<name>/ (builder, faces, renders), environments/, props/
  audio/         source/ (original MP3, never edited), work/, music/, sfx/
  shots/         S01_SH01_v1.png|mp4 ...
  renders/       final and preview renders
  exports/       final MP4, SRT, thumbnails
  CHANGELOG.md   what changed in each version and why
```

Naming: `S<scene>_SH<shot>_v<version>` for shots, `<name>_<view>_v<n>` for assets. Never overwrite a version; increment it. Keep the original MP3 untouched in `audio/source/`.

## Revision loop

When the user gives feedback ("change shot 4", "make her hair red"):
1. Restate the change in one line and list every shot it touches.
2. Update the bible/continuity sheet first if the change is to a character, location or prop.
3. Re-render only affected shots as a new version; leave other shots alone.
4. Re-check continuity in neighboring shots and any retiming caused by the change.
5. Re-run the QC checklist on the changed range, then on the full edit.
6. Log the change in `CHANGELOG.md`.

If the change would alter approved script wording or audio timing, ask before applying it.

## Pre-render quality gates (Blender or any 3D tool)

1. Character sheet render (official block build, painted expressions, role-based outfit, no outlines, clothing detail) and a set beauty frame, both reviewed against `references/visual-quality.md`.
2. Motion test: walk, run, sit, gesture at 12-24 frames; check foot contact and easing.
3. Effects test: render frames N and N+2 of every rain/wind/flash setup; confirm rain moves DOWN, streaks are thin, and faces stay readable. Fix signs of UV scroll or particle velocity if reversed.
4. Test-render one frame per camera cut at low resolution, then the full render in chunks (parallel processes can crash the GPU; resume only missing frames).
5. State the true final resolution; never present a 720p render as 1080p.

## Render time and quality options

Do this after the look is approved and before every final render.

**1. Measure, don't guess**
- Check the computer: graphics card, processor, free memory, plugged in or on battery.
- With nothing else rendering, time at least 2 frames from the heaviest shot and 2 from a light one, at the real size and settings. Ignore the first frame of each run, because loading makes it slower.
- Time for at least a minute in total. Many computers, laptops above all, start fast and then slow down as they heat up, so a short test gives an estimate that is far too low.
- Never estimate from small previews or from tests that ran at the same time.

**2. Calculate**
- Frames = seconds x frames per second.
- Hours = frames x average seconds per frame / 3600. Add 15 % for slow frames and heat.
- For another size, multiply by its share of the pixels: 1080x1920 = 1, 720x1280 = 0.44, 540x960 = 0.25. Mark these as calculated, not timed.
- Halving the light samples saves up to about half the time. Compare a close-up before offering it.

**3. Show the user this list, filled in with their numbers**

| Quality | Size | Frames per second | Estimated time | Good for |
|---|---|---|---|---|
| High | 1080x1920 | 30 | ... h | Final posts, large screens |
| Standard | 1080x1920 | 24 | ... h | Social media, sharp |
| Fast | 720x1280 | 24 | ... h | Phones, a little softer |
| Draft | 540x960 | 24 | ... h | Checking only, clearly softer |

- Swap the sizes for other aspect ratios. Say which times were measured and which were calculated.
- Say in one line why it takes that long, recommend one option, and ask which they want.
- If the best option takes more than about 3 hours, say it suits an overnight render: plugged in, awake, and able to continue if interrupted.

**4. While it renders**
- Check the estimate again after about 10 frames. If it is off by more than 20 %, tell the user the new time.
- Save every frame as its own image and skip finished ones, so an interrupted render continues where it stopped.
- Afterwards, state the real size and time. Never call an upscaled video native 1080p.

## Production kit

Copy `scripts/kit/` into the story project as `kit/`, and `scene_template.py` to the project root as `scene.py`. Never edit the copy inside the skill for a story.

| Step | Command (from the project folder) |
|---|---|
| Faces, once per character | `python kit/paint_faces.py assets/characters/<name>/faces [style.json]` |
| Voice, captions, mouths | write `script/timing.json` (format at the top of `voice_track.py`), then `python kit/voice_track.py .` |
| Sound | a short `audio/work/build_sound.py` using `Mix` from `kit/sound.py` |
| Render time list | `python kit/render_project.py . time 10,11,12,150,151,152 1080x1920` |
| Small moving preview | `python kit/render_project.py . preview` |
| Final | `python kit/render_project.py . final 720x1280 24` |

- `person()` gives the head, joints and face only. Model the hair, clothes, shoes and accessories for the role with `box`, `loft`, `tube`, `blob`, `cap` and `lock`. The template's plain people are stand-ins, never a finished look.
- `state(t)` in `scene.py` poses everything for one moment. Call `idle()` first, then `walk()` or `gesture()`, then `show_face()`.
- Speaking on screen: `show_face(c, expression, mouth(speaker, t), blinking(t))`. The mouth follows the loudness of that speaker's own recording and is closed in every pause. It does not match exact letter sounds.
- A narrator who is not speaking on screen keeps a closed mouth: pass 0.
- Final and preview frames are saved one by one. If a render stops, run the same command again.
- Captions use Segoe UI Black, a Windows font. On another system, set `"font"` in `timing.json`.

## Character builder

`scripts/build_character.py` builds and renders the official character style in Blender 5.x:
```bash
blender -b --factory-startup -P <skill>/scripts/build_character.py -- <output folder> <job> <quality 0.3-1> <threads> [style.json]
```
- Jobs: `render` or `render:<rotation>` (full body), `close:<rotation>` (head; 3.14 shows the back).
- `style.json` changes colors, the face image and the wave, for example `{"top":"#1b1a1f","accent":"#a3182b","wave":false}`. The keys are listed in `PAL` in the script.
- **New character:** copy the script to `assets/characters/<name>/` in the story's project folder, point `face` at that character's own face image, and remodel the hair and clothes in `hero()` for that role. Keep the head, torso, arm and leg build. Colors alone are not enough.
- Faces: `assets/face-smile.png` is the default. Paint a character's full set with `scripts/kit/paint_faces.py`.
- This script makes a still picture. For animation use the production kit above. Rotate arms and legs at the shoulder and hip, never at an elbow.
- Check front, side and back previews at quality 0.6, fix every flaw found, then do the full render and check it again.
- Set the output folder to the character's project folder, never the skill folder.

## Word timing

`scripts/align_words.py` matches narration audio to the script words. The folder needs `script.txt` (exact spoken words) and `audio/vo.wav` or `audio/vo_raw.*`:
```bash
python -I <skill>/scripts/align_words.py <folder> [model] [language code]
```
It writes `timings.json` (words, start/end times, duration) and prints matched vs interpolated counts. Report them and aim for at least 85 % matched. Say that timing was not checked by ear.

## Shot rules and frame review

- Every shot shows the face of whoever is speaking or reacting. No shot over a back or the top of a head, and no body filling the lens.
- Two characters talking: turn each about 35-50 degrees toward the other, 3/4 to the camera, with lateral space between them.
- Passing or background action goes behind the subject, never between the lens and the subject.
- Alternate sizes: wide for place, medium for action, close for feeling. Do not repeat the same size and angle twice in a row.
- Continuity across cuts: pose, position and held props carry over from the previous shot.
- Review before delivery: extract about 10 evenly spaced frames, at least one per scene plus the first and last second, into a contact strip and look at it. Check faces, blocking, cut-off bodies, props, effects and caption readability. Fix and repeat, then review the final-resolution file too.
