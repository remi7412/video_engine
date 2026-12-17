# Video 01 — Visual & Design Specification (`1920×1080 @ 30 FPS`)

## 1. Color Palette & Typography
- **Background:** `#0B0F19` (Deep Slate) with subtle `#161E2E` grid lines.
- **Primary Text:** `#F8FAFC` (Crisp White) | **Secondary:** `#94A3B8` (Muted Slate).
- **Semantic Accents:**
  - `ERROR` / `CRITICAL`: `#EF4444` (Red)
  - `WARN` / `HIGH UNCERTAINTY`: `#F59E0B` (Amber)
  - `INFO` / `PASS`: `#10B981` (Emerald)
  - `AI / Pipeline`: `#38BDF8` (Cyan)
- **Fonts:** `Inter` (Headings/UI, 48–64px) + `JetBrains Mono` (Terminal/Logs, 24–28px for 1080p readability).

## 2. Scene Layouts
- **Scenes 1, 5, 6 (Terminal Focus):** Centered `CodeTerminal` (1560×820px) with macOS-style header, line numbers, and syntax/severity highlighting.
- **Scene 2 (Architecture):** Centered horizontal 5-node SVG pipeline (`Log` → `Parser` → `60s Grouper` → `Analyzer` → `Report`) with animated directional data pulses.
- **Scene 3 (Code Walkthrough):** Left-aligned `CodeTerminal` (1100px) + Right-aligned callout cards (520px) highlighting `LOG_PATTERN` and `_is_continuation_line`.
- **Scene 4 (Grouping Split-Screen):** Left 50% raw log timeline; Right 50% `INC-001` / `INC-002` cards showing service separation.
- **Scene 7 (Summary):** Centered 3-column takeaway card + next-episode preview.

## 3. Captions & Highlighting
- **Placement:** Bottom-third safe zone (`y = 920px–1010px`), semi-transparent `#0B0F19/85` pill backdrop.
- **Highlighting:** Active word or key term (`INC-001`, `HIGH UNCERTAINTY`, `60 seconds`) highlighted in `#38BDF8` or `#F59E0B`.

## 4. Thumbnail Specification (`1280×720`)
- **Background:** `#0B0F19` dark grid.
- **Left:** Highlighted `synthetic_app.log` snippet (`Line 3: pool exhausted` in `#EF4444`).
- **Top/Center:** Bold `"AIOPS INCIDENT AGENT"` (`#F59E0B` + `#FFFFFF`).
- **Right:** Clean Python + terminal icon with `"100% OFFLINE"` emerald badge.
