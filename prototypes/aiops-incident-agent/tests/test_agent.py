from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROTOTYPE_DIR = Path(__file__).resolve().parent.parent
if str(PROTOTYPE_DIR) not in sys.path:
    sys.path.insert(0, str(PROTOTYPE_DIR))

from agent import investigate_entries, parse_log_lines, render_markdown_report, run_investigation


class TestIncidentAgent(unittest.TestCase):
    # --- Existing 5 tests ---
    def test_normal_events_only(self) -> None:
        lines = [
            "2026-12-16T02:00:01Z INFO [api-gateway] Health check passed",
            "2026-12-16T02:00:05Z INFO [auth-service] Login ok",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(malformed, 0)
        self.assertEqual(report.normal_event_count, 2)
        self.assertEqual(len(report.incidents), 0)

    def test_clear_incident_grouping_and_evidence(self) -> None:
        lines = [
            "2026-12-16T02:01:02Z ERROR [order-service] Database connection pool exhausted",
            "2026-12-16T02:01:05Z ERROR [order-service] Query timeout after 5000ms",
            "2026-12-16T02:01:09Z CRITICAL [api-gateway] Upstream 503 trace_id=req-42",
            "2026-12-16T02:01:04Z ERROR [order-service] Retrying DB trace_id=req-42",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        inc = report.incidents[0]
        self.assertEqual(inc.status, "confirmed_incident")
        self.assertEqual(inc.severity, "CRITICAL")
        self.assertEqual(len(inc.evidence), 4)
        self.assertTrue(len(inc.likely_causes) > 0)
        self.assertTrue(len(inc.human_verification_steps) > 0)

    def test_ambiguous_incident_flags_high_uncertainty(self) -> None:
        lines = [
            "2026-12-16T02:05:30Z WARN [billing-worker] Elevated response latency observed",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        inc = report.incidents[0]
        self.assertEqual(inc.status, "ambiguous_anomaly")
        self.assertIn("HIGH UNCERTAINTY", inc.uncertainty)

    def test_malformed_logs_handled_gracefully(self) -> None:
        lines = [
            "INVALID_LINE_1",
            "2026-12-16T02:00:01Z INFO [api-gateway] Health check passed",
            "2026-99-99T00:00:00Z ERROR [bad-date] Bad timestamp",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(len(entries), 1)
        self.assertEqual(malformed, 2)

    def test_json_and_markdown_report_generation(self) -> None:
        sample_log = PROTOTYPE_DIR / "samples" / "synthetic_app.log"
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            run_investigation(sample_log, out_dir=out_dir)
            json_path = out_dir / "incident_report.json"
            md_path = out_dir / "incident_report.md"
            self.assertTrue(json_path.exists())
            self.assertTrue(md_path.exists())

            parsed_json = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(parsed_json["mode"], "offline_deterministic")
            self.assertEqual(parsed_json["malformed_lines"], 1)
            self.assertEqual(len(parsed_json["incidents"]), 3)

            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("Observed Facts", md_text)
            self.assertIn("Human Verification Recommendations", md_text)
            self.assertIn("Evidence References", md_text)

    # --- 12 Required Regression Tests ---
    def test_reg_01_mixed_timezone_offsets(self) -> None:
        lines = [
            "2026-12-16T02:01:00.123Z ERROR [svc-a] Err1",
            "2026-12-16T05:01:05+03:00 ERROR [svc-a] Err2",
            "2026-12-15T21:01:10-05:00 ERROR [svc-a] Err3",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(malformed, 0)
        self.assertEqual(len(entries), 3)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        self.assertEqual(report.incidents[0].evidence[1].raw_timestamp, "2026-12-16T05:01:05+03:00")

    def test_reg_02_naive_and_aware_timestamps(self) -> None:
        lines = [
            "2026-12-16T02:01:00 ERROR [svc-a] Naive timestamp",
            "2026-12-16T02:01:10Z ERROR [svc-a] Aware timestamp",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(malformed, 0)
        self.assertTrue(entries[0].timestamp_assumed_utc)
        self.assertFalse(entries[1].timestamp_assumed_utc)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)

    def test_reg_03_unrelated_services_within_60s(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [auth-service] Invalid token",
            "2026-12-16T02:01:10Z ERROR [billing-worker] Gateway timeout",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 2)

    def test_reg_04_same_service_within_window(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [order-service] Err A",
            "2026-12-16T02:01:45Z ERROR [order-service] Err B",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed, window_seconds=60)
        self.assertEqual(len(report.incidents), 1)

    def test_reg_05_incident_spanning_over_60s(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [order-service] Err 1",
            "2026-12-16T02:02:05Z ERROR [order-service] Err 2",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed, window_seconds=60)
        self.assertEqual(len(report.incidents), 2)

    def test_reg_06_out_of_order_timestamps(self) -> None:
        lines = [
            "2026-12-16T02:01:20Z ERROR [svc-a] Later event",
            "2026-12-16T02:01:05Z ERROR [svc-a] Earlier event",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        self.assertEqual([e.line_number for e in report.incidents[0].evidence], [2, 1])

    def test_reg_07_multiline_stack_traces(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [svc-a] Unhandled exception",
            "Traceback (most recent call last):",
            '  File "app.py", line 10, in <module>',
            "    raise ValueError('boom')",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(malformed, 0)
        self.assertEqual(len(entries), 1)
        self.assertEqual(len(entries[0].continuation_lines), 3)

    def test_reg_08_duplicate_log_entries(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [svc-a] Same error",
            "2026-12-16T02:01:05Z ERROR [svc-a] Same error",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        self.assertEqual(report.incidents[0].evidence[0].repeat_count, 2)
        self.assertTrue(any("repeated 2 times" in f for f in report.incidents[0].observed_facts))

    def test_reg_09_fatal_and_alert_severity(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z FATAL [svc-a] Kernel panic",
            "2026-12-16T02:01:05Z ALERT [svc-a] Immediate action required",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(malformed, 0)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        self.assertEqual(report.incidents[0].severity, "ALERT")

    def test_reg_10_markdown_backticks_escaped(self) -> None:
        lines = [
            "2026-12-16T02:01:00Z ERROR [svc-a] Failed parsing `config.yaml`",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        md = render_markdown_report(report)
        self.assertIn("`` Failed parsing `config.yaml` ``", md)

    def test_reg_11_missing_timestamps(self) -> None:
        lines = [
            "ERROR [svc-a] Missing timestamp",
        ]
        entries, malformed = parse_log_lines(lines)
        self.assertEqual(len(entries), 0)
        self.assertEqual(malformed, 1)

    def test_reg_12_ambiguous_incident_without_sufficient_evidence(self) -> None:
        lines = [
            "2026-12-16T02:05:30Z WARN [cache-node] Cache miss ratio elevated",
        ]
        entries, malformed = parse_log_lines(lines)
        report = investigate_entries(entries, "memory", len(lines), malformed)
        self.assertEqual(len(report.incidents), 1)
        self.assertEqual(report.incidents[0].status, "ambiguous_anomaly")
        self.assertIn("HIGH UNCERTAINTY", report.incidents[0].uncertainty)


if __name__ == "__main__":
    unittest.main()
