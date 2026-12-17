# Taskeen AIOps Video 01 — Stage B: Technical Feasibility & Production Plan

**Video:** *I Built an AI Agent That Investigates Server Errors Automatically*  
**Target Duration:** 8–10 minutes (14,400–18,000 frames at 30 FPS)  
**Project Root:** `D:\youtube-shorts-engine`  
**Proposed Prototype:** `D:\youtube-shorts-engine\prototypes\aiops-incident-agent\`  

---

## 1. Executive Feasibility Verdict

**Verdict: CONDITIONAL GO**

Building the Python AI Incident Investigation Agent prototype and producing an 8–10 minute 1920×1080 @ 30 FPS video in the existing Remotion engine is **technically feasible** without modifying the existing Shorts production pipeline. The two conditions are:
1. **AI Provider:** No cloud AI API keys or local Ollama endpoints are currently configured in the environment; the prototype must support a deterministic/offline mode by default with optional `httpx`-based LLM enrichment when a key is provided.
2. **Hardware Pacing:** On an Intel i5-7300U (2 cores / 4 threads), Intel HD 620, and 7.88 GB RAM, rendering an 8–10 minute 1080p Remotion video will be CPU-bound and slow; segment-by-segment rendering or low concurrency (`--concurrency=2`) is required to avoid memory exhaustion.

---

## 2. Existing Engine Architecture Findings

Inspected read-only:
- **`src/Root.tsx`:** Registers `<Composition id="TechShort" ... />` (`1080×1920`, `30 FPS`) with `calculateMetadata` computing `durationInFrames` from `props.scenes` or `props.slides`, plus `<Composition id="InstagramReel" ... />`.
  - **1920×1080 Support:** A separate `<Composition id="AIOpsLongForm" width={1920} height={1080} fps={30} ... />` can be added in `src/Root.tsx` without altering `TechShort` or `InstagramReel`.
- **`src/TechShort.tsx`:** Orchestrates `Audio` (narration + `bgMusicFileName` with `computeEnvelopeVolume` fade-in/out), `OffthreadVideo`, `SceneTimeline`, `CodeTerminal`, `WorkflowCanvas`, `ReelShowcaseSlide`, `CaptionsOverlay`, and `@remotion/sfx` (`whoosh`).
- **`remotion.config.ts`:** Uses `Config.setRspack(true)`, `Config.setVideoImageFormat("jpeg")`, `Config.setOverwriteOutput(true)`, and `Config.setDefaultPremountInSeconds(2)`.
- **`engine/` Python modules:** `narration.py`, `duration.py`, `qc.py`, `media_tools.py`, `storyboard.py`, `templates.py`, `visuals.py` already handle TTS, timing, and QC for Shorts.
- **Long-form constraints:** `OffthreadVideo` and `jpeg` frame encoding are memory-efficient, but 14,400–18,000 frames at 1920×1080 on 7.88 GB RAM requires bounded concurrency and avoiding heavy simultaneous WebGL/3D scenes.

---

## 3. Recommended Incident-Agent Architecture

**Recommended Approach:** **Deterministic Python Log Analysis + Optional Cloud LLM (`httpx`)**

1. **Log Ingestion & Parsing (Deterministic):** Read local synthetic log files using Python stdlib (`re`, `json`, `pathlib`, `datetime`). Extract timestamps, severity levels (`INFO`, `WARN`, `ERROR`, `CRITICAL`), service names, and messages.
2. **Incident Grouping (Deterministic):** Group related `ERROR`/`CRITICAL` events within a configurable time window (e.g., 60s) into an `Incident` object (Pydantic model).
3. **Evidence Extraction (Deterministic):** Attach exact log line numbers, timestamps, and surrounding context (`INFO`/`WARN` lines) to every incident.
4. **Optional LLM Explanation (`httpx`):** If an API key (`GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`) is present, send *only* the sanitized incident summary + evidence lines to the LLM to generate likely root causes and human-verification steps. If no key is set, use a deterministic rule-based explainer.
5. **Structured Report & Safety:** Output `incident_report.json` and `incident_report.md` clearly separating **Observed Facts** from **Inferred Causes**, explicitly stating uncertainty, and **never** executing shell commands, restarting services, or applying remediation.

---

## 4. AI Provider Comparison

| Provider | HTTP Endpoint | Auth Header / Param | Direct `httpx` Practical? | Notes |
|---|---|---|---|---|
| **Google Gemini** | `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` | `x-goog-api-key: $GEMINI_API_KEY` (or `?key=`) | Yes | Simple JSON `contents[].parts[].text`; free tier available with rate limits. |
| **OpenAI** | `POST https://api.openai.com/v1/responses` (or `/v1/chat/completions`) | `Authorization: Bearer $OPENAI_API_KEY` | Yes | Responses API is standard for new projects; pay-as-you-go. |
| **Anthropic** | `POST https://api.anthropic.com/v1/messages` | `x-api-key: $ANTHROPIC_API_KEY` + `anthropic-version: 2026-10-21` | Yes | Clean JSON `messages[]`; pay-as-you-go. |

*No API keys are assumed or currently set; `httpx` handles all three without heavy vendor SDKs.*

---

## 5. Python Dependency Compatibility Table (Python 3.15.2 on Windows)

| Dependency | Installed? | Native Compilation? | Python 3.15.2 Status |
|---|---|---|---|
| `httpx` (`0.28.1`) | Yes | No (pure Python) | **PASS** |
| `pydantic` (`2.14.3`) | Yes | `pydantic_core 2.50.4` wheel installed | **PASS** |
| `python-dotenv` (`1.2.4`) | Yes | No (pure Python) | **PASS** |
| `PyYAML` (`6.0.4`) | Yes | Optional Cython; wheel installed | **PASS** |
| `re`, `json`, `pathlib`, `dataclasses` | Stdlib | No | **PASS** |
| Existing TTS / `edge-tts` / `kokoro` | Project `engine/` | Varies | **WARNING** — reuse existing `engine/narration.py` rather than adding new native TTS wheels. |

---

## 6. Hardware & Rendering Risk Assessment

- **CPU / RAM:** Intel i5-7300U (2C/4T) + 7.88 GB RAM.
- **Risks:**
  1. Full 10-minute render (18,000 frames) in one pass may hit memory pressure or take 30–60+ minutes.
  2. **Mitigation:** Render with `--concurrency=2` (or render per-chapter segments and concatenate with FFmpeg `concat` demuxer). Keep visuals crisp 2D React/CSS (`CodeTerminal`, `WorkflowCanvas`, clean SVG diagrams) rather than heavy animations.

---

## 7. Security & Demonstration-Integrity Plan

- Use **clearly labelled synthetic sample logs** (`prototypes/aiops-incident-agent/samples/synthetic_app.log`).
- Include at least one normal event (`INFO`), one clear incident (`ERROR` cascade: DB connection pool exhausted), and one **ambiguous/uncertain** event (`WARN` latency spike with no clear root cause).
- Trace every AI conclusion to exact log line numbers.
- Separate **Observed Facts** from **Inferred Causes** in both terminal output and report.
- Never include real IPs, credentials, API keys, or production telemetry.

---

## 8. Recommended Prototype Scope

Directory: `D:\youtube-shorts-engine\prototypes\aiops-incident-agent\`
- `agent.py` — CLI entry point (parse $\rightarrow$ group $\rightarrow$ optional LLM $\rightarrow$ report).
- `models.py` — Pydantic schemas (`LogEntry`, `Incident`, `InvestigationReport`).
- `llm_client.py` — Lightweight `httpx` adapter (Gemini/OpenAI/Anthropic + offline deterministic fallback).
- `samples/synthetic_app.log` — Synthetic log with normal, incident, and ambiguous events.
- `README.md` — Usage instructions.

---

## 9. Blockers & Decisions Requiring Approval

1. **AI Provider Choice:** Confirm whether to run the demo in offline/deterministic mode or configure a specific API key (`GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) in `.env` before recording.
2. **Prototype Creation:** Approve creating `D:\youtube-shorts-engine\prototypes\aiops-incident-agent\`.
3. **Remotion Composition:** Approve adding a separate `1920×1080` long-form composition in `src/Root.tsx` (without touching `TechShort`).

---

## 10. Final Recommendation

**CONDITIONAL GO** — Proceed to prototype build and script/storyboard creation once you approve the three decisions above.

---

# Proposed 8–10 Minute Production Plan (Video 01)

- **Working Title:** *I Built an AI Agent That Investigates Server Errors Automatically*
- **Alternative Titles:**
  1. *Build Your First AIOps Incident Agent in 15 Minutes (Python + Local Logs)*
  2. *Stop Grepping Logs at 2 AM: Build a Python AI Incident Investigator*
- **Opening Hook (0:00–0:15):** "Every time a server crashes at 2 AM, you're manually grepping through thousands of log lines. In the next 9 minutes, I'll show you how I built a Python AI agent that reads the logs, groups the errors, and hands you a root-cause report—without touching your production servers."
- **Video Structure (Estimated Timestamps):**
  - `0:00–0:30` — Hook & Problem (alert fatigue, manual log triage).
  - `0:30–1:45` — Architecture Overview (Deterministic Python + Optional LLM + Safety boundaries).
  - `1:45–3:30` — Step 1: Log Parsing & Incident Grouping in Python (`models.py`, regex/JSON parsing).
  - `3:30–5:15` — Step 2: Evidence Extraction & Ambiguity Handling (normal vs. incident vs. uncertain case).
  - `5:15–7:00` — Step 3: Optional LLM Integration via `httpx` (Observed Facts vs. Inferred Causes).
  - `7:00–8:30` — Live Terminal Demo (running `agent.py` on `synthetic_app.log` and inspecting `incident_report.md`).
  - `8:30–9:15` — Limitations, Safety Rules & Next Episode Tease.
- **Live Demonstration Sequence:**
  1. Show `synthetic_app.log` (highlighting `INFO`, `ERROR` cascade, and ambiguous `WARN`).
  2. Run `python agent.py samples/synthetic_app.log`.
  3. Show structured terminal output + generated `incident_report.md`.
- **Architecture Diagrams & Scene Concepts:**
  - Clean 1920×1080 dark-mode layout: left-side `CodeTerminal` / log viewer, right-side animated SVG pipeline (`Log File` $\rightarrow$ `Parser` $\rightarrow$ `Incident Grouper` $\rightarrow$ `Optional LLM` $\rightarrow$ `Report`).
- **Narration & Caption Approach:**
  - Reuse `engine/narration.py` for voiceover + word-level timestamps; clean bottom-third subtitles (1920×1080 safe zone).
- **Music & Sound-Design Approach:**
  - Subtle lo-fi/tech background track at low volume (`0.06–0.08`) with fade-in/out; soft UI whoosh/click SFX on scene transitions.
- **Thumbnail Concept:**
  - Dark grid background, highlighted `ERROR` log snippet on left, `"AIOPS AGENT"` in bold orange/white, clean Python + AI node icon, creator/avatar on right.
- **Technical QC Checklist:**
  - [ ] 1920×1080 @ 30 FPS verified.
  - [ ] No real secrets, IPs, or production logs shown.
  - [ ] Every AI claim traced to synthetic log line numbers.
  - [ ] Audio levels normalized, no clipping, captions synced.
  - [ ] Existing `TechShort` / `InstagramReel` compositions untouched.
