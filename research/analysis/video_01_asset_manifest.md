# Video 01 — Asset Manifest

| Asset | Status | Format | Proposed Path | Notes |
|---|---|---|---|---|
| `synthetic_app.log` | **Exists** | `.log` | `prototypes/aiops-incident-agent/samples/synthetic_app.log` | Verified in Stage C.2 |
| `incident_report.md` / `.json` | **Exists** | `.md` / `.json` | `prototypes/aiops-incident-agent/out/` | Verified in Stage C.2 |
| `bg_music.mp3` | **Exists** | `.mp3` | `public/bg_music.mp3` | Referenced in `src/Root.tsx` |
| Narration audio (`video_01.mp3`) | **Needs Creation** | `.mp3` | `public/video_01_narration.mp3` | Generate via `engine/narration.py` (Stage F) |
| Word timestamps (`video_01_words.json`) | **Needs Creation** | `.json` | `jobs/video_01/words.json` | Aligned to narration audio |
| 2D SVG Architecture Diagram | **Needs Creation** | `.tsx` / `.svg` | `src/components/AIOpsPipeline.tsx` | New component for `1920×1080` |
| `AIOpsLongForm` Composition | **Needs Creation** | `.tsx` | `src/Root.tsx` | Separate from `TechShort` |
| Thumbnail (`video_01_thumb.png`) | **Needs Creation** | `.png` | `out/video_01_thumb.png` | `1280×720` |
