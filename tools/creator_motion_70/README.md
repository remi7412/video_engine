# Creator Motion 70 — Self-Contained Portable Skill

77 deterministic 30fps motion-graphics & audio-reactive Sound Motion overlays across **11 categories** and **8 visual themes** for 9:16 Reels / Shorts (`1080x1920`).

Everything needed is bundled inside this folder:
- `assets/fonts/` — 13 local `.ttf` fonts (Poppins, Anton, Archivo Black, Kalam, Outfit, Montserrat, Rubik, RozhaOne)
- `assets/sfx/` — 66 curated Mixkit `.wav` SFX + `catalog.json`
- `assets/bgm/` — 2 loopable BGM `.wav` tracks (`clean_ugc_uplift_110bpm.wav`, `dark_tech_pulse_120bpm.wav`)
- `assets/vendor/` — Offline `gsap.min.js` + `sh.rnnn` (RNNoise voice denoise model)
- `assets/catalog/` — Visual catalog pages (`catalog_page_1.png`–`catalog_page_6.png`)

---

## Setup on a New Laptop (One-Time)

1. **Copy this folder (`creator_motion_70`)** into either:
   - Project workspace: `<YourProject>/.agents/skills/creator_motion_70/`
   - Or globally for all projects: `~/.gemini/config/skills/creator_motion_70/` (on Windows: `C:\Users\<Name>\.gemini\config\skills\creator_motion_70\`)
2. **Install Python dependencies (Python 3.10+):**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```
3. **Install FFmpeg & FFprobe** and make sure `ffmpeg` and `ffprobe` are available on system `PATH`.

---

## Quick Test Commands

```bash
# List all 77 designs and 8 themes
python scripts/render_motion.py list

# List all 66 SFX and BGM tracks
python scripts/render_motion.py sfx-list

# Preview beats on a video frame before full render
python scripts/render_motion.py preview examples/demo_beats.json --video input_9x16.mp4 --out-dir previews

# Full render + Sound Motion + auto-ducked BGM + voice polish
python scripts/render_motion.py build input_9x16.mp4 examples/demo_beats.json output_reel.mp4 --with-sfx --bgm clean_ugc_uplift_110bpm.wav --exit-sfx swish_fast.wav
```
