# Local AI Video Animation
### An installable Agent Skill for Codex, Antigravity and compatible assistants

Turn a script and a collection of stills into a narrated, animated, captioned film with a lightweight local production pipeline. Direct individual shots instead of regenerating every frame: use rigid layered motion, controlled camera moves, occlusion, procedural effects, source-preserving facial animation, local voice synthesis and FFmpeg assembly.

**Design principle: elegance through simplicity.** Use the smallest technique that achieves the shot. Keep approved assets, frame clock and dialogue stable; make revisions local to the affected scene.

This repository contains a production guide, portable Agent Skill, shot-plan example and media-verification CLI. It is not a text-to-video diffusion model. The demonstrated render, narration and verification stages ran locally on Apple Silicon; imagery may be supplied or created separately.

## See the results

Two recent productions using the workflow. These finished AI-assisted dramatizations are illustrative examples, not training assets or sponsored footage.

| Charlie After Dark — The Alien Abduction | Love's Travel Stop — The Bus Trip |
| --- | --- |
| [![Charlie After Dark preview](examples/charlie-after-dark.jpg)](https://github.com/CHARLESMORGANSOFTWARE/antigravity-local-video-guide/releases/download/v1.0.0/Charlie-After-Dark-Alien-Abduction.mp4) | [![Bus trip preview](examples/bus-trip.jpg)](https://github.com/CHARLESMORGANSOFTWARE/antigravity-local-video-guide/releases/download/v1.0.0/Loves-Travel-Stop-Bus-Trip.mp4) |
| 26 seconds, 1080 × 1920, 30 fps; ten shots; moving beam, rigid props, composited art, synchronized dialogue and targeted gaze/landing repairs. [Watch Reel](https://www.instagram.com/reel/DhqfP2glQ_k/) · [Download MP4](https://github.com/CHARLESMORGANSOFTWARE/antigravity-local-video-guide/releases/download/v1.0.0/Charlie-After-Dark-Alien-Abduction.mp4) | 87.27 seconds, 1920 × 1080, 30 fps; ten shots; local voiceover, timed captions, camera choreography and original procedural sound effects. [Download MP4](https://github.com/CHARLESMORGANSOFTWARE/antigravity-local-video-guide/releases/download/v1.0.0/Loves-Travel-Stop-Bus-Trip.mp4) |

[Charlie technical QC](examples/charlie-after-dark-qc.json) · [Bus-trip technical QC](examples/bus-trip-qc.json)

The bus-trip master has 2,618 frames; its final frame render took 60.32 seconds (85.38 seconds for the final render-stage processing and encode) on an M4 Mac mini with 16 GB unified memory. These are observed timings for this particular film and cached workflow, not total creative-production time or a performance guarantee. Visual motion is intentionally limited when a still cannot support a believable new pose.

## Install the skill

With a GitHub CLI release that supports Agent Skills:

    gh skill install CHARLESMORGANSOFTWARE/antigravity-local-video-guide local-video-animation --agent codex --scope project

For Antigravity, use the same command with --agent antigravity. Or copy the entire [skills/local-video-animation](skills/local-video-animation) directory to a compatible agent's skills directory. For project-scoped Codex, that is .agents/skills/. The original [Antigravity narration guide and master prompt](docs/antigravity-narration-guide.md) is preserved for readers who prefer copy-and-paste instructions.

Example request:

> Use $local-video-animation. I have a 60-second script and ten source images. Prepare a scene manifest, generate local narration using my authorized voice, design animation and sound effects shot by shot, make a short motion preview, then export and verify a vertical 1080p H.264/AAC film. Inspect my existing setup first.

## The workflow

    Script → Images → Filming & animation plan → Sound effects cue sheet
       → Local TTS + ASR + frame timeline
       → Blender / image compositor → FFmpeg + captions + audio
       → Decode, inspect, verify → MP4 + SRT + QC receipt

- **Four separate prompts:** narrative, coherent images, filming/animation, and sound effects. Start with around ten story beats for a short film; adapt to the story.
- **Layered photo motion:** clean background plates, rigid cutout props, hand anchors, animated atmospheric layers and foreground occlusion. Use Blender when depth/contact dictates the motion; do not stretch a whole photograph.
- **Facial continuity:** source-preserving face and eye regions, restrained gaze/blinks, audio-aligned mouth shapes when the character is actually speaking. Narrated films need not animate artificial lip-sync for every person.
- **Voice and sound:** local Qwen3-TTS with an authorized reference, offline faster-whisper verification, original Foley/SFX and frame-locked captions. No paid transcription API required. Use only authorized sound.
- **Quality control:** word/tail verification, per-shot preview, exact frame/sample timing, output checksums, full decode, visual review and targeted retakes.

## Hardware and tools

Tested on Apple Silicon (M4, 16 GB unified memory). Start with existing FFmpeg/ffprobe, Python, local TTS and ASR environments; optionally reuse Blender, OpenCV, Apple Vision and a compatible facial rig. Verify installed capabilities rather than assuming command options. CPU encoding is a portable fallback; macOS VideoToolbox is optional. Windows/Linux render and ASR paths can use compatible tools, but MLX narration specifically requires Apple Silicon.

Core rendering does not require cloud services. Initial installs/model downloads and optional image generation may need internet and permission. Use authorized references, voices, footage, artwork and sound. Model and dependency terms remain their own.

## Repository contents

- [Agent Skill](skills/local-video-animation/SKILL.md) — discovery metadata and repeatable workflow.
- [Production reference](skills/local-video-animation/references/production.md) — four prompts, shot plan, frame clock, speech and sound.
- [Animation reference](skills/local-video-animation/references/animation.md) — layered Blender, facial continuity, effects and recovery.
- [Media verification CLI](skills/local-video-animation/scripts/verify_media.py) — format checks, full decode, exact frame count and SHA-256.
- [Original narrated-video implementation guide](docs/antigravity-narration-guide.md) — Qwen3-TTS, faster-whisper and FFmpeg reference scripts.
- [Release v1.0.0](https://github.com/CHARLESMORGANSOFTWARE/antigravity-local-video-guide/releases/tag/v1.0.0) — two finished example videos.

## Run a minimal local verification test

Requires Python 3 and FFmpeg/ffprobe on PATH. Makes a synthetic two-second video in a temporary directory (no models, imagery, internet or user data).

    python3 skills/local-video-animation/scripts/smoke_test.py

For a finished film, use the actual declared format and frame count:

    python3 skills/local-video-animation/scripts/verify_media.py film.mp4 --width 1080 --height 1920 --fps 30 --frames 780 --require-audio

A technical pass is necessary, not sufficient: listen to the real mix, inspect the actual frames and compare spoken words with the approved script.

## Learn more

- [Agent Skills specification](https://agentskills.io/specification)
- [GitHub CLI skills](https://cli.github.com/manual/gh_skill)
- [FFmpeg documentation](https://ffmpeg.org/documentation.html)
- [Blender Manual](https://docs.blender.org/manual/en/latest/)

Questions and improvements are welcome through repository issues. Include OS/tool versions, a minimal synthetic reproduction and expected versus observed results. Do not share private photos, voices, credentials or entire project directories.
