# Taskeen AIOps Video 01 — Stage D: Demonstration Design & Production Plan

**Working Title:** *I Built an AI Agent That Investigates Server Errors Automatically*  
**Alternative Titles:**
1. *Build Your First AIOps Incident Investigator in Python (Deterministic + Safe)*
2. *Stop Grepping Logs at 2 AM: Build a Python Incident Triage Agent*

**Target Duration:** 8–10 minutes (`09:00` target; `16,200` frames at `1920×1080`, `30 FPS`)  
**Prototype:** `D:\youtube-shorts-engine\prototypes\aiops-incident-agent\`  
**Feasibility Reference:** `D:\youtube-shorts-engine\research\analysis\video_01_stage_b_feasibility.md`

---

## 1. Accuracy & Honesty Guardrails (Mandatory)
- **Deterministic vs. LLM:** The prototype runs in `offline_deterministic` mode using regex/keyword rules and Pydantic schemas. The narration will explicitly state that **keyword-based deterministic analysis is not equivalent to LLM reasoning**, and that optional LLM enrichment is an architectural extension—not active in this offline demo.
- **Observed Facts vs. Inferred Causes:** Every incident separates **Observed Facts** (exact line numbers, timestamps, counts) from **Likely Causes (Inferred)** and **Uncertainty**.
- **60-Second Grouping Limitation:** The demo explicitly explains that events are grouped by same-service + `<= 60s` gap (or explicit `trace_id`/`req_id`/`correlation_id`), meaning gaps `> 60s` split into separate incidents and unrelated services without a correlation ID are **not** merged into a fake "cascade."
- **No Auto-Remediation:** The agent is strictly read-only; it never executes shell commands, restarts services, or promises automatic root-cause identification.

---

## 2. Reproducible Terminal Demonstration

### Exact Commands
1. **Inspect synthetic log:**
   ```powershell
   Get-Content D:\youtube-shorts-engine\prototypes\aiops-incident-agent\samples\synthetic_app.log
   ```
2. **Run incident investigation:**
   ```powershell
   python D:\youtube-shorts-engine\prototypes\aiops-incident-agent\agent.py D:\youtube-shorts-engine\prototypes\aiops-incident-agent\samples\synthetic_app.log --out-dir D:\youtube-shorts-engine\prototypes\aiops-incident-agent\out
   ```
3. **Run automated test suite:**
   ```powershell
   python -m unittest discover -s D:\youtube-shorts-engine\prototypes\aiops-incident-agent\tests -v
   ```

### Verified Expected Output (Excerpt from Stage C.2 Run)
- **Lines:** `8 total | 7 parsed | 1 malformed | 3 normal (INFO)`
- **`INC-001` (`order-service`, `ERROR`):** Lines `3, 4` — Database connection pool exhausted + query timeout (`MODERATE UNCERTAINTY`).
- **`INC-002` (`api-gateway`, `CRITICAL`):** Line `5` — Upstream `order-service` returned `503` (kept separate from `INC-001` because no `trace_id` is present).
- **`INC-003` (`billing-worker`, `WARN`):** Line `6` — Elevated response latency (`HIGH UNCERTAINTY` — ambiguous anomaly).
- **Tests:** `Ran 17 tests in 0.073s — OK`.

---

## 3. Narrative & Scene-by-Scene Storyboard (9:00 Target)

| Time | Scene | Visual Description (1920×1080) | Narration & Key Point |
|---|---|---|---|
| `0:00–0:25` | **1. Hook** | Dark-mode terminal scrolling synthetic `ERROR`/`CRITICAL` logs; red highlight on `503` & `pool exhausted`. | "Every time a server crashes at 2 AM, you're manually grepping logs. In 9 minutes, I'll show you a Python incident investigator that groups errors, cites exact lines, and never touches production." |
| `0:25–1:30` | **2. Architecture** | Animated 2D SVG pipeline: `Synthetic Log` $\rightarrow$ `Parser` $\rightarrow$ `Grouper (60s)` $\rightarrow$ `Rule Analyzer` $\rightarrow$ `JSON/MD Report`. | Explain why deterministic parsing + strict read-only safety comes *before* any LLM. |
| `1:30–3:15` | **3. Log Parsing & Timezones** | `CodeTerminal` showing `agent.py` (`LOG_PATTERN`, UTC normalization, multiline stack-trace attachment). | Show how `Z`, `+03:00`, `-05:00`, `FATAL`/`ALERT`, and malformed lines are handled safely. |
| `3:15–5:00` | **4. Incident Grouping** | Split-screen: left shows out-of-order/same-service logs; right shows `INC-001` vs `INC-002` separation. | Explain chronological sorting, same-service 60s window, `trace_id` correlation, and the 60s gap limitation. |
| `5:00–6:45` | **5. Live Terminal Demo** | Full-screen `CodeTerminal` running `agent.py` on `synthetic_app.log` and opening `incident_report.md`. | Walk through `INC-001` (clear), `INC-002` (separate service), `INC-003` (`HIGH UNCERTAINTY`), and `1 malformed`. |
| `6:45–8:00` | **6. Verification & Tests** | Terminal running `unittest` (`17 tests — OK`) + badge overlay for edge cases. | Show why 17 regression tests matter more than a lucky demo. |
| `8:00–9:00` | **7. Limits & Next Step** | Clean summary card: `Observed Facts` $\neq$ `Inferred Causes`; tease optional `httpx` LLM episode. | Honest recap of keyword-rule limits and human-in-the-loop verification. |

---

## 4. Narration, Captions, Music & SFX
- **Narration:** Clear, moderate educational pacing (~175–185 WPM, aligned with Stage 1B findings for English technical tutorials) via `engine/narration.py` with word-level timestamps.
- **Captions:** Bottom-third high-contrast subtitles inside 1920×1080 safe margins; key technical terms (`ERROR`, `INC-001`, `HIGH UNCERTAINTY`) highlighted.
- **Transitions & SFX:** Clean 10–15 frame slide/fade transitions; subtle `@remotion/sfx` whoosh on scene changes and soft terminal click on command execution.
- **Music:** Low-volume (`0.06–0.08`) lo-fi/tech background bed with 1.5s fade-in and 2s fade-out.

---

## 5. Thumbnail Concept
- **Layout:** Dark grid background (`#0B0F19`); left side shows highlighted `ERROR` log lines (`Line 3: pool exhausted`); center/top bold orange & white text `"AIOPS INCIDENT AGENT"`; right side shows clean Python + terminal icon and `"100% OFFLINE"` badge.

---

## 6. Asset Requirements & Technical QC Checklist
- **Assets Needed:** Narration `.mp3` + word timestamps, `bg_music.mp3`, `synthetic_app.log` & `incident_report.md` snippets, 2D SVG architecture diagram.
- **QC Checklist:**
  - [ ] `1920×1080 @ 30 FPS` composition verified (separate from `TechShort`).
  - [ ] Render concurrency bounded (`--concurrency=2`) for 7.88 GB RAM.
  - [ ] All CLI outputs match actual Stage C.2 runs (no fabricated telemetry).
  - [ ] Prototype `agent.py` / `models.py` logic unmodified.
  - [ ] Audio normalized, no clipping, captions synced.
