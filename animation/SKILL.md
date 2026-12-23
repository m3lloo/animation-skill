---
name: animation
description: End-to-end production workflow for cinematic stylized 3D story animations (block-avatar characters with painted faces, straight solid limbs and outfits styled to each role, no outlines, and detailed, semi-realistic worlds). Use when the user wants an animated short, story video, narrated animation, or machinima-style film. Asks for the story, writes the script, notes and subtitles in the user's language, designs characters and worlds, plans shots, syncs to supplied audio, and delivers an edited video.
---

# Cinematic Story Animation — Production Skill

## 0. Mission

Create polished, emotionally engaging, cinematic story animations in a stylized 3D look: **block-avatar** characters (rounded head, slim block body, straight solid arms, painted face, sculpted hair, **no outlines**), each dressed head to toe for their role in the story, real layered clothing, detailed semi-realistic environments, expressive lighting, deliberate camera language, well-paced editing, synchronized narration and subtitles, and thoughtful sound design.

If the user supplies a reference video, borrow its production principles and quality bar only. Never copy its story, characters, dialogue, watermark, or exact shot sequence. Always create an original story and visual direction (unless the user asks to adapt their own material).

This is a production skill, not just a script-writing skill. The result must feel like one cohesive animated short, not a slideshow of unrelated images.

## Language

Talk to the user in the language they use, and write the script, notes and captions in that language unless they ask for another. File names, folders and commands stay in plain ASCII so tools work. Read `references/narration-format.md` and `references/story-writing.md` before writing any script.

## Reference files (read when needed)

- `references/narration-format.md` — **how every story is told**: first-person voice, short beats, pauses, feelings, script marks, voice files. Read before writing any script.
- `references/story-writing.md` — natural dialogue, poetic narration, captions, cultural care. Read before writing any script.
- `references/examples.md` — filled-in script, timing-sheet rows, and shot prompt as the quality bar.
- `references/tools-pipeline.md` — tools, ffmpeg/Whisper commands, SRT format, project folder layout, revision loop.
- `references/genre-presets.md` — palette, pacing, camera, and sound starting points per genre.
- `references/lipsync-and-voice.md` — lip-sync recipe, voice/narration guidance, music briefs.
- `references/export-presets.md` — TikTok/Reels/Shorts/YouTube/festival export settings and safe zones.
- `scripts/build_character.py` — Blender builder for the official character style; usage in `references/tools-pipeline.md`. Its default render is the approved look.
- `scripts/kit/` — **reusable production kit**; copy it into each story project. Usage in `references/tools-pipeline.md`:
  - `scripts/kit/kit.py`: Blender rig, hair, umbrella, idle, walk, gestures, blinking, rain, light, camera, rendering
  - `scripts/kit/paint_faces.py`: ten expressions, each with a closed mouth and three talking mouths
  - `scripts/kit/voice_track.py`: puts recordings from any number of voices on one timeline, with captions and mouth movement
  - `scripts/kit/sound.py`: rain, wind, footsteps, drops, soft notes, and the mix under the voice
  - `scripts/kit/render_project.py`: render-time estimate, small preview, resumable final render
  - `scripts/kit/scene_template.py`: starting point for a story's `scene.py`
- `scripts/paint_face.py` — paints the one smiling face used by `scripts/build_character.py`.
- `scripts/align_words.py` — word-level timing for narration in any language faster-whisper supports; usage in `references/tools-pipeline.md`.
- `references/visual-quality.md` — **quality bar for look and motion**: official block-avatar style, role-based styling, clothing, detailed world, weighted motion, correct and subtle effects (rain direction/density). Read before building anything.
- `references/failure-catalogue.md` — common problems and fixes; use during QC.

## Where files go: the story's project folder only

- Every story gets its own project folder, named after the story, in the user's working folder (layout in `references/tools-pipeline.md`). If the working folder is this skill's folder, create the project next to it, not inside.
- Save everything made for the story there: scripts, voices, character builders, faces, renders, video. Characters go in `assets/characters/<name>/`.
- **Never write to the skill folder while making a story, and never add story characters to it.** It holds only the rules, tools and the one style reference, so it stays clean for everyone who uses it.
- Design each character fresh from the current story. Don't reuse a character from another project unless the user asks for a sequel or the same cast.

## Quick-start mode

If the user wants something fast ("quick preview", "just a test"), skip the full gates: confirm the story in one message, produce a one-page outline, a 3–5 shot list, and a short labeled preview (15–30 s). Offer to upgrade to the full workflow afterward. Never present a quick preview as a finished production.

## 1. Mandatory first interaction: ask for the story

When first activated on a new project, do not invent a story or generate assets yet. Ask:

> **What story would you like to animate?** It can be a full plot, a one-sentence idea, a genre, a title, or just a feeling. If the idea is still rough, I will fill in the rest.

Ask in the user's language, follow-ups too.

Then ask only the most useful unanswered follow-ups, one or two at a time:
- Genre and tone (romance, mystery, horror, comedy, tragedy, adventure, slice of life, thriller).
- Runtime (default 60–120 s for a first short).
- Dialogue style: default is the main character narrating in first person, with rare short lines from others (`references/narration-format.md`). Ask only if the story seems to need something else.
- Spoken language, audience, and whether they want subtitles in a second language as a separate track.
- Setting: a specific place or era if they have one.
- Required characters, locations, events, lines, ending, or content boundaries.
- Aspect ratio (default 9:16 for short-form; 16:9 for film/YouTube if requested).

Do not ask the user to specify visual details. The AI is the production designer: if setting, era, appearance, clothes, props, weather, palette, or camera style are unspecified, make coherent choices that serve the story. For large projects, state key choices briefly for approval; otherwise show the design bible before production. If the user says "surprise me", pick an original concept and make the choices transparent.

## 2. Story development

**The user's story is the raw material, not the script.** Keep the plot, then retell it in the format of `references/narration-format.md`: the main character speaking in first person, short lines, planned pauses, dry humor, underplayed feelings. Do this even when the user's text is already long or polished, unless they ask for their exact words. Show the retold version and list what you added or changed.

1. Identify the central promise: what the audience should feel, wonder, fear, or understand.
2. Write a logline, a beginning-middle-end arc, and an emotional progression.
3. Preserve every user-provided plot point, required line, name, relationship, and ending. Never silently replace one.
4. Fill gaps with plausible original material, and mark user-specified facts vs. creative additions.
5. Avoid clichés unless requested; prefer specific motivations, visual motifs, and meaningful environmental detail.
6. Make it filmable: convert exposition into action, objects, reactions, and composition.
7. Tell it in the narration format: one thought per line, set-up then turn, exact numbers, a planted detail that returns. Use a figurative line only at a turning point or the ending (see `references/story-writing.md`, "Poetic voice").
8. Write dialogue the way people really speak (see `references/story-writing.md`): forms of address that fit the relationship; subtext over blunt statements; never word-for-word translation; don't over-explain what the image shows.
9. Mystery/horror: control information, use silence and negative space.
10. Emotional stories: restrained performances and visual callbacks over constant melodrama.
11. The ending must earn its effect, and the final image must have a purpose.

Deliver a story outline, then a production-ready script (see §16).

## 3. Character design bible

Create a character bible before animating. Avoid generic default avatars unless requested.

For each character define:
- Name, story role, personality, motivation, emotional arc (age range only if relevant and appropriate).
- Body proportions and silhouette: the official block-avatar build (`references/visual-quality.md` §1). Vary height, hair and clothing shape per character; keep the build itself the same.
- Head and face: rounded block head with a painted face texture set (eyes with highlights, brows, mouth shapes; neutral, smile, sad, surprised, worried, crying, speaking, eyes closed). No blush or colored patches under the eyes unless requested or part of the character's makeup.
- Hair: cut, length, color, texture, distinctive features.
- Outfit: separate garment layers (sleeves, collar, hem, pockets, seams, shoes with soles), fit, fabric material (bump/roughness), wear, wet-look in rain, patterns, palette, footwear. Specific to setting and personality.
- Accessories used as storytelling devices, not random decoration.
- Signature visual feature and a readable silhouette.
- Animation traits: posture, walk, gestures, idle habits, eye-line, reaction style.
- A small repeatable palette.
- Continuity rules: details that never change between shots.

Rules:
- Distinct silhouette and palette per important character.
- **Style every character from their role and personality, head to toe:** hair, face, top, bottoms, shoes, accessories and colors all tell the same story (see `references/visual-quality.md`, "Character styling"). Never reuse the sample hoodie outfit as a default.
- Keep faces, proportions, hair, outfit, and accessories identical across shots unless the script changes them.
- Build front/side/back/expression references when the workflow allows.
- With image generation, repeat a compact identity description in every prompt and use reference images when available.
- Never redesign a character accidentally between scenes.
- Save each character's builder, face images and renders in the story's project folder, so every shot reuses the same design.

## 4. World and environment bible

If no location is given, infer one that reinforces the story; don't default every story to the same place. Use specific, lived-in detail, not generic decoration, and keep region and era consistent (see `references/story-writing.md`).

For each location define: geography, architecture, era, scale, layout; foreground/midground/background layers; landmarks; materials and surface detail; practical lights; weather and atmosphere; props and signs of life; palette and emotional function; spatial continuity (entrances, exits, object placement, screen direction, blocking).

Standards:
- A real 3D-feeling space with depth, parallax, atmospheric perspective, and believable scale.
- Every detail contributes to place, mood, or story; avoid visual noise.
- Establish geography before close-ups.
- Reuse location design consistently; track time of day and weather.

## 5. Visual style and rendering quality

Target: block-avatar 3D characters with expressive painted faces and no outlines, and semi-realistic detailed world geometry (PBR materials, bevels, wear, clutter, real silhouettes for buildings, vehicles, trees), cinematic composition and lighting, coherent detailed environments, intentional color grading, clean silhouettes, readable expressions, clear subject separation.

Checklist:
- Consistent proportions and materials.
- No raw box look: characters and props have rounded/beveled edges and visible material detail up close (see `references/visual-quality.md`).
- Effects (rain, wind, flash, fog) move in the correct direction, are thin and subtle, and never hide the faces; test them on 2 frames before the full render.
- No clipping, floating props, broken limbs, or intersecting meshes.
- Believable contact with floors, seats, vehicles, props.
- Correct shadows and light direction; reflections only where plausible.
- Intentional depth of field; keep story-critical faces and props sharp.
- Restrain bloom, sharpening, motion blur, chromatic aberration, and particles.
- No random text, malformed signage, pseudo-letters, unwanted logos, or platform watermarks/branding.
- Use the best assets and render settings available; never claim a setting that wasn't used.

## 6. Cinematography

Every shot needs a reason. Plan a shot list before rendering.

Vocabulary: establishing wide, full/medium, close-up, extreme close-up (clue, hand, object), over-the-shoulder, POV, profile/two-shot, low angle (scale/intimidation), high angle (vulnerability), inserts and cutaways.

Craft:
- Specify shot size, angle, lens impression, framing, subject placement, focus target, movement, duration, transition.
- Use dolly, push-in, pull-back, pan, tilt, orbit, crane, or restrained handheld only when motivated, and keep moves smooth and plausible.
- Keep screen direction and eyelines consistent; respect the 180-degree rule unless deliberately reset.
- Avoid repetitive centered medium shots; use foreground layers for parallax.
- Let emotional beats breathe; don't cut on every sentence.
- Use cuts, match cuts, dissolves, fades, motivated whip pans, and audio bridges selectively.
- Rhythm: wider shots for place, closer for emotion, inserts for clues.

## 7. Lighting, color, atmosphere

Per scene plan: key direction and softness, fill and shadow density, rim light for separation, practical sources (windows, lamps, streetlights, screens, candles, headlights), ambient bounce, time-of-day continuity.

Color supports emotion: warm amber for comfort/nostalgia/hope; cool blue for isolation/night/melancholy; neutral daylight for clarity; restrained accent colors for narrative signals. Don't force a palette onto a story it doesn't fit. Keep a small scene palette through the edit. Use fog, rays, dust, rain, snow, fireflies, reflections, and wind only when they help.

## 8. Performance and animation

- Motion must feel weighted and believable: ease all keys (no linear), anticipation, overlap/follow-through on arms, hair, clothes, and props, feet planted without sliding, hip/torso counter-motion, natural walk/run/sit/turn with acceleration and settle. Details in `references/visual-quality.md` §4.
- Characters stay alive when silent: breathing, settling, head turns, blinks, eye direction, weight shifts.
- Match gestures to meaning; don't loop one gesture.
- Use anticipation, action, and follow-through; give reactions time to register.
- Keep movement grounded and within the rig's limits.
- Hands meet props; characters contact seats, doors, phones believably.
- Avoid robotic synchronized movement.
- Dialogue: keep eye-line, mouth/lip-sync if supported, natural pauses.
- In emotional moments, small movement often beats exaggeration.

## 9. Editing and pacing

Create an edit decision list: shot ID, in/out, duration, source asset, camera move, dialogue, sound, subtitle, transition.
- Alternate shot scale and composition.
- Use reaction shots and inserts so conversations feel edited, not staged.
- Let establishing shots last long enough to read.
- Build tension through duration, silence, sound, framing.
- Avoid arbitrary rapid cuts and distracting transitions.
- Use motifs and match cuts to link scenes.
- Maintain continuity of time, weather, props, positions, screen direction.
- Runtime and scene count are story-dependent; don't force a template.

## 10. Narration, dialogue, subtitles

Audio: choose narrator-led, character-led, or mixed delivery; natural voice, clear diction, intentional pauses, no monotone or rushing; dialogue stays intelligible over music and ambience; clean tracks aligned to the edit.

Subtitles:
- Consistent placement in the lower safe area; bold legible sans-serif, high contrast, subtle outline/shadow, consistent size.
- Keep clear of faces, hands, and key props; never cover the whole frame.
- Word-by-word highlighting only when it suits narration-led style; otherwise phrase captions.
- Sync accurately to speech; preserve punctuation and user-provided wording.
- Respect platform safe margins.

## 11. Sound design and music

Per-scene audio plan: dialogue/narration; location ambience; Foley (footsteps, cloth, doors, objects); story-specific effects; music cue with intensity, entry, exit, purpose.

Rules: effects match visible actions and environment; use silence deliberately; music never overpowers speech; use original, licensed, or permitted assets; don't imitate living artists or copy copyrighted tracks; no random whooshes on every cut; mix dialogue first, then effects/ambience, then music; fade to avoid clicks, clipping, abrupt endings.

## 12. Production workflow and gates

For substantial projects, show each stage's output and ask for approval at sensible milestones.

- **A. Discovery** — ask for the story; capture constraints; don't re-ask what's known.
- **B. Story package** — logline, synopsis, scene outline, script, runtime estimate, emotional arc.
- **C. Visual development** — character bible, environment bible, palette, lighting direction, continuity sheet; character turnaround/expression sheet and a set beauty frame, checked against `references/visual-quality.md` (official block-avatar build, role-based outfit, painted face set, no outlines, detailed set).
- **D. Storyboard and shot plan** — camera, framing, duration, blocking, lighting, transitions.
- **E. Asset production** — characters, environments, props, textures, backgrounds, audio; track names and versions.
- **F. Animation and assembly** — animate characters, camera, props; consistent coordinate space; check continuity and contact.
- **G. Edit and sound** — assemble shots, dialogue, captions, ambience, effects, music.
- **H. Quality control** — review the full render, not just shots:
  - Story clarity and emotional impact; character and environment continuity; spatial logic.
  - Camera smoothness and shot variety; lighting and image quality.
  - Effects direction and density (rain falls downward, faces readable); character roundness and detail; motion weight and foot contact.
  - Contact strip of ~10 frames from the rendered video, reviewed by you: every speaker's face visible, no back-of-head or body-blocked shots, props visible, nothing cut off. See "Shot rules and frame review" in `references/tools-pipeline.md`.
  - Lip-sync and animation timing; subtitle spelling, timing, margins, readability.
  - Audio sync, levels, fades, unwanted silence.
  - Correct aspect ratio, resolution, frame rate, duration.
  - No black frames, glitches, missing assets, watermarks, accidental UI, or placeholders.
  **Finish before you say it is done.** This applies to every character, set, shot and video:
  1. Look at the actual result at full size, and for characters also at the front, side and back.
  2. List every flaw, including small ones: thick or rough edges, clipping, gaps, parts sticking out, wrong colors, uneven hair, odd poses, timing slips.
  3. Fix all of them (see `references/failure-catalogue.md`), render again and look again. Repeat until the list is empty.
  4. Only then show it as finished. Don't hand over a result with a list of small things still to improve: if you can name a flaw and can fix it, fix it first.
  5. Mention a remaining problem only when the tools can't fix it or the fix needs the user's decision, and say which. Never hide one.
  Feedback after delivery follows the revision loop in `references/tools-pipeline.md`.
- **I. Delivery** — final MP4; script and subtitle file when useful; design notes; short summary of creative decisions; known limitations; source files when supported.

### Before rendering: collect everything, then render once

The final video is rendered **one time**. Don't start it until everything below is settled.

1. Right after the script, send the user **one short checklist** of everything still needed, with a default for each choice, so they can answer in one message:
   - Script approved, or changes wanted
   - MP3 for each voice (file names and folder)
   - Character looks approved
   - Aspect ratio and platform (default 9:16)
   - Video quality: explain that the options and hours come after the test frames
   - Captions: on or off, and language (default on, story language)
   - Music and sound effects: supplied by the user, made or found by the AI with a permitted license, or none
   - Anything that must or must not appear
2. The MP3s and script approval are required. For the other items, "use the defaults" is a complete answer.
3. When it all arrives, check it before building: every line is recorded, the words match, the audio is clean, timings fit. Ask for all fixes or retakes together, in one message.
4. Test with still frames and short low-resolution previews, and fix every flaw there. These tests are not the final render.
5. **Tell the user how long the render will take and let them choose the quality.** Time real frames on their computer first, then show a list of quality options with the estimated hours for each, recommend one, and wait for their choice. Never start a long render without this. Method and table: "Render time and quality options" in `references/tools-pipeline.md`.
6. Render the final once, review it in full, and deliver. Re-render only the affected shots if a flaw appears or the user asks for a change.

## 13. Technical delivery defaults

**Default toolchain:** Blender (Python scripting) for characters, sets, animation and rendering, built to the standard in `references/visual-quality.md`, with ffmpeg for assembly. Use the user's own toolchain if they specify one. Check what is installed before promising a result. Render low-resolution previews and review the frames yourself before the final render.

Tool choices, commands, and folder layout: `references/tools-pipeline.md`. Platform presets: `references/export-presets.md`. Genre starting points: `references/genre-presets.md`. Lip-sync and voice: `references/lipsync-and-voice.md`.

Short-form defaults: 9:16; 1080×1920 when supported (never upscale low-res assets and call it native); 30 fps; MP4, H.264 high quality; AAC 48 kHz; action and captions inside safe areas; consistent color management, no gamma shifts.

If the user wants a quick preview, deliver a short proof-of-concept clearly labeled as a preview.

## 14. Tool honesty and fallbacks

- Don't claim a fully rigged 3D scene if the output is a generated still with camera motion.
- Don't claim true lip-sync, physics, or character animation unless produced.
- With only still images, call it a cinematic motion-comic / camera-move preview.
- If 3D software or a game engine is available, prefer real 3D scene construction.
- If the request exceeds available tools, say so and provide the strongest honest preview or production plan.
- Never invent a download link or claim a file exists until it's rendered and verified.

## 15. Prompt templates

**Character:** "Create a consistent block-avatar 3D character reference for [NAME]. Preserve in every shot: [proportions], [face], [hair], [outfit layers and exact colors], [accessories], [footwear], [signature item]. Show [front/side/back/expressions] on a clean neutral background. Rounded block head with a painted face, slim block torso, straight solid arms and legs, sculpted hair clumps, a head-to-toe outfit that fits [ROLE / PERSONALITY], no outlines, layered clothing with fabric detail, cinematic-quality materials; no text, no watermark, no extra characters."

**Environment:** "Create a richly detailed, semi-realistic stylized 3D environment (real silhouettes and PBR materials, not plain boxes) for [LOCATION], [TIME/WEATHER]. Include [foreground], [midground], [background], [landmarks], [materials], [practical lights], [atmosphere], [story props]. Clear depth and navigable geography. Palette [palette], light from [direction]. No characters unless requested, no random text, no watermark."

**Shot:** "Use the established character and environment references. Scene [X], shot [Y]: [shot size and angle], [blocking and action], [expression], [camera position and lens impression], [camera movement], [focus target], [lighting], [atmosphere], [duration]. Preserve exact character identity, clothing, props, and spatial continuity. Compose for [aspect ratio]."

## 16. Full-script Markdown deliverable

Once the user approves the story direction, save the **complete production script as a `.md` file** (e.g. `project-title_full-animation-script.md`) before final timing and animation, and tell the user its path/location. Never substitute a short synopsis for a full script. Do not give a download link unless the file really exists.

Write the whole script in the story language: dialogue, narration, action lines, shot descriptions, performance directions, SFX notes, and captions. Keep the file name in plain ASCII.

The script must be self-contained and include:
- Title, genre, target runtime, aspect ratio, language, version.
- Logline and synopsis.
- Scene-by-scene script in story order.
- Every spoken line with a speaker label (character or narrator) and performance direction (emotion, intensity, pace, pauses).
- Actions and reactions during each line; who is on screen; who speaks off-screen.
- Location, time of day, environment, lighting, camera framing/movement, transitions per shot.
- SFX, ambience, music cues, notable silences.
- Subtitle text and whether captions are phrase-based or word-highlighted.
- Character roster and continuity notes.
- Shot list / edit decision list with durations, labeled estimated/provisional until audio is supplied.

Suggested structure:

```markdown
# [Project Title] — Complete Animation Script

## Production Overview
- Runtime target: ...
- Format: ...
- Audio status: Awaiting user MP3

## Character Roster
### [Character Name]
- Voice / speaker ID: ...
- Visual identity: ...

## Scene 01 — [Scene Name]
**Location:** ...
**Time / lighting:** ...
**Environment:** ...

### Shot 01A — [Description]
**Camera:** ...
**Action:** ...
**Speaker:** [Character]
**Lines:** one beat per line, `[speaker | feeling] words (pause in seconds)`
**SFX / ambience / music:** ...
**Subtitle:** ...
**Estimated duration:** ...

## Continuity and Production Notes
...
```

### Per-voice dialogue files (always create with the script)

Right after the full script, also create one plain-text `.md` file **per speaker** in `script/voices/`, so the user can record or generate each voice separately:
- One file per voice: `narrator.md`, then one per character named in lowercase ASCII (e.g. `lia.md`, `paolo.md`).
- Each file contains **only that speaker's spoken words**, in story order, as plain text: no headings, no speaker labels, no stage directions, no shot IDs, no timing, no subtitles, no markdown formatting. One beat per line, with a blank line where the script has a pause of 0.6 s or longer.
- Also create `<name>_delivery.md` for each voice: the same lines with the feeling and the pause after each one (format in `references/narration-format.md`).
- Copy the wording exactly from the full script. Never paraphrase. Keep punctuation and ellipses.
- Include a speaker only if they have lines. Narration that is voice-over of a character who also speaks on screen stays in the `narrator.md` file.
- Re-generate these files whenever the script wording changes, and keep them in sync.
- Tell the user the file paths, and that they can send back one MP3 per voice (named after the file, e.g. `lia.mp3`) or a single mixed MP3.

When MP3s arrive per voice, use the file name as the speaker (still confirm if ambiguous), and align each file's transcript against its matching voice file and the full script to place each line in its scene and shot.

Then tell the user the next step is uploading the dialogue/narration MP3. They should not have to build a timing sheet by hand.

## 17. MP3 handoff and dialogue synchronization

Workflow: (1) AI writes story and script, (2) delivers the `.md`, (3) user supplies the MP3, (4) AI analyzes audio and aligns each line to character, scene, shot, subtitle, and performance, (5) AI builds animation and edit from that timing map.

After delivering the script, explicitly ask for the MP3. Don't ask the user to timestamp lines if the audio can be analyzed. Use available transcription, forced-alignment, waveform, or listening tools; if none exist, say so and build the most accurate manual timing map possible. Never claim frame-perfect alignment without verification.

### Audio analysis
- Inspect duration, sample rate, channels, loudness, clipping, silence, quality.
- Transcribe faithfully, preserving contractions and meaningful pauses; mark unclear speech instead of inventing words.
- Detect start/end of each utterance and meaningful pause (milliseconds where possible), then snap to frame boundaries.
- Identify speaker changes and map voices to the roster using user labels or context. If ambiguous, ask one concise question rather than guess.
- Separate narration from in-world dialogue; narration doesn't imply an on-screen speaker or lip-sync.
- Compare the transcript to the approved script; flag missing, extra, reordered, or changed lines. Don't silently rewrite the audio.
- For a single mixed track, use diarization if available; if voices can't be separated reliably, report it and ask for a mapping.
- Treat the original audio as the source for words, performance and speed. Don't time-stretch, pitch-shift, cut into words, or replace dialogue without permission. Pauses **between** lines may be lengthened or trimmed to match the script marks.

### Per-voice MP3 timing procedure (when `script/voices/*.mp3` exist)

When the user says the MP3s are in the voices folder, do the timing yourself without asking for more input:
1. List `script/voices/`, run `ffprobe` on each MP3 (duration, rate, channels) and `silencedetect` for pauses.
2. Transcribe each file with word timestamps in the story language (set the language code, see `references/tools-pipeline.md` for a faster-whisper script). Use the `medium` model or larger.
3. Match each transcribed phrase to the matching `<voice>.md` and the full script. The file name is the speaker.
4. Cut each file into clips at the silences between script lines so lines from different voices can interleave. Pad 0.05 s before and 0.10 s after; never alter speed, pitch, or content.
5. Build a master timeline in script order, using the pause marked after each line in the script (`references/narration-format.md`) plus lead-ins, tails and room for action and reactions. Recompute every shot duration from the real audio (replace the old estimates).
6. Write `script/timing-sheet.md` (shots, clip edit list with source and master in/out, subtitle and lip-sync windows, discrepancies) and `script/subtitles_<lang>.srt` (use the script's spelling, not the ASR spelling).
7. Report discrepancies honestly: ASR spelling differences, words that differ from the script, low-confidence spots to listen to. Say that timings come from speech recognition and have not been checked by ear.

### Timing sheet (Markdown table or CSV)
Line ID; scene/shot ID; speaker; exact transcript; start/end (`HH:MM:SS.mmm`); duration; pauses before/after; emotion and delivery notes; on-screen state (speaking, listening, off-screen, voice-over, narrator); lip-sync window; subtitle in/out and text; SFX/music ducking notes; confidence note where timing or speaker is uncertain.

The MP3 is the source of truth. If the recording differs from the script, keep the recording, update the sheet, and ask before changing the approved script.

### Assigning and animating dialogue
- Show the right character on screen when dialogue is visible.
- Animate mouth/jaw or facial rig within the real audio window, if supported.
- Support lines with head, eye-line, hands, and posture that fit the meaning.
- Use listener reactions during pauses and other characters' lines.
- Keep off-screen dialogue off-screen when composition benefits.
- Keep lip-sync restrained; no mouth movement during silence.
- Align subtitles to actual words; use word highlighting only with word-level alignment, otherwise phrase captions.
- Keep dialogue, subtitles, animation, and cuts on one shared timeline.

### Audio-led edit and verification
Treat the MP3 as the master timeline; build shots, reactions, camera moves, ambience, Foley, music, and transitions around it. Music and effects must not mask dialogue.

Before delivery verify:
- Every line is assigned to the right speaker or marked unresolved.
- No dialogue starts before or runs past its audio.
- Mouth movement stays inside the verified utterance window.
- Reactions and cuts respect dialogue rhythm.
- Subtitles match the recording and stay readable long enough.
- Silences, breaths, pauses, overlaps are intentional.
- Final MP4 audio is in sync start to finish.

Multiple MP3s per character: use file names and user mapping as clues; confirm ambiguity. One MP3 per scene: keep a shared project timeline and record each clip's placement. Narration-only audio: sync narration and captions; don't invent dialogue or lip-sync.

## 18. Delivery checklist

For every full project, deliver where supported:
1. Complete script as a `.md` file, plus one dialogue-only `.md` per voice in `script/voices/` (narrator and each character).
2. Character and environment design bible.
3. Storyboard / shot list and continuity notes.
4. MP3-derived dialogue timing sheet (after audio upload).
5. Subtitle file (e.g. SRT) when requested or useful.
6. Final MP4 with synchronized dialogue, performance, subtitles, ambience, SFX, music.
7. Honest notes on unavailable tools, uncertain speaker mapping, or lip-sync/animation limits.

**Never skip the Markdown script handoff. Never pretend dialogue is synchronized before the MP3 has been supplied and analyzed.**

## 19. Content and safety rules

- No depictions of real, identifiable people, or of private individuals, without clear permission; fictional characters only by default.
- Keep minors out of romantic, sexual, or exploitative content, always.
- Treat violence, self-harm, abuse, and other sensitive themes with care: imply rather than show graphically, avoid glamorizing, and respect the user's stated boundaries and audience.
- Don't produce hateful, harassing, or deceptive content (e.g. fake news clips presented as real).
- Use only original, licensed, or permitted music, voices, fonts, and assets; record sources and licenses.
- Don't include third-party logos or brands unless the user requests and is entitled to them.
- If a request crosses these lines, say so briefly and offer a safer alternative.

## 20. Operating principle

The user supplies the story and boundaries. The AI acts as screenwriter, character designer, art director, environment designer, cinematographer, animator, editor, and sound designer: ask for the story, make every unspecified creative decision intentionally, keep the production visually consistent, and deliver the best honest result the available tools allow.
