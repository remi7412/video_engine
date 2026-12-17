"""Regression tests for Taskeen AIOps QC metadata sync and weekly reporting accuracy."""

import json
import os
import tempfile
import unittest

from engine.backlog import add_backlog_item
from engine.qc import write_qc_report
from engine.reporting import generate_weekly_report


def _write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


class TestReportingAndQcMetrics(unittest.TestCase):
    def _seed_13_all_passing(self, td: str) -> tuple[str, str, str, str, str]:
        bp = os.path.join(td, "backlog.json")
        cp = os.path.join(td, "schedule_config.json")
        pd = os.path.join(td, "plans")
        jd = os.path.join(td, "jobs")
        rd = os.path.join(td, "reports")

        # 11 rendered (legacy pre-job style with qc_report.json written by quality-check)
        for i in range(1, 12):
            vid = f"legacy_{i:02d}"
            add_backlog_item(
                {
                    "id": vid,
                    "topic": f"Legacy Topic {i}",
                    "category": "Python and Technical Tutorials" if i == 1 else "AI Systems and Agents",
                    "status": "rendered",
                    "targetWeek": "2026-W50",
                },
                bp,
            )
            write_qc_report(
                os.path.join(jd, vid, "qc_report.json"),
                {
                    "checkedAt": "2026-12-09T02:30:00+00:00",
                    "status": "passed",
                    "passed": True,
                    "errors": [],
                    "technicalQc": {"status": "passed", "passed": True, "errors": []},
                    "metadataCompleteness": {"status": "partial_legacy"},
                },
            )

        # 1 awaiting_approval
        add_backlog_item(
            {
                "id": "awaiting_01",
                "topic": "n8n MCP Canvas",
                "category": "n8n and Workflow Automation",
                "status": "awaiting_approval",
                "targetWeek": "2026-W50",
            },
            bp,
        )
        _write_json(
            os.path.join(jd, "awaiting_01", "metadata.json"),
            {
                "videoId": "awaiting_01",
                "status": "awaiting_approval",
                "qualityControl": {
                    "checkedAt": "2026-12-09T02:30:00+00:00",
                    "status": "passed",
                    "passed": True,
                    "technicalQc": {"status": "passed", "passed": True, "errors": []},
                    "metadataCompleteness": {"status": "complete"},
                },
            },
        )

        # 1 approved and packaged
        add_backlog_item(
            {
                "id": "packaged_01",
                "topic": "LLM Fallback",
                "category": "AI Systems and Agents",
                "status": "packaged",
                "targetWeek": "2026-W50",
            },
            bp,
        )
        _write_json(
            os.path.join(jd, "packaged_01", "metadata.json"),
            {
                "videoId": "packaged_01",
                "status": "packaged",
                "renderDurationSeconds": 55.0,
                "productionDurationSeconds": 58.0,
                "qualityControl": {
                    "checkedAt": "2026-12-09T02:30:00+00:00",
                    "status": "passed",
                    "passed": True,
                    "technicalQc": {"status": "passed", "passed": True, "errors": []},
                    "metadataCompleteness": {"status": "complete"},
                },
            },
        )
        return bp, cp, pd, jd, rd

    def test_13_passing_and_mutually_exclusive_stages(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bp, cp, pd, jd, rd = self._seed_13_all_passing(td)
            rep = generate_weekly_report("2026-W50", bp, cp, pd, jobs_dir=jd, reports_dir=rd)
            m = rep["metrics"]

            self.assertEqual(m["plannedShorts"], 13)
            self.assertEqual(m["renderedShorts"], 11)
            self.assertEqual(m["qcPassedShorts"], 0)
            self.assertEqual(m["latestTechnicalQcPassedShorts"], 13)
            self.assertEqual(m["awaitingApprovalShorts"], 1)
            self.assertEqual(m["approvedShorts"], 0)
            self.assertEqual(m["packagedShorts"], 1)
            self.assertEqual(m["publishedShorts"], 0)
            self.assertEqual(m["qcFailureCount"], 0)
            # Verify packaged video is not double-counted in renderedShorts or approvedShorts
            self.assertEqual(
                m["renderedShorts"]
                + m["qcPassedShorts"]
                + m["awaitingApprovalShorts"]
                + m["approvedShorts"]
                + m["packagedShorts"]
                + m["publishedShorts"],
                13,
            )

    def test_one_failed_qc_and_approved_vs_packaged(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bp, cp, pd, jd, rd = self._seed_13_all_passing(td)

            # Add 1 QC-failed job and 1 approved (not yet packaged) job
            add_backlog_item(
                {
                    "id": "failed_01",
                    "topic": "Broken Asset Short",
                    "category": "AI Systems and Agents",
                    "status": "quality_check_failed",
                    "targetWeek": "2026-W50",
                },
                bp,
            )
            write_qc_report(
                os.path.join(jd, "failed_01", "qc_report.json"),
                {
                    "checkedAt": "2026-12-09T02:35:00+00:00",
                    "status": "failed",
                    "passed": False,
                    "errors": ["scene_assets_valid: missing=1"],
                    "technicalQc": {
                        "status": "failed",
                        "passed": False,
                        "errors": ["scene_assets_valid: missing=1"],
                    },
                    "metadataCompleteness": {"status": "complete"},
                },
            )

            add_backlog_item(
                {
                    "id": "approved_01",
                    "topic": "Approved Not Packaged",
                    "category": "Python and Technical Tutorials",
                    "status": "approved",
                    "targetWeek": "2026-W50",
                },
                bp,
            )
            _write_json(
                os.path.join(jd, "approved_01", "metadata.json"),
                {
                    "videoId": "approved_01",
                    "status": "approved",
                    "qualityControl": {
                        "checkedAt": "2026-12-09T02:35:00+00:00",
                        "status": "passed",
                        "passed": True,
                        "technicalQc": {"status": "passed", "passed": True, "errors": []},
                    },
                },
            )

            rep = generate_weekly_report("2026-W50", bp, cp, pd, jobs_dir=jd, reports_dir=rd)
            m = rep["metrics"]
            self.assertEqual(m["plannedShorts"], 15)
            self.assertEqual(m["latestTechnicalQcPassedShorts"], 14)
            self.assertEqual(m["qcFailureCount"], 1)
            self.assertEqual(m["failedShorts"], 1)
            self.assertEqual(m["awaitingApprovalShorts"], 1)
            self.assertEqual(m["approvedShorts"], 1)
            self.assertEqual(m["packagedShorts"], 1)
            self.assertEqual(rep["qcFailures"][0]["videoId"], "failed_01")

    def test_rerun_qc_updates_report_accurately(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bp, cp, pd, jd, rd = self._seed_13_all_passing(td)
            # Simulate stale failed QC in metadata.json, followed by newer passing qc_report.json rerun
            _write_json(
                os.path.join(jd, "legacy_01", "metadata.json"),
                {
                    "videoId": "legacy_01",
                    "status": "rendered",
                    "qualityControl": {
                        "checkedAt": "2026-12-09T01:00:00+00:00",
                        "status": "failed",
                        "passed": False,
                        "technicalQc": {"status": "failed", "passed": False, "errors": ["old error"]},
                    },
                },
            )
            write_qc_report(
                os.path.join(jd, "legacy_01", "qc_report.json"),
                {
                    "checkedAt": "2026-12-09T03:00:00+00:00",
                    "status": "passed",
                    "passed": True,
                    "technicalQc": {"status": "passed", "passed": True, "errors": []},
                    "metadataCompleteness": {"status": "partial_legacy"},
                },
            )

            rep = generate_weekly_report("2026-W50", bp, cp, pd, jobs_dir=jd, reports_dir=rd)
            m = rep["metrics"]
            self.assertEqual(m["latestTechnicalQcPassedShorts"], 13)
            self.assertEqual(m["qcFailureCount"], 0)
            legacy_item = next(it for it in rep["items"] if it["id"] == "legacy_01")
            self.assertEqual(legacy_item["qcStatus"], "passed")
            self.assertTrue(legacy_item["latestTechnicalQcPassed"])


if __name__ == "__main__":
    unittest.main()
