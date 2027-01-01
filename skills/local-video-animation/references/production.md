# Production planning and timing

## Four-stage prompts

1. **Script:** Write complete narration/dialogue. Separate spoken words from production notes. Number beats S01, S02, etc.; preserve intended facts, reveal and ending.
2. **Images:** Map approximately ten coherent images to the script. Maintain identity, wardrobe, location, proportions, lighting and screen direction. Identify exact approved art, what stays fixed, what moves, clean plates/masks and missing views. Do not regenerate supplied sources for convenience.
3. **Filming and animation:** Specify camera/lens, action, start/end poses, movement window, locked regions, technique, occlusion, cut timing and QC risks for every shot. Plan around actual imagery.
4. **Sound:** Specify dialogue or visual event anchor, source, onset, length, gain relative to speech, panning, transitions, silence. Preserve spoken words. Create or use authorized sound effects only.

Retain four accepted prompt files and corresponding source assets. Around ten images is a useful starting point, not a required number.

## Shot-plan sketch

This is planning metadata, not a universal renderer input. Adapt fields to actual local tools.

    {
      "master": {"width": 1080, "height": 1920, "fps_num": 30, "fps_den": 1, "audio_hz": 48000},
      "scenes": [{
        "id": "S01",
        "image": "assets/scene-01.png",
        "narration": "A small object moves across the table.",
        "minimum_seconds": 4,
        "motion": "Rigid translation, anchored grip, static foreground occluder.",
        "sfx": [{"anchor": "contact", "asset": "effects/soft-tap.wav", "gain_db": -18}]
      }]
    }

After accepted speech, take the larger of the minimum and actual voice duration plus pre/post-roll. Quantize upward to whole frames. Preserve reaction beats and deliberate silence. Use half-open intervals (start inclusive, end exclusive). Convert frame f to audio sample round(f × sample_rate × fps_den / fps_num). At 30fps and 48kHz each frame is exactly 1600 samples. Count overlaps once. For intentional digital silence, apply the zero interval last after filters that may create ringing.

## Tool map

| Purpose | Typical tools |
| --- | --- |
| Script and images | Agent with supplied sources; authorized image generation optional |
| Local speech | Qwen3-TTS with MLX (Apple Silicon); authorized voice anchor; isolated venv |
| Speech QA and word timestamps | Offline faster-whisper; other compatible local ASR |
| Captions | SRT + FFmpeg/libass, Swift/AppKit PNGs on macOS or equivalent overlays |
| Motion/mattes | Blender headless, OpenCV, Apple Vision if installed, tested facial rig |
| Assembly/QC | FFmpeg, ffprobe H.264/AAC; VideoToolbox optional |

The original repository narration guide has reference implementations. Check actual model and tool version before adapting.

## Speech and sound QA

- Store input script, voice reference identity/hashes, accepted PCM and QA receipt per scene.
- ASR is useful evidence, not proof. Normalize only documented spoken-equivalent variants (e.g. "sales people" vs "salespeople", digits vs written numbers). Confirm substantive words, numbers, names and endings independently. Don't weaken quality to make a render finish.
- Keep effects in isolated stems; anchor to actual words or frames. Use fades, panning, narration ducking, headroom and peak checks. For mono, check normalized downmix separately from stereo true peak.
- Retake only the failed section; reuse accepted unchanged clips and images. Keep versioned seeds, scene inputs, and sidecars.
