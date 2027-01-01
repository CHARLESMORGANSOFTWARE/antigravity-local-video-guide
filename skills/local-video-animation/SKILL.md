---
name: local-video-animation
description: Create or revise narrated and captioned videos from scripts, supplied stills, shot plans, or existing footage using lightweight local animation, Qwen3-TTS, offline ASR, Blender and FFmpeg. Use for multi-shot narrative films, source-preserving object or face motion, layered compositing, sound design and technical render verification; not a text-to-video model.
---

# Local Video Animation

Use the simplest proven technique for each shot. Preserve approved inputs and work in an isolated versioned project. The aim is a convincing, verifiable film, not maximum motion or an automatic claim of cinematic quality.

## Establish the job

Identify aspect ratio, duration, output location, source images/footage, exact spoken script, authorized voice and what must remain recognizable. Inspect existing tools, models, disk, memory and active jobs. Prefer healthy installed environments; don't install, download, change accounts, transmit private media or consume paid credits without appropriate authorization. Keep render caches separate from the source. Never interrupt another active render.

For multiple scenes, retain four production stages in [production.md](references/production.md): script, image manifest, filming/animation plan, separate sound cue sheet. Reuse supplied imagery. Add assets only where necessary and authorized.

## Choose the shot method

- Plain views/edits: FFmpeg trims/composites and gentle camera motion.
- Photographs: independent background, subject and prop mattes as needed. Preserve structure and faces; repair revealed edges.
- Object interaction: rigid objects and shared hand anchors, Blender 2.5D/3D layers, real transforms and occlusion.
- Atmosphere: move smoke, water, rain, beams or particles separately; account for effects already in the original still.
- Speaking characters: authorized footage or locally verified facial rig with timed visemes; stable gaze, eyelids and identity. Use narrator voiceover without artificial mouth movement when appropriate.

Read [animation.md](references/animation.md) for matching techniques. Preview representative action before committing. Prefer restrained movement over inventing limbs or distorting an identity.

## Use the accepted timeline

Render only approved spoken words, using existing authorized reference and a local voice model when available. Keep raw clips, hashes and QA receipts. Independent offline ASR detects substantive omissions and pronunciation problems; harmless spoken-equivalent transcription differences are not speech defects. Do not prompt the verifier with expected text. Repair only confirmed failing clips with bounded retries; never trim an active tail. Align captions/audio to accepted speech. Use one rational frame rate and sample clock. Keep effects and voice separate through final mix. No music unless authorized.

## Verify and deliver

Render to separate review/master folders. Inspect opening, middle, ending and action contacts in every shot: face/eyes, hands, props, opacity, crop, continuity, audible dialogue, timing and captions. Fix the smallest affected layer. Use the verification CLI with actual expected dimensions, FPS and frame count; for example:

    python3 {skill-directory}/scripts/verify_media.py output.mp4 --width 1080 --height 1920 --fps 30 --frames 780 --require-audio

The CLI cannot certify speech correctness, identity or visual quality; inspect independently. Report verified duration, resolution, output path, QC, render timing and remaining limitations. Preserve source, approved versions and sidecars. Private review does not imply public release approval.
