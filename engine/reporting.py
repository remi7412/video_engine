"""Weekly production reporting (Markdown + JSON) with strict stage distinctions and real measured metrics."""

from datetime import datetime, timezone
import json
import os
from typing import Any

from .backlog import BACKLOG_PATH, BACKLOG_STATUSES, _atomic_write_json, load_backlog, resolve_week_label
from .planner import PLANS_DIR, SCHEDULE_CONFIG_PATH, generate_weekly_plan

REPORTS_DIR = os.path.join("production", "reports")


def _load_latest_qc(meta: dict[str, Any], qc_report_path: str) -> dict[str, Any]:
    """Load the newest QC record from qc_report.json or metadata.json['qualityControl']."""
    meta_qc = meta.get("qualityControl") if isinstance(meta.get("qualityControl"), dict) else {}
    file_qc: dict[str, Any] = {}
    if os.path.isfile(qc_report_path):
        try:
            with open(qc_report_path, "r", encoding="utf-8-sig") as qf:
                loaded = json.load(qf)
            if isinstance(loaded, dict):
                file_qc = loaded
        except Exception:
            file_qc = {}

    if file_qc and meta_qc:
        file_ts = str(file_qc.get("checkedAt") or "")
        meta_ts = str(meta_qc.get("checkedAt") or "")
        return file_qc if file_ts >= meta_ts else meta_qc
    return file_qc or meta_qc


def generate_weekly_report(
    week_arg: str | None = "current",
    backlog_path: str = BACKLOG_PATH,
    config_path: str = SCHEDULE_CONFIG_PATH,
    plans_dir: str = PLANS_DIR,
    jobs_dir: str = "jobs",
    reports_dir: str = REPORTS_DIR,
) -> dict[str, Any]:
    """Compute distinct stage counts and measured durations without inventing unavailable history."""
    week_str = resolve_week_label(week_arg)
    plan = generate_weekly_plan(
        week_arg=week_str,
        backlog_path=backlog_path,
        config_path=config_path,
        plans_dir=plans_dir,
    )
    backlog = load_backlog(backlog_path)
    week_items = [it for it in backlog["items"] if it.get("targetWeek") == week_str]

    render_durations: list[float] = []
    production_durations: list[float] = []
    video_durations: list[float] = []
    duration_mode_counts: dict[str, int] = {}
    missing_duration_ids: list[str] = []
    qc_failures: list[dict[str, Any]] = []
    latest_technical_qc_passed = 0
    job_details: list[dict[str, Any]] = []

    stage_counts: dict[str, int] = {st: 0 for st in BACKLOG_STATUSES}

    for it in week_items:
        vid = it["id"]
        status = it["status"]
        stage_counts[status] = stage_counts.get(status, 0) + 1

        meta_path = os.path.join(jobs_dir, vid, "metadata.json")
        qc_report_path = os.path.join(jobs_dir, vid, "qc_report.json")
        meta: dict[str, Any] = {}
        if os.path.isfile(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8-sig") as mf:
                    meta = json.load(mf)
            except Exception:
                meta = {}

        r_dur = meta.get("renderDurationSeconds")
        p_dur = meta.get("productionDurationSeconds")
        if isinstance(r_dur, (int, float)) and r_dur > 0:
            render_durations.append(float(r_dur))
        else:
            missing_duration_ids.append(vid)

        if isinstance(p_dur, (int, float)) and p_dur > 0:
            production_durations.append(float(p_dur))

        qc = _load_latest_qc(meta, qc_report_path)
        tech_qc = qc.get("technicalQc") or qc
        if qc:
            if bool(tech_qc.get("passed")) and tech_qc.get("status") != "failed":
                latest_technical_qc_passed += 1
            else:
                qc_failures.append(
                    {
                        "videoId": vid,
                        "status": tech_qc.get("status", "failed"),
                        "errors": tech_qc.get("errors") or [],
                    }
                )

        # Video duration metrics (distinct from renderDurationSeconds)
        duration_mode = meta.get("durationMode") or "legacy_unconfigured"
        duration_mode_counts[duration_mode] = duration_mode_counts.get(duration_mode, 0) + 1
        target_dur = meta.get("targetDurationSeconds")
        actual_dur = meta.get("actualDurationSeconds") or meta.get("durationSeconds")
        if not isinstance(actual_dur, (int, float)):
            probe_dur = (qc.get("probe") or {}).get("duration") if qc else None
            if isinstance(probe_dur, (int, float)) and probe_dur > 0:
                actual_dur = round(float(probe_dur), 2)
        if isinstance(actual_dur, (int, float)) and actual_dur > 0:
            video_durations.append(float(actual_dur))
        else:
            actual_dur = None

        dur_variance = meta.get("durationVarianceSeconds")
        if dur_variance is None and isinstance(actual_dur, (int, float)) and isinstance(target_dur, (int, float)):
            dur_variance = round(float(actual_dur) - float(target_dur), 2)

        job_details.append(
            {
                "id": vid,
                "topic": it["topic"],
                "category": it["category"],
                "scheduledDay": it.get("scheduledDay") or "Unscheduled",
                "status": status,
                "durationMode": duration_mode,
                "targetDurationSeconds": target_dur if isinstance(target_dur, (int, float)) else None,
                "actualDurationSeconds": actual_dur,
                "durationVarianceSeconds": dur_variance,
                "qcStatus": tech_qc.get("status") if qc else "not_run",
                "latestTechnicalQcPassed": bool(tech_qc.get("passed")) and tech_qc.get("status") != "failed" if qc else None,
                "metadataCompleteness": (qc.get("metadataCompleteness") or {}).get("status") if qc else "unknown",
                "renderDurationSeconds": r_dur if isinstance(r_dur, (int, float)) else None,
                "productionDurationSeconds": p_dur if isinstance(p_dur, (int, float)) else None,
            }
        )

    # Distinct, non-overlapping stage counts (a 'rendered' video is NEVER counted as approved/packaged/published)
    rendered_only = stage_counts.get("rendered", 0)
    qc_passed_only = stage_counts.get("quality_check_passed", 0)
    awaiting_approval_only = stage_counts.get("awaiting_approval", 0)
    approved_only = stage_counts.get("approved", 0)
    packaged_only = stage_counts.get("packaged", 0)
    published_only = stage_counts.get("published", 0)
    failed_count = stage_counts.get("quality_check_failed", 0) + stage_counts.get("rejected", 0)
    pending_count = (
        stage_counts.get("idea", 0)
        + stage_counts.get("planned", 0)
        + stage_counts.get("scripting", 0)
        + stage_counts.get("assets_pending", 0)
        + stage_counts.get("assets_ready", 0)
        + stage_counts.get("rendering", 0)
        + stage_counts.get("awaiting_approval", 0)
    )
    rendered_or_beyond = (
        rendered_only
        + qc_passed_only
        + awaiting_approval_only
        + approved_only
        + packaged_only
        + published_only
    )

    report = {
        "week": week_str,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "channelName": "Taskeen AIOps",
        "channelHandle": "@taskeen_aiops",
        "weeklyTarget": plan["weeklyTarget"],
        "stageBreakdown": {k: v for k, v in stage_counts.items() if v > 0},
        "metrics": {
            "plannedShorts": len(week_items),
            "assignedSlots": plan["summary"]["assignedCount"],
            "missingSlots": plan["summary"]["missingSlotsCount"],
            "renderedShorts": rendered_only,
            "renderedOrBeyondShorts": rendered_or_beyond,
            "qcPassedShorts": qc_passed_only,
            "latestTechnicalQcPassedShorts": latest_technical_qc_passed,
            "awaitingApprovalShorts": awaiting_approval_only,
            "approvedShorts": approved_only,
            "packagedShorts": packaged_only,
            "publishedShorts": published_only,
            "failedShorts": failed_count,
            "pendingVideos": pending_count,
            "delayedJobs": plan["summary"]["delayedCount"],
            "measuredVideoDurationCount": len(video_durations),
            "avgActualDurationSeconds": round(sum(video_durations) / len(video_durations), 2)
            if video_durations
            else None,
            "durationModeBreakdown": duration_mode_counts,
            "measuredRenderJobsCount": len(render_durations),
            "missingRenderDurationCount": len(missing_duration_ids),
            "totalRenderDurationSeconds": round(sum(render_durations), 2)
            if render_durations
            else None,
            "avgRenderDurationSeconds": round(sum(render_durations) / len(render_durations), 2)
            if render_durations
            else None,
            "totalProductionDurationSeconds": round(sum(production_durations), 2)
            if production_durations
            else None,
            "avgProductionDurationSeconds": round(sum(production_durations) / len(production_durations), 2)
            if production_durations
            else None,
            "qcFailureCount": len(qc_failures),
        },
        "qcFailures": qc_failures,
        "delayedJobs": plan.get("delayedJobs", []),
        "slots": plan["slots"],
        "items": job_details,
    }

    os.makedirs(reports_dir, exist_ok=True)
    json_path = os.path.join(reports_dir, f"{week_str}_report.json")
    md_path = os.path.join(reports_dir, f"{week_str}_report.md")
    _atomic_write_json(json_path, report)

    m = report["metrics"]
    v_dur_str = (
        f"{m['avgActualDurationSeconds']}s across {m['measuredVideoDurationCount']} measured videos"
        if m["avgActualDurationSeconds"] is not None
        else "Unavailable"
    )
    r_dur_str = (
        f"{m['totalRenderDurationSeconds']}s (avg {m['avgRenderDurationSeconds']}s across {m['measuredRenderJobsCount']} measured jobs)"
        if m["totalRenderDurationSeconds"] is not None
        else "Unavailable (no measured renders)"
    )
    p_dur_str = (
        f"{m['totalProductionDurationSeconds']}s (avg {m['avgProductionDurationSeconds']}s)"
        if m["totalProductionDurationSeconds"] is not None
        else "Unavailable"
    )
    md_lines = [
        f"# Taskeen AIOps Weekly Production Report — {week_str}",
        "",
        f"Generated: `{report['generatedAt']}`",
        "",
        "## Summary Metrics (Distinct Stages)",
        "",
        f"- **Weekly Target:** {report['weeklyTarget']} Shorts",
        f"- **Planned Shorts (in week):** {m['plannedShorts']}",
        f"- **Assigned / Missing Slots:** {m['assignedSlots']} assigned / {m['missingSlots']} missing",
        f"- **Rendered (unreviewed):** {m['renderedShorts']} (Total rendered or beyond: {m['renderedOrBeyondShorts']})",
        f"- **QC Passed (workflow stage):** {m['qcPassedShorts']} (Latest technical QC passed: {m['latestTechnicalQcPassedShorts']})",
        f"- **Awaiting Approval:** {m['awaitingApprovalShorts']}",
        f"- **Approved (ready to package):** {m['approvedShorts']}",
        f"- **Packaged (ready for YouTube Studio):** {m['packagedShorts']}",
        f"- **Published:** {m['publishedShorts']}",
        f"- **Failed / Rejected:** {m['failedShorts']} (QC failures: {m['qcFailureCount']})",
        f"- **Pending Videos:** {m['pendingVideos']}",
        f"- **Delayed Jobs:** {m['delayedJobs']}",
        f"- **Average Video Duration:** {v_dur_str}",
        f"- **Measured Render Duration:** {r_dur_str}",
        f"- **Measured Production Duration:** {p_dur_str}",
        "",
        "## Weekly Schedule Slots",
        "",
        "| Day | Date | Category | Content ID | Status |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in plan["slots"]:
        md_lines.append(
            f"| {s['day']} | {s['date']} | {s['slotCategory']} | {s['contentId'] or '_MISSING_'} | {s['status']} |"
        )

    if qc_failures:
        md_lines.extend(["", "## QC Failures", ""])
        for qf in qc_failures:
            md_lines.append(f"- **{qf['videoId']}** ({qf['status']}): {'; '.join(qf['errors'])}")

    if report["delayedJobs"]:
        md_lines.extend(["", "## Delayed Jobs", ""])
        for dj in report["delayedJobs"]:
            md_lines.append(f"- **{dj['id']}** ({dj['targetWeek']}, {dj['status']}): {dj['reason']}")

    with open(md_path, "w", encoding="utf-8") as mf:
        mf.write("\n".join(md_lines) + "\n")

    report["jsonReportPath"] = json_path
    report["markdownReportPath"] = md_path
    return report
