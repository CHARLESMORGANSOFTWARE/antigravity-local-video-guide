# Antigravity + Qwen3-TTS + FFmpeg: Local AI Video Production Guide

A portable, self-contained setup guide and master prompt for **Antigravity (Gemini)** that turns user-written scripts and image prompts into polished, narrated, captioned MP4 videos using **100% local, zero-subscription voice synthesis, speech verification, and FFmpeg video assembly**.

> **What this pipeline builds:** Given a script and scene-by-scene image prompts, Antigravity generates cohesive scene visuals, narrates them in a consistent local **Qwen3-TTS** voice, verifies pronunciation and aligns word-level captions with local **faster-whisper**, and compiles a broadcast-clean H.264/AAC MP4 with **FFmpeg** (Ken Burns motion, framing, smooth transitions, synced captions, loudness-normalized audio, and optional auto-ducked music).

```mermaid
flowchart LR
    U["User Script + Image Prompts"] --> A["Antigravity / Gemini"]
    A --> P["Step 0: Ask User for Local Paths"]
    P --> I["Generate Scene Images"]
    P --> V["Qwen3-TTS MLX Narration"]
    V --> W["faster-whisper QA & Word Timestamps"]
    I --> F["FFmpeg Video Assembly"]
    W --> F
    F --> Q["ffprobe + Decode + Visual Contact-Sheet QA"]
    Q --> O["Final Polished MP4 + SRT"]
```

---

## Table of Contents

1. [Prerequisites & Hardware](#1-prerequisites--hardware)
2. [Quickstart: How to Use This with Antigravity](#2-quickstart-how-to-use-this-with-antigravity)
3. [Antigravity Master Prompt (Copy & Paste)](#3-antigravity-master-prompt-copy--paste)
4. [Installation Reference (FFmpeg, Qwen3-TTS MLX & faster-whisper)](#4-installation-reference-ffmpeg-qwen3-tts-mlx--faster-whisper)
5. [Reference Pipeline Scripts (Voice, QA, Captions & FFmpeg Assembly)](#5-reference-pipeline-scripts-voice-qa-captions--ffmpeg-assembly)
6. [Hardware Hygiene & Troubleshooting](#6-hardware-hygiene--troubleshooting)

---

## 1. Prerequisites & Hardware

| Component | Recommended Setup | Notes |
| --- | --- | --- |
| **OS & Hardware** | macOS on Apple Silicon (M1/M2/M3/M4, 16 GB+ unified memory) | Uses `mlx` / `mlx-audio` on Metal GPU for fast local Qwen3-TTS. See [Non-Apple-Silicon Note](#non-apple-silicon-note) for Linux/Windows CUDA/CPU. |
| **Python** | Python `3.12` | Clean isolated virtual environments (no system Python pollution). |
| **Video Engine** | `ffmpeg` & `ffprobe` (with `libx264`, `aac`, `libass` / `ass` filter) | On macOS, default `brew install ffmpeg` omits `libass`; use `brew install ffmpeg-full` (see [Section 4.2](#42-install-ffmpeg-with-libx264-aac-and-libass)) if burning in captions. |
| **Disk Space** | ~6–8 GB free (external SSD recommended if internal drive is tight) | ~2.2 GB for Qwen3-TTS VoiceDesign 4-bit, ~2.2 GB for Qwen3-TTS Base 4-bit, ~350 MB for `faster-distil-whisper-small.en`, plus project media. |
| **AI Agent** | Antigravity (Gemini) with shell + image generation enabled | Metal GPU inference on macOS requires running MLX commands outside restrictive sandboxes. |

---

## 2. Quickstart: How to Use This with Antigravity

1. Open **Antigravity** (in any workspace or a new chat).
2. Copy the entire prompt inside [Section 3: Antigravity Master Prompt](#3-antigravity-master-prompt-copy--paste) and paste it into your chat—or simply point Antigravity at this GitHub file and say: *"Follow the Antigravity Master Prompt in this guide."*
3. Antigravity will **first ask you where to store everything on your machine** (tools, models, working project folder, and final video outputs), check or install the local toolchain, collect your script and image prompts, and run the complete video assembly workflow end-to-end.

---

## 3. Antigravity Master Prompt (Copy & Paste)

Copy everything inside the block below and give it to Antigravity / Gemini:

````markdown
You are my AI Video Production Engineer. Your job is to set up (if needed) and run a complete local video creation pipeline combining:
1. Scene images generated from my image prompts (using your image-generation capability, or images I provide),
2. Local Qwen3-TTS MLX narration (using `VoiceDesign` to create a voice anchor or `Base` to keep one consistent cloned voice across every scene),
3. Local `faster-whisper` ASR for automated narration quality checks and word-level caption timestamps, and
4. FFmpeg to assemble, mix, caption, and verify a polished final MP4 video.

Follow these phases strictly in order. Never skip Phase 0, Phase 4, or Phase 5.

---

### PHASE 0 — ASK WHERE EVERYTHING SHOULD GO (MANDATORY FIRST STEP)
Before downloading any models, creating virtual environments, or writing project files, ask me where I want each of the following stored on my machine (suggest sensible defaults and mention that an external SSD works great for the ~5 GB model cache):
1. **Tools & Virtual Environment Directory (`TOOLS_DIR`)** — where helper scripts and Python venvs live (e.g., `~/ai-video-tools`).
2. **Model Cache Directory (`HF_CACHE_DIR`)** — where Hugging Face Qwen3-TTS & Whisper weights (~5 GB total) are downloaded (e.g., `<TOOLS_DIR>/hf-cache`).
3. **Project Working Directory (`PROJECT_DIR`)** — where scene images, raw narration WAVs, scripts, and intermediate FFmpeg segments go (e.g., `~/Videos/ai-video-projects/<project-slug>`).
4. **Final Output Directory (`OUTPUT_DIR`)** — where the finished `.mp4`, optional clean master, and `.srt` captions should be delivered.

Wait for my confirmation on these paths before installing or writing anything.

---

### PHASE 1 — CHECK & INSTALL THE LOCAL STACK
Once I confirm my paths:
1. Check whether `ffmpeg`, `ffprobe`, `python3.12` (or `python3`), the Qwen3-TTS MLX venv, the `faster-whisper` ASR venv, and the model weights already exist at my chosen paths. Do not reinstall or redownload anything that is already present and healthy.
2. Install any missing components into `TOOLS_DIR` and `HF_CACHE_DIR`:
   - **FFmpeg:** Verify `ffmpeg -version` includes `libx264` and `aac`, and check `ffmpeg -hide_banner -filters | grep -E '\bass\b'` for `libass` caption burning. On macOS, standard `brew install ffmpeg` no longer includes `libass`; install `brew install ffmpeg-full` and prepend `/opt/homebrew/opt/ffmpeg-full/bin` to `PATH` (or fall back to Pillow transparent PNG caption overlays if `libass` is unavailable).
   - **Qwen3-TTS MLX venv (`$TOOLS_DIR/.venv-tts`):** Install `mlx`, `mlx-audio`, `soundfile`, `numpy`, `scipy`, `huggingface-hub`, and `transformers`.
   - **ASR / Caption venv (`$TOOLS_DIR/.venv-asr`):** Install `faster-whisper` in a separate lightweight venv so its dependencies never conflict with `mlx-audio`.
   - **Download models into `$HF_CACHE_DIR`:**
     - `mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit` (for creating a brand-new narrator voice from a text description)
     - `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit` (for locking one consistent voice across all scenes via a reference audio anchor)
     - `Systran/faster-distil-whisper-small.en` (for offline CPU `int8` QA and word-level caption alignment)
3. **Run a Quick Setup Smoke Test:** Before generating project assets, confirm (a) `ffmpeg` and `ffprobe` respond cleanly (and whether `ass` filter is available), (b) `.venv-tts` imports `mlx` and `mlx_audio` with Metal GPU access, and (c) `.venv-asr` loads `Systran/faster-distil-whisper-small.en` offline from `$HF_CACHE_DIR`.
4. **Apple Silicon Execution Rules:**
   - MLX needs macOS Metal GPU access. When running Qwen3-TTS commands from an agent tool sandbox, request/use unsandboxed execution so Metal works.
   - Never run two MLX renders at the same time on 16 GB unified memory. Use a file lock (`fcntl`) and call `mx.clear_cache()` after every scene.
   - Set `HF_HOME="$HF_CACHE_DIR"` (and `HF_HUB_OFFLINE=1` + `TRANSFORMERS_OFFLINE=1` once models are downloaded).

---

### PHASE 2 — COLLECT THE CREATIVE BRIEF & LOCK THE VOICE
Ask me for (or confirm from what I already provided):
1. **Format & Resolution:** Vertical `9:16` (`1080x1920` for Shorts/Reels/TikTok) or Horizontal `16:9` (`1920x1080` for YouTube), target frame rate (`30 fps` default).
2. **Scene List:** For each scene:
   - Exact spoken narration line (keep each scene under ~50 words for clean prosody; split long paragraphs into natural scenes/chunks).
   - My image prompt (or path to an existing image/clip I want to use).
   - Any pronunciation overrides (e.g., tricky proper nouns mapped to phonetic spelling for synthesis only, while keeping canonical spelling in on-screen captions).
3. **Visual Style & Polish Options:**
   - Shared art direction across all generated images so scenes look cohesive.
   - Burned-in captions (`on`/`off`, plus standalone `.srt` and optional clean no-caption master).
   - Optional background music file (or subtle synthesized ambient pad, or voice-only).
   - Optional opening title / closing end card.
4. **Narrator Voice Anchor:**
   - **Option A — Design a New Voice:** Ask how the narrator should sound (tone, age, pacing, warmth, style). Use `Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit` (`model.generate_voice_design(...)`) to generate a 15–22 second anchor sample (`anchor.wav` + `anchor.txt`) in `$PROJECT_DIR/voice-anchor/`. Let me listen/approve it (or regenerate with tweaks) before narrating the full video.
   - **Option B — Clone a Provided Reference Clip:** Convert my reference audio to 24 kHz mono `PCM_16` WAV (`anchor.wav`) and save its exact transcript in `anchor.txt`.
   - Once the anchor is approved, use `Qwen3-TTS-12Hz-1.7B-Base-4bit` with `ref_audio=anchor.wav` and `ref_text=anchor.txt` for every scene so the voice never drifts between cuts.

---

### PHASE 3 — RUN THE VIDEO ASSEMBLY ACTION
Execute the full pipeline inside `$PROJECT_DIR` using clean, inspectable scripts (`project.json`, `generate_voice.py`, `align_captions.py`, `assemble_video.py`):

1. **Generate Scene Images:**
   - For each scene with an image prompt, generate a high-resolution image matching the target aspect ratio (`9:16` or `16:9`) using your image-generation tool, appending our agreed shared visual style and avoiding baked-in text unless requested.
   - Save images sequentially as `$PROJECT_DIR/images/scene-01.png`, `scene-02.png`, etc. Visually inspect them to confirm quality and framing before assembly.

2. **Synthesize & Quality-Check Narration (Qwen3-TTS Base + faster-whisper):**
   - For each scene, generate 24 kHz mono `PCM_16` WAV using `Qwen3-TTS-12Hz-1.7B-Base-4bit` (`temperature=0.66`, deterministic seed per scene, `max_tokens=1600`).
   - **Never trim raw Qwen audio tails.** Instead, run up to 3 attempts per scene (incrementing seed on retry) and check:
     - Finite, non-silent audio (`abs(x).max() > 0.01`, length > 0.5 s).
     - **Quiet-tail check:** Final 20 ms RMS `<= max(0.008, overall_rms * 0.20)` so the last syllable is never cut off.
     - **ASR verification (`faster-whisper` CPU `int8`):** Word similarity against the target line `>= 0.88` and intact final words (`tail_ok`).
   - Keep the best-scoring take, save a JSON receipt per scene (duration, similarity, SHA-256), and call `mx.clear_cache()` after every scene.

3. **Align Word-Level Captions (`faster-whisper`):**
   - Run `faster-whisper` (`word_timestamps=True`) on each approved scene WAV.
   - Align the **canonical script words** (not raw ASR spelling) to the observed word timestamps using `difflib.SequenceMatcher`.
   - Group into crisp, readable subtitle cues (max ~36–40 characters or 6–7 words per cue, breaking cleanly at sentence punctuation).
   - Compute each scene's exact timeline duration directly from its WAV duration plus a natural pause (`0.28 s` between scenes; `1.5–2.0 s` extra hold on a closing card). Never speed-up or cut off speech.
   - Write `$PROJECT_DIR/captions/captions.srt` and a styled `$PROJECT_DIR/captions/captions.ass` with mobile-safe margins (for `9:16`, keep captions comfortably above the bottom 20% UI zone), clean bold sans-serif typography, dark outline, and subtle shadow.

4. **Assemble & Mix with FFmpeg:**
   - **Framing & Motion:**
     - If an image matches the target aspect ratio, supersample and apply a gentle, jitter-free Ken Burns `zoompan` (slow zoom `1.00x -> 1.04x` at `30 fps`, `setsar=1`).
     - If an image has a mismatched aspect ratio (e.g., square `1:1` in a `9:16` frame) and cropping would cut off the subject, composite the scaled foreground cleanly centered over a softly blurred, darkened full-bleed background of the same image.
   - **Transitions:** Apply clean, subtle fade-in/fade-out (`0.14 s`) or smooth `xfade` between scenes without breaking audio sync.
   - **Audio Mixing:**
     - Concatenate scene WAVs with exact inter-scene silence padding so audio and video timelines stay locked frame-for-frame.
     - Normalize speech to `-16 LUFS` (`loudnorm=I=-16:TP=-1.5:LRA=11`, 48 kHz).
     - If background music was provided, loop/trim to the video length, fade in (1.5 s) and fade out (2.0 s), and auto-duck it cleanly underneath speech (`sidechaincompress` or `-25 dB` bed) before final limiting.
   - **Final Encode:**
     - Render `<OUTPUT_DIR>/<project-slug>.mp4` with burned-in `.ass` captions (and `<OUTPUT_DIR>/<project-slug>-clean.mp4` if requested) plus `<OUTPUT_DIR>/<project-slug>.srt`.
     - Use universal H.264/AAC settings: `-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart`.

---

### PHASE 4 — MANDATORY VERIFICATION GATE
Before declaring the video complete, run all three checks and inspect the outputs:
1. **Stream & Metadata Audit (`ffprobe`):** Confirm exact resolution (`1080x1920` or `1920x1080`), frame rate, `h264` + `yuv420p`, `aac` audio track present, and total duration matches the scene timeline.
2. **Full Decode Integrity:** Run `ffmpeg -v error -xerror -i "<final.mp4>" -f null -` and verify exit code `0` with zero errors.
3. **Visual Contact-Sheet Inspection:** Extract a 3×2 contact sheet PNG evenly across the finished MP4 using FFmpeg and inspect the image directly to verify:
   - No stretched or awkwardly cropped subjects,
   - Captions are crisp, legible, and inside safe margins,
   - No black frames or broken overlays.

If anything fails QA, fix the root cause and re-verify before handing off.

---

### PHASE 5 — DELIVER & SUMMARIZE
Return a concise delivery summary with:
- Exact paths to the final `.mp4` (and `.srt` / clean master if created),
- Duration, resolution, file size, and QA results (ASR similarity scores, `ffprobe` summary, visual check confirmation),
- Any voice anchor saved so we can reuse the exact same narrator for future videos.

Start now with **Phase 0**.
````

---

## 4. Installation Reference (FFmpeg, Qwen3-TTS MLX & faster-whisper)

Use these exact parameterized commands (both humans and Antigravity can run them directly after setting `TOOLS_DIR` and `HF_CACHE_DIR` to the user's chosen paths).

### 4.1 Set Target Directories

```zsh
# Replace these with the paths chosen by the user in Phase 0
export TOOLS_DIR="$HOME/ai-video-tools"
export HF_CACHE_DIR="$TOOLS_DIR/hf-cache"

mkdir -p "$TOOLS_DIR" "$HF_CACHE_DIR"
```

### 4.2 Install FFmpeg (with `libx264`, `aac`, and `libass`)

```zsh
# macOS (Homebrew): use ffmpeg-full so libass (ass/subtitles filter) is included
brew install ffmpeg-full

# Add keg-only ffmpeg-full to PATH for this shell (add to ~/.zshrc to persist)
export PATH="/opt/homebrew/opt/ffmpeg-full/bin:$PATH"

# Verify FFmpeg + required filters/codecs
ffmpeg -version | head -n 3
ffmpeg -hide_banner -filters | grep -E '\bass\b|\bsubtitles\b|\bzoompan\b|\bloudnorm\b'
```

*(If you already have standard `brew install ffmpeg` and don't want `ffmpeg-full`, you can skip burned-in `.ass` subtitles or use Pillow PNG caption overlays. Linux Debian/Ubuntu: `sudo apt update && sudo apt install -y ffmpeg`; Windows: `winget install Gyan.FFmpeg`.)*

### 4.3 Create Isolated Python Virtual Environments

Using two small virtualenvs keeps `mlx-audio` (TTS) and `faster-whisper` (ASR/captions) completely decoupled so package updates never collide:

```zsh
# 1) Qwen3-TTS MLX environment (Python 3.12 recommended)
python3.12 -m venv "$TOOLS_DIR/.venv-tts"
"$TOOLS_DIR/.venv-tts/bin/python" -m pip install --upgrade pip
"$TOOLS_DIR/.venv-tts/bin/python" -m pip install \
  mlx mlx-audio soundfile numpy scipy huggingface-hub transformers

# 2) Offline ASR & word-level caption alignment environment
python3.12 -m venv "$TOOLS_DIR/.venv-asr"
"$TOOLS_DIR/.venv-asr/bin/python" -m pip install --upgrade pip
"$TOOLS_DIR/.venv-asr/bin/python" -m pip install faster-whisper huggingface-hub
```

### 4.4 Download the Local Models (One-Time, ~4.8 GB Total)

```zsh
export HF_HOME="$HF_CACHE_DIR"

# Download Qwen3-TTS 1.7B VoiceDesign (4-bit MLX) — creates custom voices from text descriptions
"$TOOLS_DIR/.venv-tts/bin/python" -c "
from huggingface_hub import snapshot_download
path = snapshot_download('mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit')
print('VoiceDesign ready at:', path)
"

# Download Qwen3-TTS 1.7B Base (4-bit MLX) — clones an anchor clip for consistent multi-scene narration
"$TOOLS_DIR/.venv-tts/bin/python" -c "
from huggingface_hub import snapshot_download
path = snapshot_download('mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit')
print('Base model ready at:', path)
"

# Download faster-distil-whisper-small.en — fast CPU int8 QA & word-level caption timestamps
"$TOOLS_DIR/.venv-asr/bin/python" -c "
from huggingface_hub import snapshot_download
path = snapshot_download('Systran/faster-distil-whisper-small.en')
print('Whisper ASR ready at:', path)
"
```

Once downloaded, all future runs can execute 100% offline by exporting:

```zsh
export HF_HOME="$HF_CACHE_DIR"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
```

---

## 5. Reference Pipeline Scripts (Voice, QA, Captions & FFmpeg Assembly)

Antigravity can adapt these verified snippets inside the user's `PROJECT_DIR`.

### 5.1 Project Plan Schema (`project.json`)

```json
{
  "project_slug": "ocean-bioluminescence-short",
  "aspect_ratio": "9:16",
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "burn_captions": true,
  "export_clean_master": false,
  "music_path": null,
  "pronunciation": {
    "bioluminescent": "bio-loom-in-ess-ent"
  },
  "scenes": [
    {
      "id": "01",
      "image": "images/scene-01.png",
      "image_prompt": "Cinematic vertical photograph of glowing blue bioluminescent waves washing onto a dark volcanic beach at night, long exposure shimmer, natural color grading, no text",
      "text": "Deep below the ocean surface, most living creatures make their own light."
    },
    {
      "id": "02",
      "image": "images/scene-02.png",
      "image_prompt": "Macro underwater nature photograph of a translucent deep-sea jellyfish pulsing with soft cyan bioluminescence in pitch-black water, sharp detail, documentary lighting, no text",
      "text": "A chemical reaction inside their cells turns darkness into a silent language."
    }
  ]
}
```

### 5.2 Create a Reusable Voice Anchor (`design_voice.py` — Run with `.venv-tts`)

Run this once per narrator persona (using `VoiceDesign`), audition `anchor.wav`, and then reuse it for every scene with the `Base` model:

```python
import os
from pathlib import Path

# Enforce the user's chosen cache directory BEFORE importing mlx_audio / huggingface_hub
if "HF_HOME" not in os.environ:
    if "HF_CACHE_DIR" in os.environ:
        os.environ["HF_HOME"] = os.environ["HF_CACHE_DIR"]
    else:
        raise SystemExit("Set HF_HOME or HF_CACHE_DIR to your chosen model cache directory first.")

import mlx.core as mx
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model

VOICE_DIRECTION = (
    "A warm, clear documentary narrator speaking to one curious viewer. "
    "Natural middle register, unhurried conversational pacing, crisp diction, "
    "no theatrical announcer cadence."
)

ANCHOR_TEXT = (
    "Every great story starts with a small detail most people walk right past. "
    "When you slow down and look closely, the ordinary world turns out to be "
    "far stranger and more fascinating than it first appears."
)


def main() -> None:
    out_dir = Path(os.environ.get("ANCHOR_DIR", "./voice-anchor"))
    out_dir.mkdir(parents=True, exist_ok=True)

    model = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit")
    mx.random.seed(2026)

    rows = list(
        model.generate_voice_design(
            text=ANCHOR_TEXT,
            language="English",
            instruct=VOICE_DIRECTION,
            max_tokens=1400,
            verbose=False,
        )
    )
    assert rows, "VoiceDesign returned no audio frames"
    sr = rows[0].sample_rate
    pcm = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in rows])
    assert np.isfinite(pcm).all() and float(np.abs(pcm).max()) > 0.01

    sf.write(out_dir / "anchor.wav", pcm, sr, subtype="PCM_16")
    (out_dir / "anchor.txt").write_text(ANCHOR_TEXT + "\n", encoding="utf-8")
    mx.clear_cache()
    print(f"Saved voice anchor ({pcm.size / sr:.2f}s @ {sr}Hz) -> {out_dir / 'anchor.wav'}")


if __name__ == "__main__":
    main()
```

### 5.3 Synthesize Scene Narration with Quiet-Tail & ASR QA (`generate_voice.py`)

Run with `$TOOLS_DIR/.venv-tts/bin/python`, passing `ASR_PYTHON="$TOOLS_DIR/.venv-asr/bin/python"` so each clip is verified automatically against `faster-whisper`:

```python
import difflib
import fcntl
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

# Enforce the user's chosen cache directory BEFORE importing mlx_audio / huggingface_hub
if "HF_HOME" not in os.environ:
    if "HF_CACHE_DIR" in os.environ:
        os.environ["HF_HOME"] = os.environ["HF_CACHE_DIR"]
    else:
        raise SystemExit("Set HF_HOME or HF_CACHE_DIR to your chosen model cache directory first.")

import mlx.core as mx
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("’", "").replace("'", ""))


def apply_pronunciation(text: str, mapping: dict[str, str]) -> str:
    out = text
    for src, dst in mapping.items():
        if src:
            out = re.sub(rf"\b{re.escape(src)}\b", dst, out)
    return out


def transcribe_clip(asr_python: str, wav_path: Path) -> str:
    code = (
        "import json, os, sys; "
        "from faster_whisper import WhisperModel; "
        "offline = os.environ.get('HF_HUB_OFFLINE') == '1'; "
        "m = WhisperModel('Systran/faster-distil-whisper-small.en', device='cpu', compute_type='int8', cpu_threads=2, local_files_only=offline); "
        "segs, _ = m.transcribe(sys.argv[1], language='en', beam_size=2, condition_on_previous_text=False); "
        "print('__ASR_JSON__' + json.dumps(' '.join(s.text.strip() for s in segs)))"
    )
    out = subprocess.check_output([asr_python, "-c", code, str(wav_path)], text=True)
    for line in reversed(out.splitlines()):
        if line.startswith("__ASR_JSON__"):
            return json.loads(line[len("__ASR_JSON__") :])
    raise RuntimeError(f"ASR subprocess did not emit transcript marker: {out!r}")


def main() -> None:
    project_dir = Path(os.environ.get("PROJECT_DIR", ".")).resolve()
    anchor_dir = Path(os.environ.get("ANCHOR_DIR", project_dir / "voice-anchor")).resolve()
    asr_python = os.environ["ASR_PYTHON"]
    lock_path = Path(os.environ.get("MLX_LOCK_PATH", "/tmp/qwen-tts-mlx.lock"))

    project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    pronunciation = project.get("pronunciation", {})
    voice_dir = project_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)

    # Read as float32 and fold to mono so MLX Metal GPU never receives float64 or stereo
    ref_audio_np, ref_sr = sf.read(anchor_dir / "anchor.wav", dtype="float32")
    assert ref_sr == 24000, f"Expected 24000 Hz anchor WAV, got {ref_sr}"
    if ref_audio_np.ndim > 1:
        ref_audio_np = ref_audio_np.mean(axis=1)
    ref_audio = mx.array(ref_audio_np)
    ref_text = (anchor_dir / "anchor.txt").read_text(encoding="utf-8").strip()

    with lock_path.open("a+") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        model = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit")
        receipts = []

        for idx, scene in enumerate(project["scenes"]):
            sid = scene["id"]
            canonical_text = scene["text"].strip()
            spoken_text = apply_pronunciation(canonical_text, pronunciation)
            out_wav = voice_dir / f"scene-{sid}.wav"
            trial_wav = voice_dir / f"scene-{sid}.trial.wav"

            best_score = None
            best_rec = None

            for attempt in range(3):
                mx.random.seed(1000 + idx * 10 + attempt)
                rows = list(
                    model.generate(
                        text=spoken_text,
                        temperature=0.66,
                        language="English",
                        max_tokens=1600,
                        verbose=False,
                        ref_audio=ref_audio,
                        ref_text=ref_text,
                    )
                )
                if not rows:
                    mx.clear_cache()
                    continue
                pcm = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in rows])
                if not (np.isfinite(pcm).all() and pcm.size > 12000 and float(np.abs(pcm).max()) > 0.01):
                    mx.clear_cache()
                    continue

                sf.write(trial_wav, pcm, 24000, subtype="PCM_16")
                heard = transcribe_clip(asr_python, trial_wav)

                target_w = norm_words(canonical_text)
                heard_w = norm_words(heard)
                sim = difflib.SequenceMatcher(None, target_w, heard_w, autojunk=False).ratio()
                tail_ok = target_w[-2:] == heard_w[-2:] or (target_w[-1:] == heard_w[-1:] and sim > 0.94)

                overall_rms = float(np.sqrt(np.mean(pcm * pcm)))
                end20_rms = float(np.sqrt(np.mean(pcm[-480:] ** 2)))
                edge_active = end20_rms > max(0.008, overall_rms * 0.20)

                score = (not tail_ok, edge_active, -sim)
                rec = {
                    "id": sid,
                    "wav": str(out_wav),
                    "seconds": round(pcm.size / 24000, 3),
                    "similarity": round(sim, 3),
                    "tail_ok": tail_ok,
                    "edge_active": edge_active,
                    "heard": heard,
                }
                if best_score is None or score < best_score:
                    best_score = score
                    trial_wav.replace(out_wav)
                    rec["sha256"] = hashlib.sha256(out_wav.read_bytes()).hexdigest()
                    best_rec = rec

                mx.clear_cache()
                if tail_ok and not edge_active and sim >= 0.88:
                    break

            if trial_wav.exists():
                trial_wav.unlink()
            assert best_rec is not None, f"Scene {sid} failed all 3 TTS synthesis attempts"
            receipts.append(best_rec)
            print(f"Scene {sid}: {best_rec['seconds']}s | sim={best_rec['similarity']} | tail_ok={best_rec['tail_ok']}")

        (voice_dir / "voice-receipt.json").write_text(
            json.dumps(receipts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
```

### 5.4 Word-Level Caption Alignment (`align_captions.py` — Run with `.venv-asr`)

Produces both `captions.srt` and styled `captions.ass` synced to each scene's true audio timeline:

```python
import difflib
import json
import math
import os
import re
from pathlib import Path

# Enforce the user's chosen cache directory BEFORE importing faster_whisper / huggingface_hub
if "HF_HOME" not in os.environ:
    if "HF_CACHE_DIR" in os.environ:
        os.environ["HF_HOME"] = os.environ["HF_CACHE_DIR"]
    else:
        raise SystemExit("Set HF_HOME or HF_CACHE_DIR to your chosen model cache directory first.")

from faster_whisper import WhisperModel

PAUSE_BETWEEN_SCENES = 0.28


def norm_token(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def fmt_srt(sec: float) -> str:
    ms = max(0, round(sec * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def fmt_ass(sec: float) -> str:
    cs = max(0, round(sec * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def main() -> None:
    project_dir = Path(os.environ.get("PROJECT_DIR", ".")).resolve()
    project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    receipts = {r["id"]: r for r in json.loads((project_dir / "voice/voice-receipt.json").read_text(encoding="utf-8"))}

    w, h = int(project.get("width", 1080)), int(project.get("height", 1920))
    fps = int(project.get("fps", 30))
    is_vertical = h > w
    offline = os.environ.get("HF_HUB_OFFLINE") == "1"

    model = WhisperModel(
        "Systran/faster-distil-whisper-small.en",
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
        local_files_only=offline,
    )
    cap_dir = project_dir / "captions"
    cap_dir.mkdir(parents=True, exist_ok=True)

    timeline = []
    cues = []
    total_frames = 0

    for scene in project["scenes"]:
        sid = scene["id"]
        words = scene["text"].strip().split()
        wav_path = project_dir / "voice" / f"scene-{sid}.wav"
        dur = receipts[sid]["seconds"]
        # Quantize every scene duration to whole video frames to prevent cumulative A/V drift
        scene_frames = max(1, math.ceil((dur + PAUSE_BETWEEN_SCENES) * fps))
        scene_dur = round(scene_frames / fps, 6)
        cursor = total_frames / fps

        segs, _ = model.transcribe(
            str(wav_path),
            language="en",
            beam_size=2,
            word_timestamps=True,
            condition_on_previous_text=False,
        )
        obs = [w_obj for seg in segs for w_obj in (seg.words or []) if norm_token(w_obj.word)]
        matcher = difflib.SequenceMatcher(
            None,
            [norm_token(x) for x in words],
            [norm_token(x.word) for x in obs],
            autojunk=False,
        )
        stamps = {
            a + k: (obs[b + k].start, obs[b + k].end)
            for a, b, n in matcher.get_matching_blocks()
            for k in range(n)
        }

        groups = []
        i = 0
        max_chars = 36 if is_vertical else 52
        while i < len(words):
            j = i + 1
            while j < len(words) and len(" ".join(words[i : j + 1])) <= max_chars and (j - i) < 7:
                if re.search(r"[.!?]$", words[j - 1]):
                    break
                j += 1
            groups.append((i, j))
            i = j

        # Compute monotonic start times first, then derive non-overlapping end times
        scene_end = min(scene_dur, dur + 0.12)
        starts = []
        for g_idx, (lo, _hi) in enumerate(groups):
            if stamps:
                nearest = min(stamps, key=lambda k: abs(k - lo))
                t = stamps[lo][0] if lo in stamps else max(0.0, stamps[nearest][0] + (lo - nearest) * 0.24)
            else:
                t = (lo / max(1, len(words))) * dur
            if g_idx == 0:
                t = max(0.0, min(t - 0.04, max(0.0, scene_end - 0.12)))
            else:
                remaining = len(groups) - g_idx
                upper = max(starts[-1] + 0.05, scene_end - remaining * 0.10)
                t = max(starts[-1] + 0.12, min(t, upper))
            starts.append(t)

        for g_idx, (lo, hi) in enumerate(groups):
            start_t = starts[g_idx]
            end_t = starts[g_idx + 1] if g_idx + 1 < len(groups) else scene_end
            if end_t > start_t + 0.02:
                cues.append((cursor + start_t, cursor + end_t, " ".join(words[lo:hi])))

        timeline.append(
            {
                "id": sid,
                "image": scene["image"],
                "wav": f"voice/scene-{sid}.wav",
                "audio_dur": dur,
                "frames": scene_frames,
                "scene_dur": scene_dur,
            }
        )
        total_frames += scene_frames

    (project_dir / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")

    srt_lines = [f"{idx}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{txt}\n" for idx, (a, b, txt) in enumerate(cues, 1)]
    (cap_dir / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    font_size = 64 if is_vertical else 54
    margin_v = 360 if is_vertical else 90
    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Helvetica Neue,{font_size},&H00FFFFFF,&H000000FF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,70,70,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_events = [f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},Default,,0,0,0,,{escape_ass(txt)}" for a, b, txt in cues]
    (cap_dir / "captions.ass").write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")
    print(f"Aligned {len(cues)} caption cues across {total_frames / fps:.2f}s ({total_frames} frames) -> {cap_dir}")


if __name__ == "__main__":
    main()
```

### 5.5 Assemble Polished Video & Run Verification (`assemble_video.py` — Run with `.venv-tts`)

Run with `PROJECT_DIR="$PROJECT_DIR" OUTPUT_DIR="$OUTPUT_DIR" "$TOOLS_DIR/.venv-tts/bin/python" assemble_video.py`. It renders smooth Ken Burns motion per scene, builds a frame-locked loudness-normalized audio track (with optional auto-ducked background music), burns in `.ass` captions, and runs the mandatory `ffprobe` + decode + contact-sheet QA checks:

```python
import json
import math
import os
import shutil
import subprocess
import wave
from pathlib import Path
import numpy as np


def run_ff(*args: str, cwd: Path | None = None) -> None:
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *map(str, args)],
        check=True,
        cwd=str(cwd) if cwd else None,
    )


def build_voice_track(project_dir: Path, timeline: list[dict], fps: int, sr: int = 24000) -> Path:
    chunks = []
    for item in timeline:
        with wave.open(str(project_dir / item["wav"]), "rb") as wf:
            assert wf.getframerate() == sr and wf.getnchannels() == 1 and wf.getsampwidth() == 2
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
        frames = int(item.get("frames", max(1, math.ceil(item["scene_dur"] * fps))))
        target_samples = round(frames * sr / fps)
        if len(x) < target_samples:
            x = np.pad(x, (0, target_samples - len(x)))
        else:
            x = x[:target_samples]
        chunks.append(x)

    full = np.concatenate(chunks)
    out_wav = project_dir / "build" / "narration-full.wav"
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setparams((1, 2, sr, 0, "NONE", "not compressed"))
        wf.writeframes((32767 * np.clip(full, -0.95, 0.95)).astype("<i2").tobytes())
    return out_wav


def main() -> None:
    project_dir = Path(os.environ.get("PROJECT_DIR", ".")).resolve()
    output_dir = Path(os.environ.get("OUTPUT_DIR", project_dir / "output")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    timeline = json.loads((project_dir / "timeline.json").read_text(encoding="utf-8"))
    build_dir = project_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    w, h = int(project.get("width", 1080)), int(project.get("height", 1920))
    fps = int(project.get("fps", 30))
    slug = project.get("project_slug", "ai-video")
    super_w, super_h = round(w * 1.35), round(h * 1.35)

    # 1) Render per-scene video segments with subtle Ken Burns zoompan + clean fades
    seg_files = []
    total_frames = 0
    for idx, item in enumerate(timeline):
        frames = int(item.get("frames", max(1, math.ceil(item["scene_dur"] * fps))))
        seg_dur = frames / fps
        total_frames += frames
        seg_path = build_dir / f"seg-{item['id']}.mp4"
        fades = []
        if idx > 0:
            fades.append("fade=t=in:st=0:d=0.14")
        if idx < len(timeline) - 1:
            fades.append(f"fade=t=out:st={max(0.0, seg_dur - 0.16):.3f}:d=0.16")
        fade = ("," + ",".join(fades)) if fades else ""
        vf = (
            f"scale={super_w}:{super_h}:force_original_aspect_ratio=increase,"
            f"crop={super_w}:{super_h},"
            f"zoompan=z='min(1+on*0.00018,1.045)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s={w}x{h}:fps={fps},setsar=1,format=yuv420p{fade}"
        )
        run_ff(
            "-loop", "1", "-framerate", str(fps), "-i", str(project_dir / item["image"]),
            "-vf", vf, "-frames:v", str(frames), "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_path),
        )
        seg_files.append(f"file '{seg_path.name}'\n")

    concat_txt = build_dir / "segments.txt"
    concat_txt.write_text("".join(seg_files), encoding="utf-8")

    # 2) Build frame-locked narration track + loudness normalization (+ optional ducked music)
    narration_wav = build_voice_track(project_dir, timeline, fps=fps)
    total_dur = total_frames / fps
    mixed_m4a = build_dir / "mix.m4a"
    raw_music = project.get("music_path")
    music_file = None
    if raw_music:
        cand = Path(raw_music)
        cand = cand if cand.is_absolute() else (project_dir / cand)
        if cand.is_file():
            music_file = cand

    if music_file is not None:
        fade_out_st = max(0.0, total_dur - 2.0)
        af = (
            f"[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,"
            f"asplit=2[voice_sc][voice_mix];"
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:d=1.5,afade=t=out:st={fade_out_st:.3f}:d=2.0,volume=0.16[bg];"
            f"[bg][voice_sc]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=300[ducked];"
            f"[voice_mix][ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
        )
        run_ff(
            "-i", str(narration_wav), "-stream_loop", "-1", "-i", str(music_file),
            "-filter_complex", af, "-map", "[aout]",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", str(mixed_m4a),
        )
    else:
        run_ff(
            "-i", str(narration_wav),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", str(mixed_m4a),
        )

    # 3) Mux clean master and/or captioned final MP4 (safe across separate drives)
    clean_mp4 = build_dir / f"{slug}-clean.mp4"
    run_ff(
        "-safe", "0", "-f", "concat", "-i", str(concat_txt), "-i", str(mixed_m4a),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(clean_mp4),
    )

    final_mp4 = output_dir / f"{slug}.mp4"
    if project.get("burn_captions", True):
        ass_path = (project_dir / "captions" / "captions.ass").resolve()
        # Run with cwd=ass_path.parent so "ass=captions.ass" avoids all path-escaping edge cases
        run_ff(
            "-i", str(clean_mp4),
            "-vf", f"ass={ass_path.name}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", str(final_mp4),
            cwd=ass_path.parent,
        )
    else:
        shutil.copy2(clean_mp4, final_mp4)

    if project.get("export_clean_master", False) and clean_mp4.exists():
        shutil.copy2(clean_mp4, output_dir / f"{slug}-clean.mp4")

    srt_src = project_dir / "captions" / "captions.srt"
    if srt_src.exists():
        shutil.copy2(srt_src, output_dir / f"{slug}.srt")

    # 4) Mandatory verification gate: decode check + ffprobe + 3x2 visual contact sheet
    run_ff("-xerror", "-i", str(final_mp4), "-f", "null", "-")
    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,pix_fmt,sample_rate",
            "-of", "json", str(final_mp4),
        ],
        text=True,
    )
    qc_sheet = build_dir / "qc-contact-sheet.png"
    sample_fps = max(0.001, 6.0 / max(1.0, total_dur))
    run_ff(
        "-i", str(final_mp4),
        "-vf", f"fps={sample_fps:.4f},scale=360:-1,tile=3x2",
        "-frames:v", "1", str(qc_sheet),
    )
    print("VERIFIED FINAL MP4:", final_mp4)
    print("VISUAL CONTACT SHEET:", qc_sheet)
    print(probe)


if __name__ == "__main__":
    main()
```

### 5.6 Blurred-Backdrop Filter (When Mixing Square/Landscape Images into `9:16`)

If a user supplies a `1:1` or `16:9` photo that shouldn't be cropped into `9:16`, Antigravity can swap the scene filter to place the full image cleanly over a softly blurred, darkened backdrop:

```text
[0:v]split=2[bg][fg];
[bg]scale=590:1048:force_original_aspect_ratio=increase,crop=590:1048,boxblur=13:2,eq=brightness=-0.22:saturation=0.70,scale=1080:1920[b];
[fg]scale=1020:1020:force_original_aspect_ratio=decrease[f];
[b][f]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[out]
```

---

## 6. Hardware Hygiene & Troubleshooting

- **macOS Metal GPU & Agent Sandboxes:** MLX requires access to the macOS Metal GPU. If Antigravity hits a Metal initialization error inside a sandboxed shell, re-run the MLX command outside the sandbox (or run it directly in Terminal).
- **16 GB Unified Memory Safety:** Never run two MLX narration jobs concurrently. Keep the `fcntl` lock in place, call `mx.clear_cache()` after every scene, and consider running long batches under `/usr/bin/caffeinate -i /usr/bin/nice -n 10`.
- **Avoid Clipped Last Words:** Never trim raw Qwen3-TTS audio blindly. Keep the quiet-tail RMS check + `faster-whisper` ASR retry loop, and pad scene video durations from the actual WAV length.
- **FFmpeg `ass` Filter Missing:** If `ffmpeg -hide_banner -filters | grep -E '\bass\b'` returns nothing (default on newer Homebrew macOS `ffmpeg` builds), install Homebrew's `ffmpeg-full` (`brew install ffmpeg-full`) and prepend `/opt/homebrew/opt/ffmpeg-full/bin` to `PATH`. As a fallback without `libass`, render transparent PNG caption overlays with Pillow (`PIL.ImageDraw`) and composite them with FFmpeg `overlay=enable='between(t,start,end)'`.
- **Non-Apple-Silicon Note:** <a id="non-apple-silicon-note"></a>`mlx-audio` is built specifically for Apple Silicon Macs. On Linux or Windows with an NVIDIA GPU (or CPU), substitute the official PyTorch `qwen-tts` package and the non-MLX Hugging Face checkpoints (`Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` and `Qwen/Qwen3-TTS-12Hz-1.7B-Base`) while keeping the exact same `faster-whisper` caption alignment and FFmpeg assembly steps unchanged.
