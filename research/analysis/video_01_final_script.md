# Video 01 — Final Script & Scene Timeline

**Title:** I Built an AI Agent That Investigates Server Errors Automatically  
**Target Duration:** ~8:30–9:00 (`15,300–16,200` frames @ 30 FPS)  
**Target Pacing:** ~150–160 WPM (with pauses for terminal output)

---

## Scene 1: Hook & Real Output Preview (`0:00 – 0:30`)
- **Visual:** Dark-mode `CodeTerminal` scrolling `synthetic_app.log`, then snapping to `incident_report.md` highlighting `INC-001` and `Line 3, 4`.
- **On-Screen Text:** `2:00 AM Outage` → `Automated Triage`
- **Transition / SFX:** Quick 10-frame glitch-in + soft terminal click.

> **Narration:**  
> When an application starts throwing errors in the middle of the night, someone usually has to open a terminal, search through log files, and piece together what happened. That process can be repetitive, especially when several related events appear across the same log file.  
> [PAUSE 1.0s]  
> What if a lightweight script could automate that first investigation pass—reading a local log file, grouping related events, preserving exact line references, and producing a structured incident report?  
> That is what we are building today. It runs completely offline on local files, never touches production servers, and makes zero external API calls.

---

## Scene 2: Safety Boundaries & Architecture (`0:30 – 1:40`)
- **Visual:** Animated 2D SVG pipeline: `Synthetic Log` → `Parser` → `60s Grouper` → `Rule Analyzer` → `JSON & Markdown Report`. Red "READ-ONLY" shield icon.
- **On-Screen Text:** `Offline Deterministic` | `Read-Only` | `Zero Auto-Remediation`
- **Transition / SFX:** `@remotion/sfx` whoosh on diagram reveal.

> **Narration:**  
> Before we look at a single line of code, let's be completely honest about what this system is—and what it is not.  
> This prototype runs in offline deterministic mode. It does not call a large language model, it does not guess fixes, and it never executes shell commands, restarts services, or modifies your infrastructure.  
> [PAUSE 0.8s]  
> Too many "AI Ops" demos jump straight to piping raw production logs into a black-box model and hoping for magic. Instead, we build a deterministic foundation first.  
> Our pipeline has four clean stages: first, parse raw text lines into typed Pydantic `LogEntry` objects defined in `models.py`; second, sort and group related errors using strict, transparent rules; third, classify likely causes into `Incident` records while explicitly stating uncertainty; and fourth, render both JSON and Markdown `InvestigationReport` outputs that always require human verification.  
> Every `EvidenceRef` inside an incident carries the exact `line_number`, normalized UTC timestamp, `raw_timestamp`, `severity`, `service`, and `repeat_count`, so an engineer can jump straight to the source without trusting a summary blindly.  
> Optional LLM enrichment can sit on top of this pipeline later—but the foundation has to be predictable and auditable on its own.

---

## Scene 3: Log Parsing, Timezones & Stack Traces (`1:40 – 3:45`)
- **Visual:** `CodeTerminal` showing `agent.py` (`LOG_PATTERN`, UTC normalization, `_is_continuation_line`, `models.py`).
- **On-Screen Text:** `ISO-8601 + Offsets` | `UTC Normalization` | `Multiline Stack Traces`
- **Transition / SFX:** 12-frame slide transition.

> **Narration:**  
> Let's look at how raw log lines become structured events in `agent.py`.  
> Real application logs are messy. Timestamps arrive with a trailing `Z` for UTC, with explicit offsets like `+03:00` or `-05:00`, with fractional seconds, or sometimes with no timezone offset at all.  
> Our regular expression `LOG_PATTERN` captures the timestamp, severity level, bracketed service name, and message.  
> [PAUSE 0.8s]  
> Every timezone-aware timestamp is normalized to UTC using `astimezone(timezone.utc)` while still preserving the original `raw_timestamp` string for evidence.  
> And what if a timestamp has no timezone? If you try to subtract a naive datetime from a timezone-aware datetime in Python, it raises a `TypeError` and crashes. So when `tzinfo` is `None`, we safely attach `timezone.utc` and set `timestamp_assumed_utc = True` so that assumption is never hidden.  
> [PAUSE 0.8s]  
> We also recognize `INFO`, `WARN`, `ERROR`, `CRITICAL`, `FATAL`, and `ALERT` severities—normalizing `WARNING` to `WARN`.  
> Next, think about multiline stack traces. If an `ERROR` line is followed by an indented Python traceback or a `Caused by:` block, `_is_continuation_line` attaches those lines directly to the originating `LogEntry.continuation_lines` list instead of throwing them away.  
> Any line that truly fails to match—like a corrupted header or an invalid date—is counted in `malformed_lines` so nothing is silently discarded.

---

## Scene 4: Incident Grouping & The 60-Second Limitation (`3:45 – 5:35`)
- **Visual:** Split-screen: left shows out-of-order timestamps & two unrelated services (`auth-service`, `billing-worker`); right shows `INC-001` vs `INC-002` cards.
- **On-Screen Text:** `Chronological Sort` | `Same-Service 60s Window` | `Explicit trace_id Only`
- **Transition / SFX:** Soft click on each card highlight.

> **Narration:**  
> Once logs are parsed, we move to incident grouping—and this is where naive scripts usually lie to you.  
> First, `investigate_entries` sorts all parsed events chronologically by timestamp, using the original `line_number` as a tie-breaker. That means even if logs arrive out of order, the timeline stays accurate while every evidence reference still points to its exact line in the source file.  
> Second, we do not merge unrelated services just because two errors happened within sixty seconds of each other.  
> [PAUSE 0.8s]  
> Events only group together if they belong to the same service within our configurable sixty-second gap, or if they share an explicit correlation ID—such as `trace_id`, `req_id`, or `correlation_id`—extracted from the message.  
> Duplicate messages within a group are also preserved, with their `repeat_count` recorded in `observed_facts` rather than silently deduplicated away.  
> What about `WARN` events? If a warning happens in the same service inside an active error window, it stays contextualized; if a `WARN` appears in isolation, we don't ignore it or overclaim—we surface it as an `ambiguous_anomaly` with high uncertainty.  
> We also rank severities (`ALERT` above `FATAL`, `CRITICAL`, and `ERROR`) so the incident headline reflects the highest observed severity.  
> Now, here is an important limitation: if a single incident has a gap longer than sixty seconds between two consecutive errors, our deterministic grouper will split it into two separate incidents. That is a deliberate trade-off. We would rather split an incident than invent a fake distributed cascade without evidence.  
> In `incident_report.json`, every field—from `malformed_lines` and `normal_event_count` to `human_verification_steps`—is serialized cleanly so downstream dashboards or CI checks can consume it without scraping prose.

---

## Scene 5: Live Terminal Demonstration (`5:35 – 7:20`)
- **Visual:** Full-screen `CodeTerminal` running `agent.py` on `samples/synthetic_app.log`, then displaying the generated `incident_report.md`.
- **Terminal Action:**
  `python prototypes/aiops-incident-agent/agent.py prototypes/aiops-incident-agent/samples/synthetic_app.log --out-dir prototypes/aiops-incident-agent/out`
- **On-Screen Text:** `INC-001: order-service` | `INC-002: api-gateway` | `INC-003: HIGH UNCERTAINTY`
- **Transition / SFX:** Terminal keystroke SFX + subtle whoosh.

> **Narration:**  
> Let's run the agent live on our synthetic application log, `synthetic_app.log`.  
> [PAUSE 1.5s — show command output]  
> Look at the header summary: eight total lines, seven parsed, one malformed line caught safely, and three normal `INFO` events.  
> From the remaining events, the agent produces three distinct records. Both reports are generated from the same `InvestigationReport` data model. One is structured JSON for downstream tools, and the other is readable Markdown for engineers.  
> `INC-001` groups lines three and four in `order-service`: a database connection pool exhaustion followed by a query timeout. Notice how **Observed Facts** cites the exact lines, while **Likely Causes** is explicitly labeled *Inferred* with *Moderate Uncertainty*, recommending that an engineer check active DB connections and slow-query logs.  
> `INC-002` is line five in `api-gateway`—an upstream 503 error. Even though it happened four seconds after `order-service`, there is no `trace_id` linking them in this log, so the agent keeps `INC-002` separate instead of guessing.  
> And `INC-003` is line six in `billing-worker`: an isolated `WARN` latency spike. Because there is no explicit error or stack trace, the agent flags it as `ambiguous_anomaly` with **High Uncertainty** and lists human verification steps.  
> Finally, notice how `_escape_md_inline` wraps every log message in dynamic backtick fences so literal backticks inside a log line never break the Markdown report.

---

## Scene 6: Verification Through Code & Regression Tests (`7:20 – 8:20`)
- **Visual:** `CodeTerminal` running `python -m unittest discover -s prototypes/aiops-incident-agent/tests -v` showing `Ran 17 tests — OK`.
- **On-Screen Text:** `17 Automated Tests` | `Edge Cases Verified`
- **Transition / SFX:** Soft chime on `OK`.

> **Narration:**  
> A clean demo on one sample file isn't enough. Features like mixed timezone offsets (`+03:00` and `-05:00`), naive-versus-aware timestamps, `FATAL` and `ALERT` severities, multiline stack traces, duplicate message counting, and Markdown backtick escaping are all verified through our seventeen-test regression suite in `test_agent.py`.  
> [PAUSE 1.2s — show unittest output]  
> We test normal `INFO`-only logs to confirm zero false-positive incidents, out-of-order timestamps to confirm chronological sorting preserves original line numbers, and incidents spanning more than sixty seconds to confirm they split cleanly rather than silently merging.  
> Seventeen automated tests, zero external APIs, and dedicated regression coverage for the edge cases we discovered during our independent audit.

---

## Scene 7: Honest Limits & What's Next (`8:20 – 9:00`)
- **Visual:** Clean summary card: `Observed Facts ≠ Inferred Causes` + `Next: Optional LLM Enrichment`.
- **On-Screen Text:** `Keyword Rules ≠ LLM Reasoning` | `Human-in-the-Loop`
- **Transition / SFX:** Fade-out music swell, 2s fade to black.

> **Narration:**  
> To wrap up: keyword-based deterministic rules are not LLM reasoning. Our `_classify_cause` helper matches known patterns like `"connection pool"` or `"out of memory"`, which means it won't magically diagnose novel bugs, and it will never replace an engineer's judgment.  
> What this prototype *does* give you is a fast, auditable first pass that separates observed facts from guesses, preserves uncertainty, and points you straight to the right log lines.  
> In the next video, we'll layer an optional `httpx` LLM client on top of this exact pipeline—without losing any of these safety guardrails.  
> Thanks for watching, and I'll see you in the next one.
