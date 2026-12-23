# Failure Catalogue

| Problem | Likely cause | Fix |
|---|---|---|
| Character looks different between shots | Identity description not repeated, no reference image | Re-prompt with the compact identity line plus reference image; lock palette and outfit in the continuity sheet |
| Outfit/prop changes mid-scene | Continuity not tracked | Add per-shot prop and outfit checklist; regenerate offending shots |
| Characters flip sides in dialogue | Crossed the 180-degree line | Re-plan camera positions on one side of the axis, or add a neutral shot to reset |
| Subtitles drift from speech | Timings from estimates or wrong frame rate | Re-time from the aligned transcript; convert to the project fps |
| Subtitles cover faces or sit in platform UI | Wrong safe area | Move to the lower safe area for the target platform |
| Mouth moves in silence | Lip-sync not gated by audio windows | Gate mouth shapes to utterance windows; force Closed otherwise |
| Dialogue masked by music | No ducking | Duck 6–12 dB under speech; lower music bed |
| Audio clicks or pops at cuts | Hard edits | Add 5–20 ms fades at every audio edit |
| Audio out of sync at the end | Variable frame rate or sample-rate mismatch | Convert to constant fps and 48 kHz before editing |
| Flat, slideshow feel | Static shots, no depth | Add motivated camera moves, foreground layers, parallax, ambient motion |
| Same shot size repeated | No shot plan | Rework the shot list for size/angle variety |
| Floating props or clipping | Bad contact | Fix hand/prop attachment; check seat and floor contact |
| Random text or fake logos in frames | Generator artifacts | Regenerate with "no text" and inspect each frame |
| Muddy or over-bloomed image | Excess post effects | Reduce bloom/sharpen/blur; check exposure |
| Black or frozen frames in render | Missing assets or encode error | Scrub the full render; re-render the bad range |
| Output stretched or letterboxed | Wrong aspect ratio | Verify the render size with ffprobe against the target |
| Story unclear | Exposition not visualized | Add inserts and reactions; cut redundant lines |
| Pacing feels rushed | Cuts on every sentence | Let key beats breathe; lengthen holds |
| Characters look like raw boxes / hard corners | No bevel or fabric detail on the block parts | Soft bevels on every block, fabric texture, layered clothing details, sculpted hair; see `visual-quality.md` §1 |
| Arm bends or looks like stacked squares | Elbow joint or split segments | One straight solid block per arm; rotate only at the shoulder; see `visual-quality.md` §1 |
| Every character looks the same | Only colors were changed, or the sample outfit was reused | Restyle every slot from hair to shoes for the role; see "Character styling" in `visual-quality.md` |
| Outfit does not fit the character | Clothes chosen before the personality and genre | Define the role first, then hair, face, clothes, shoes, accessories and colors |
| Red/pink patch under the eyes | Cheek/blush shape or decal | Remove it; keep clean skin tone unless requested |
| World looks like stacked boxes | Primitive-only environment | Real silhouettes, PBR textures, bevels, wear, clutter, vegetation; see `visual-quality.md` §3 |
| Plain, anonymous clothes | Colored tubes as outfits | Layered garments with cuffs, collars, hems, fabric bump, wear, wet look |
| Robotic, floaty movement | Linear keys, no overlap, foot sliding | Ease keys, add anticipation and overlap, IK-plant feet, hip/torso counter-motion |
| Rain moves upward or sideways | UV scroll / velocity sign wrong, or camera-attached card | Compare frames N and N+2; flip the sign; use world-space layers for wide shots |
| Rain hides the characters | Density/opacity too high, single thick layer | Cap coverage ~15-20 %, thin streaks, alpha 0.25-0.5, layered depth, halve in close-ups |
| Effect "doesn't fit" the scene | Not lit, no splashes, no sound match | Backlight streaks, add splashes/ripples/wet surfaces, sync thunder and rain audio |
| Script sounds read, not spoken | The user's text was used as is, long sentences, feelings named | Retell it in the format of `narration-format.md`: short beats, turns, exact numbers, planned pauses, underplayed feelings |
| Caption timing off | Wrong or auto-detected language in the alignment model | Re-time with `scripts/align_words.py` and the correct language code; report matched vs interpolated words |
| Blender "device lost" / crash during final | Too many parallel renders | Run 1-2 render processes at a time; resume only the missing frames |
| Frames show a back, a body filling the lens, or the camera inside a character | Background action between lens and subject, wrong facing or camera angle | Plan every shot explicitly, keep running/passing action behind the subject, face speakers toward the camera; see "Shot rules and frame review" in `tools-pipeline.md` |
| Weather effect or story prop missing | Never built, or hidden in the shot | Build it, or adapt the line with the user's approval; never silently drop it from the story |
| Action before a cut repeats after the angle changes (sits down / walks / any move again) | Each shot was animated as a fresh scene | Start each shot in the pose, position and held props the previous one ended with; animate continuous action once and cut between cameras |
