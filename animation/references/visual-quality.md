# Visual Quality Standard (characters, world, motion, effects)

This file is the quality bar for how the animation LOOKS and MOVES. Read it before building any character, set, rig, or effect. It exists because a first version made of raw boxes, shape-built faces, and an upside-down rain effect was rejected.

## 1. Character look: official block-avatar style

The default render of `scripts/build_character.py` is the approved look. The build stays the same for every character; the styling changes with each one.

**Build (fixed)**
- **Head:** a rounded, upright block-cylinder, wider than the neck, with small ears.
- **Torso and legs:** slim blocks with softly beveled edges. Each leg is one solid piece.
- **Arms:** each arm is one straight, solid, slim block. **Never bend the elbow or split the arm into segments.** Arms move only by rotating at the shoulder, and must overlap the torso so they look attached.
- **Hands and feet:** simple block hands without fingers; chunky block shoes with a separate sole.
- **No outlines, ever.** Forms separate through light, shadow and color.
- **Finish:** soft realistic light, fabric texture, natural skin. No clipping, gaps, ridges or hard seams.

**Face:** a painted texture on the front of the head, not modeled parts: oval dark eyes with highlights, brows, a simple mouth. Swap textures for expressions, blinks and speech.

**Hair:** sculpted 3D clumps with visible strands. Keep it low and tidy unless the character calls for volume. Check front, side and back.

## Character styling: dress the role

Decide who the character is first, then design everything from hair to shoes to match. A viewer should be able to guess the character's personality from a silent still.

Go through every slot for each character: **hair, face and makeup, top, bottoms, shoes, accessories, colors, posture.** No slot stays on a default.

| Character or story | Hair and face | Clothes and shoes | Colors |
|---|---|---|---|
| Emo | Long side fringe over one eye, dark hair with a colored streak, eyeliner, tired eyes | Black band-style hoodie or striped sleeves, skinny ripped jeans, studded belt, high-top sneakers or boots, wristbands | Black, charcoal, one accent such as red or purple |
| Sweet love-story lead | Soft waves or neat brushed hair, bright eyes, gentle smile | Knit cardigan, dress or tidy shirt, clean shoes, ribbon or small necklace | Cream, blush pink, soft blue |
| Athlete | Short or tied-back hair, confident brows | Jersey or track jacket, shorts, sports shoes, wristband | Team colors, white |
| Rich or strict | Sleek hair, sharp brows | Fitted blazer, pressed trousers, polished shoes, watch | Navy, white, gold |
| Shy bookworm | Simple hair, glasses, soft brows | Oversized sweater, plain trousers, worn loafers, book bag | Muted green, brown, beige |
| Horror victim or ghost | Messy or wet hair, dark-ringed eyes | Torn or dated clothes, dirty or missing shoes | Desaturated, cold |

These are examples, not a fixed list: work out the look for any role the same way.

- Fit the genre, setting, era, weather and the character's age and means as well as their personality.
- Give each main character a different silhouette, hairstyle and main color, so they are never mistaken for each other.
- Change the clothing **shapes**, not just the colors. A recolored hoodie is not a new character.
- Let the outfit follow the story: an emotional change can show in hair, neatness or color. Otherwise keep it identical in every shot.
- Avoid stereotypes: add one detail that is personal to this character.
- No real band names, brands or logos.
- Write the full outfit in the character bible. Fix every flaw you can see, then show one finished render for approval before animating.

## 2. Clothing: real garments, not colored boxes

- Build clothes as **separate garment layers** that sit slightly off the body: sleeves with cuffs, collars/necklines, hems, waistbands, pockets, seams, buttons/zippers where fitting, shoe soles and laces, socks.
- Fabric materials: base color + a procedural or tiled **fabric bump/normal** (weave, knit, denim) + proper roughness (cotton ~0.8, denim ~0.9, polyester slightly lower). Add subtle wear: wrinkles at elbows/knees via a bump/normal mask or small sculpted folds, uneven fade near hems.
- Fit and silhouette follow personality and weather: loose/rolled sleeves, tucked vs untucked, a jacket that hangs, a skirt hem that sways, wet clothes darker and clinging in rain (darken base color, lower roughness, add a subtle wet sheen when it rains).
- Clothes must fit the setting, era, and region (see `story-writing.md`): e.g. a vendor's apron and slippers, a school or office uniform, a jersey and denim shorts. Never leave anyone in an anonymous solid-color tube.
- Accessories matter as story devices: watch, bag strap, hair clip, ID lace, ring, glasses. Keep exact placement across shots.
- Cloth secondary motion: hems, sleeves, hair, bag straps, and loose garments lag and settle (use soft-body-light, cloth-lite, or hand-keyed overlapping rotation on helper bones).

## 3. World and props: realistic detail, not "primitives only"

Go for stylized-realistic: believable proportions, materials, wear, and clutter. A viewer should see **detail up close**.

- **Never build buildings, vehicles, furniture, trees, or signs from plain boxes with flat colors.** Use real silhouettes: pitched roofs with overhang and fascia, window frames with glass and curtains, doors with panels/handles, corrugated tin sheets, concrete block texture with mortar, paint peeling, stains, wires and poles with insulators, rounded vehicle bodies with wheel arches, bumpers, headlights, mirrors, painted details, grills, and detailed interiors visible through windows.
- Materials: use PBR materials with texture detail (procedural noise bump, brick/concrete/asphalt/wood-grain/metal-rust/gravel). Roads have cracks, patches, lane markings, puddles, manhole covers, curbs with chips; ground has gravel, weeds at edges, litter, drains.
- Beveled edges everywhere (small bevel catches light and removes the "CG box" look). Add trim, gutters, signs with real printed shapes (no fake text unless it's legible and intended), bolts, hinges.
- Vegetation: trees with trunk taper, branching, and leaf-card clusters or layered leaf meshes; palms with curved fronds; grass tufts and bushes; not a cylinder with a cone.
- Set dressing density: every location has layered foreground, midground, background; small life (litter, plants, hanging laundry, bags, bottles, stickers, shadows of wires).
- Atmosphere: soft light falloff, ambient occlusion contact shadows, light haze, distance fade, rim light on edges, gentle color grading. Use depth of field only to guide attention, never to blur the characters.
- Keep background extras at the same quality as the leads (same style, clothed, textured), only simpler animation.

## 4. Motion: believable, weighted, layered

- **Ease everything.** No linear interpolation on body motion. Use Bezier/ease-in-out; vary timing so beats are not metronomic.
- **12 principles in practice:** anticipation before big actions (crouch before a run, wind-up before a throw), follow-through and overlap (arms, hair, clothes, held objects trail the body by 2-4 frames), arcs (hands and heads move on curves), squash/stretch kept subtle, slow-in/slow-out, secondary action, appeal, staging, timing.
- **Weight and contact:** hips shift over the planted foot; feet never slide (plant with IK, lock while on the ground); heel-strike then toe roll; the torso counter-rotates against the hips; head stays stable while the body bobs; landing and sitting compress then settle.
- **Walk/run cycles:** natural stride length vs speed (no ice-skating), arm swing opposed to legs, vertical bob of the pelvis, slight lean forward when running, a visible start (acceleration) and stop (deceleration), turning with a lead-in of the head then the body. Different characters get different gaits.
- **Acting:** eye darts and saccades, blinks every 2-6 s (not synchronized, sometimes double), brow motion on emphasis, head tilts and nods on speech beats, breathing visible in the chest/shoulders, weight shifts every few seconds, hands doing something purposeful (fidgeting, holding, gesturing) rather than hanging dead.
- **Emotion through restraint:** small, specific movements: a held breath, a lowered gaze, hands tightening on an object, a delayed reaction. Let beats breathe before the next move.
- **Interaction:** hands actually grip props (fingers wrapped around the handle), objects react to contact, characters lean on or touch what they stand near. Two characters in a scene react to each other (turn, glance, step back).
- **Camera:** keep subtle handheld/breathing drift and rack-focus on emotional beats; slow push-ins on feelings; vary shot size and angle. Preserve what already works (cuts, angles, and expressions are strengths: improve, don't discard).

## 5. Effects: correct, subtle, never in the way

**Mandatory effect sanity checks before any full render** (render 2 frames 1-2 apart and compare, or a 12-frame test):

1. **Direction of motion.** Rain, snow, falling leaves, sparks, dust, water drops move in the physically correct direction. Rain falls DOWN and slightly slanted with the wind; embers/sparks/steam go UP; fog drifts sideways slowly. After building any scrolling/UV-animated/particle effect, verify by comparing frame N and N+2: streaks must shift downward for rain. If it goes up, flip the sign of the UV scroll/velocity (a texture scroll of +V often moves the pattern visually **down** only if the V axis is inverted: test, don't assume).
2. **Speed matches scale.** Rain drops fall 8-10 m/s equivalent: fast, multiple streak lengths per frame, with motion-blur style streaks; not slow floating lines. Snow is slow and drifts.
3. **Camera independence.** If effects are attached to the camera (cards, overlays), they must not drag with camera rotation in a way that makes rain look like it's swinging with the lens. Prefer world-space particles/volumes for wide shots and a thin screen-space layer only for close-ups.
4. **Density and opacity caps.** Effects must never hide the subject. Hard limits: rain covers at most about 15-20 % of the frame area at peak, individual streaks thin (1-2 px at 720p, 2-3 px at 1080p), alpha 0.25-0.5, mid-gray/white with slight blue, brighter only where lit. Keep the faces of the speaking characters clearly readable. In close-ups lower the density by half again. If a face is hidden by the effect, the effect is too strong.
5. **Layers and depth.** Use 2-3 layers (near/mid/far) of different size, speed, and blur, instead of one thick uniform curtain. Far rain is fainter and softer; near rain is sparse and bigger.
6. **Match the lighting.** Rain streaks are visible mostly where backlit or in light cones (streetlights, headlights); in dark areas they almost vanish. Add ground splashes, ripples/puddles, wet-surface sheen, dripping eaves, and darker wet clothes and surfaces, so the rain feels like it belongs to the world.
7. **Sync with sound.** Thunder follows flashes by a delay that fits the distance; rain loudness follows the visible intensity; mute or soften rain when the story goes inward or under shelter.
8. **Lightning/flash:** 2-6 frames, quick decay, never strobing; only when the script wants it.
9. **Bloom, glow, vignette, grain, fog, god-rays:** each is subtle. If you can see the effect before you see the story, reduce it.

After the test renders, view them at full size and confirm: direction correct, subject readable, effect not distracting. Then render everything.

## 6. Production check (additions to QC)

Before the full render, produce and inspect:
- A **turnaround/expression sheet** per main character (front/side/3-4, neutral/smile/sad/surprised/speaking) and confirm: official block build, straight arms, outfit that fits the role from hair to shoes, no outlines, no gaps or clipping from any angle, readable face, no blush marks under eyes.
- A **set beauty frame** per location with props visible; look for "box" looks and fix them.
- A **motion test** (walk, run, sit, gesture) viewed as video frames; confirm no foot sliding, no robotic timing.
- An **effects test** (rain/wind/flash) at the target resolution; confirm correct direction and density.

Use the best render resolution the time budget allows, state the real resolution honestly, and do not claim details or settings that were not produced.
