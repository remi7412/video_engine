from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from models import EvidenceRef, Incident, InvestigationReport, LogEntry

LOG_PATTERN = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)\s+"
    r"(?P<level>INFO|WARN|WARNING|ERROR|CRITICAL|FATAL|ALERT)\s+"
    r"\[(?P<service>[^\]]+)\]\s+"
    r"(?P<msg>.+)$"
)

CORR_PATTERN = re.compile(r"\b(?:trace_id|req_id|correlation_id)=([A-Za-z0-9_-]+)")
CONTINUATION_PREFIXES = ("Traceback (most recent call last):", "Caused by:")


def _is_continuation_line(raw_line: str) -> bool:
    if not raw_line:
        return False
    if raw_line[0] in (" ", "\t"):
        return True
    stripped = raw_line.lstrip()
    return stripped.startswith(CONTINUATION_PREFIXES)


def _escape_md_inline(text: str) -> str:
    """Safely wrap text in Markdown inline code, escaping backticks if present."""
    if "`" not in text:
        return f"`{text}`"
    # Use a longer backtick fence than any run of backticks in text
    max_run = max(len(m.group(0)) for m in re.finditer(r"`+", text))
    fence = "`" * (max_run + 1)
    return f"{fence} {text} {fence}"


def parse_log_lines(lines: List[str]) -> Tuple[List[LogEntry], int]:
    """Parse raw log lines into LogEntry objects, attaching stack traces and counting malformed lines."""
    entries: List[LogEntry] = []
    malformed = 0

    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue

        m = LOG_PATTERN.match(stripped)
        if m:
            raw_ts = m.group("ts")
            ts_norm = raw_ts.replace("Z", "+00:00")
            try:
                ts = datetime.fromisoformat(ts_norm)
            except ValueError:
                malformed += 1
                continue

            assumed_utc = False
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
                assumed_utc = True
            else:
                ts = ts.astimezone(timezone.utc)

            level = m.group("level")
            if level == "WARNING":
                level = "WARN"

            msg = m.group("msg").strip()
            corr_match = CORR_PATTERN.search(msg)
            corr_id = corr_match.group(1) if corr_match else None

            entries.append(
                LogEntry(
                    line_number=idx,
                    timestamp=ts,
                    raw_timestamp=raw_ts,
                    timestamp_assumed_utc=assumed_utc,
                    severity=level,
                    service=m.group("service").strip(),
                    message=msg,
                    correlation_id=corr_id,
                    raw_line=stripped,
                )
            )
        elif entries and _is_continuation_line(raw):
            entries[-1].continuation_lines.append(raw.rstrip())
        else:
            malformed += 1

    return entries, malformed


def _classify_cause(messages: List[str], status: str) -> Tuple[List[str], str, List[str]]:
    """Return (likely_causes, uncertainty, human_verification_steps) deterministically."""
    joined = " ".join(messages).lower()

    if status == "ambiguous_anomaly":
        return (
            [
                "Transient resource contention or downstream latency spike (inconclusive from logs alone)."
            ],
            "HIGH UNCERTAINTY: Only WARN-level latency/retry signals were observed without an explicit ERROR or stack trace.",
            [
                "Check host CPU, memory, and network I/O metrics around the flagged timestamp.",
                "Inspect upstream/downstream service health and recent deployments.",
            ],
        )

    if "connection pool" in joined or "timeout" in joined or "database" in joined:
        return (
            [
                "Database connection pool exhaustion or upstream DB saturation causing error responses."
            ],
            "MODERATE UNCERTAINTY: Logs show connection/timeout errors, but exact root trigger (query lock vs. traffic spike) requires DB metrics.",
            [
                "Inspect active DB connections, slow-query logs, and pool max-size configuration.",
                "Verify whether a recent deployment altered connection-closing behavior.",
            ],
        )

    if "out of memory" in joined or "oom" in joined or "memory" in joined:
        return (
            ["Process memory exhaustion (OOM) or unbounded in-memory buffer growth."],
            "MODERATE UNCERTAINTY: Memory-related errors observed; heap/RSS telemetry needed to confirm leak vs. spike.",
            [
                "Review container/process memory limits and RSS usage trends.",
                "Check for large payload requests prior to the incident window.",
            ],
        )

    return (
        ["Unhandled application or dependency failure indicated by ERROR/CRITICAL/FATAL/ALERT log events."],
        "MODERATE UNCERTAINTY: Generic error signature matched; manual stack-trace and config review required.",
        [
            "Inspect full stack traces and correlate with recent config or code changes.",
            "Confirm whether the issue is self-recovering or ongoing.",
        ],
    )


def investigate_entries(
    entries: List[LogEntry],
    source_file: str,
    total_lines: int,
    malformed_lines: int,
    window_seconds: int = 60,
) -> InvestigationReport:
    """Sort chronologically, group same-service or explicitly correlated errors, and flag ambiguous warnings."""
    sorted_entries = sorted(
        entries,
        key=lambda e: (e.timestamp or datetime.min.replace(tzinfo=timezone.utc), e.line_number),
    )

    normal_count = sum(1 for e in sorted_entries if e.severity == "INFO")
    error_severities = {"ERROR", "CRITICAL", "FATAL", "ALERT"}
    error_entries = [e for e in sorted_entries if e.severity in error_severities]
    warn_entries = [e for e in sorted_entries if e.severity == "WARN"]

    incidents: List[Incident] = []
    groups: List[List[LogEntry]] = []

    for err in error_entries:
        matched_group = None
        for grp in reversed(groups):
            last_err = grp[-1]
            within_window = (
                err.timestamp is not None
                and last_err.timestamp is not None
                and (err.timestamp - last_err.timestamp).total_seconds() <= window_seconds
            )
            if not within_window:
                continue

            same_service = err.service == last_err.service
            shared_corr = (
                err.correlation_id is not None
                and any(g.correlation_id == err.correlation_id for g in grp)
            )
            if same_service or shared_corr:
                matched_group = grp
                break

        if matched_group is not None:
            matched_group.append(err)
        else:
            groups.append([err])

    sev_rank = {"ALERT": 4, "FATAL": 3, "CRITICAL": 2, "ERROR": 1}

    for idx, grp in enumerate(groups, start=1):
        msgs = [e.message for e in grp]
        causes, uncertainty, verify = _classify_cause(msgs, "confirmed_incident")
        services = sorted({e.service for e in grp})
        max_sev = max((e.severity for e in grp), key=lambda s: sev_rank.get(s, 0))
        is_cross_service = len(services) > 1

        # Count duplicates while preserving every evidence line number
        freq: Dict[Tuple[str, str], int] = {}
        for e in grp:
            key = (e.service, e.message)
            freq[key] = freq.get(key, 0) + 1
        dup_notes = [
            f"Duplicate message in {svc} repeated {cnt} times."
            for (svc, _), cnt in freq.items()
            if cnt > 1
        ]

        observed = [
            f"Observed {len(grp)} {max_sev}/ERROR event(s) across line(s) {', '.join(str(e.line_number) for e in grp)}."
        ] + dup_notes

        title_prefix = "Correlated cross-service" if is_cross_service else max_sev
        incidents.append(
            Incident(
                incident_id=f"INC-{idx:03d}",
                title=f"{title_prefix} incident in {', '.join(services)}",
                severity=max_sev,
                status="confirmed_incident",
                service=", ".join(services),
                start_time=grp[0].timestamp.isoformat() if grp[0].timestamp else None,
                end_time=grp[-1].timestamp.isoformat() if grp[-1].timestamp else None,
                observed_facts=observed,
                likely_causes=causes,
                uncertainty=uncertainty,
                human_verification_steps=verify,
                evidence=[
                    EvidenceRef(
                        line_number=e.line_number,
                        timestamp=e.timestamp.isoformat() if e.timestamp else None,
                        raw_timestamp=e.raw_timestamp,
                        severity=e.severity,
                        service=e.service,
                        message=e.message,
                        continuation_lines=e.continuation_lines,
                        repeat_count=freq[(e.service, e.message)],
                    )
                    for e in grp
                ],
            )
        )

    for w in warn_entries:
        in_error_window = any(
            g[0].timestamp is not None
            and g[-1].timestamp is not None
            and w.timestamp is not None
            and w.service in {e.service for e in g}
            and (g[0].timestamp.timestamp() - window_seconds <= w.timestamp.timestamp() <= g[-1].timestamp.timestamp() + window_seconds)
            for g in groups
        )
        if not in_error_window:
            causes, uncertainty, verify = _classify_cause([w.message], "ambiguous_anomaly")
            inc_num = len(incidents) + 1
            incidents.append(
                Incident(
                    incident_id=f"INC-{inc_num:03d}",
                    title=f"Ambiguous WARN anomaly in {w.service}",
                    severity="WARN",
                    status="ambiguous_anomaly",
                    service=w.service,
                    start_time=w.timestamp.isoformat() if w.timestamp else None,
                    end_time=w.timestamp.isoformat() if w.timestamp else None,
                    observed_facts=[
                        f"Observed isolated WARN event at line {w.line_number}: {w.message}"
                    ],
                    likely_causes=causes,
                    uncertainty=uncertainty,
                    human_verification_steps=verify,
                    evidence=[
                        EvidenceRef(
                            line_number=w.line_number,
                            timestamp=w.timestamp.isoformat() if w.timestamp else None,
                            raw_timestamp=w.raw_timestamp,
                            severity=w.severity,
                            service=w.service,
                            message=w.message,
                            continuation_lines=w.continuation_lines,
                        )
                    ],
                )
            )

    summary_notes = [
        f"Parsed {len(sorted_entries)} valid log lines ({normal_count} INFO, {malformed_lines} malformed).",
        f"Identified {len(incidents)} incident/anomaly record(s).",
        "Offline deterministic mode: no external LLM calls or automated remediation were performed.",
    ]

    return InvestigationReport(
        generated_at_utc=datetime.now(timezone.utc).isoformat(),
        source_file=source_file,
        total_lines=total_lines,
        parsed_lines=len(sorted_entries),
        malformed_lines=malformed_lines,
        normal_event_count=normal_count,
        incidents=incidents,
        summary_notes=summary_notes,
    )


def render_markdown_report(report: InvestigationReport) -> str:
    lines = [
        "# AIOps Incident Investigation Report",
        "",
        f"- **Generated (UTC):** `{report.generated_at_utc}`",
        f"- **Mode:** `{report.mode}`",
        f"- **Source File:** {_escape_md_inline(report.source_file)}",
        f"- **Lines:** {report.total_lines} total | {report.parsed_lines} parsed | {report.malformed_lines} malformed | {report.normal_event_count} normal (`INFO`)",
        "",
    ]

    if not report.incidents:
        lines.append("## Result: No Incidents Detected\n")
        lines.append("All parsed events were normal (`INFO`).\n")
    else:
        for inc in report.incidents:
            lines.append(f"## {inc.incident_id}: {inc.title}")
            lines.append(f"- **Status:** `{inc.status}` | **Severity:** `{inc.severity}` | **Service:** `{inc.service}`")
            lines.append(f"- **Window (UTC):** `{inc.start_time}` → `{inc.end_time}`")
            lines.append("\n### Observed Facts")
            for f in inc.observed_facts:
                lines.append(f"- {f}")
            lines.append("\n### Likely Causes (Inferred)")
            for c in inc.likely_causes:
                lines.append(f"- {c}")
            lines.append(f"\n### Uncertainty\n- {inc.uncertainty}")
            lines.append("\n### Human Verification Recommendations")
            for v in inc.human_verification_steps:
                lines.append(f"- [ ] {v}")
            lines.append("\n### Evidence References")
            for ev in inc.evidence:
                lines.append(
                    f"- Line {ev.line_number} (`{ev.severity}` | `{ev.service}`): {_escape_md_inline(ev.message)}"
                )
                for cl in ev.continuation_lines:
                    lines.append(f"  - {_escape_md_inline(cl)}")
            lines.append("")

    lines.append("## Summary Notes")
    for note in report.summary_notes:
        lines.append(f"- {note}")

    return "\n".join(lines) + "\n"


def run_investigation(log_path: Path, out_dir: Optional[Path] = None) -> InvestigationReport:
    raw_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    entries, malformed = parse_log_lines(raw_lines)
    report = investigate_entries(
        entries=entries,
        source_file=str(log_path),
        total_lines=len(raw_lines),
        malformed_lines=malformed,
    )

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "incident_report.json").write_text(
            report.model_dump_json(indent=2), encoding="utf-8"
        )
        (out_dir / "incident_report.md").write_text(
            render_markdown_report(report), encoding="utf-8"
        )

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline Deterministic AIOps Incident Investigator")
    parser.add_argument("log_file", type=Path, help="Path to local synthetic log file")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory to write JSON/MD reports")
    args = parser.parse_args()

    report = run_investigation(args.log_file, args.out_dir)
    print(render_markdown_report(report))


if __name__ == "__main__":
    main()
