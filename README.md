# YouTube Shorts Engine (Taskeen AIOps / Owufy Systems)

An automated, mixed-media video production engine for **YouTube Shorts**, **Instagram Reels**, and **long-form technical videos**. It combines a **Python production pipeline** (`build_short.py`, `production_manager.py`, `engine/`) with **Remotion (React + TypeScript)** compositions (`src/`) and **Creator Motion 70** overlays (`tools/creator_motion_70/`).

---

## What's Inside

### 1. Python Production Engine (`build_short.py`, `production_manager.py`, `engine/`)
- **`build_short.py`**: Main single-video and batch renderer. Handles script ingestion, TTS narration (`edge-tts`), caption timing, duration calculation, storyboard state/preview generation, Remotion rendering, and job metadata.
- **`production_manager.py`**: Production operations CLI for backlog management, weekly planning, asset validation, resumable batch rendering, QC verification, manual approval, YouTube Studio packaging, and weekly reporting.
- **`engine/`**: Modular pipeline components:
  - `planner.py` & `backlog.py` — Content backlog and weekly production planning
  - `narration.py` & `duration.py` — Edge-TTS voice generation and frame-accurate timing
  - `visuals.py` & `templates.py` — Scene layout and visual template mapping
  - `storyboard.py`, `storyboard_preview.py`, `storyboard_server.py` — Interactive storyboard state, frame preview caching, and local preview server
  - `qc.py`, `approval.py`, `reporting.py` — Quality control checks, approve/reject/revision workflows, publishing packaging, and reporting
  - `media_tools.py` & `schema.py` — Media utilities and script schema validation

### 2. Remotion Video Compositions (`src/`)
- **`TechShort.tsx`**: Vertical (9:16) technical Shorts/Reels with hook titles, code snippets, badges, word-level captions, and background music.
- **`InstagramReel.tsx`** (`src/components/`): Vertical Instagram Reel composition.
- **`AIOpsPromoReel.tsx`**: Promotional reel composition.
- **`AIOpsLongForm.tsx`**: Long-form technical video composition.

### 3. Motion Graphics & Sound (`tools/creator_motion_70/`)
- **Creator Motion 70**: Deterministic 30fps motion-graphics & audio-reactive Sound Motion overlays across 8 visual themes (Minimal Apple, Warm Editorial, Luxury Noir, Mint UGC, Finance Pro, Sunset Pop, Lavender Soft, Neon Cyber) for 9:16 Reels/Shorts (`1080x1920`).

### 4. Scripts, Jobs & Publishing
- **`scripts/`**: JSON video scripts (e.g., `01_llm_fallback.json`, `w1_d01_yt_automation_intro.json`, `reel_3_ai_tools.json`).
- **`jobs/`**: Per-job build artifacts, metadata, and storyboard previews.
- **`out/`**: Rendered video outputs.
- **`publishing/ready/`**: Approved, packaged videos ready for upload.
- **`tests/`**: Automated test suite.

### 5. Agent Skills (`.agents/skills/`)
- Includes **56 installed agent skills** (such as `remotion-video-creation`, `creator_motion_70`, `tdd-workflow`, `verification-loop`, `browser-qa`, `code-tour`, and more) for AI-assisted video production, testing, and code quality.

---

## What You Can Build & Make With It

- **Automated YouTube Shorts & Instagram Reels**: Turn JSON scripts into 9:16 vertical tech tutorials, AI/DevOps tips, code walkthroughs, and tool showcases with synchronized voiceover, word-by-word captions, and background music.
- **Batch Video Pipelines**: Plan a week's worth of content in a backlog, batch-render multiple scripts, run automated QC, review storyboards in a local preview server, and package approved videos for YouTube Studio.
- **Long-Form & Promo Videos**: Render horizontal or promotional technical videos using `AIOpsLongForm` and `AIOpsPromoReel`.
- **Custom Motion-Graphic Overlays**: Add 30fps GSAP/Playwright-rendered cards, Bento stats, terminal snippets, kinetic text, and audio-reactive waveforms.

---

## Quick Start

### Prerequisites
- **Node.js** (`^20.19.0 || ^22.13.0 || >=24`)
- **Python 3** (with `.venv` recommended)
- **FFmpeg** (required by Remotion / media tools)

### 1. Install Dependencies
```bash
npm install
pip install -r requirements.txt
```

### 2. Preview in Remotion Studio
```bash
npm run dev
```

### 3. Build a Short from a Script
```bash
python build_short.py --script scripts/01_llm_fallback.json
```

### 4. Manage Production & Batch Runs
```bash
python production_manager.py --help
```

### 5. Lint & Typecheck
```bash
npm run lint
```
