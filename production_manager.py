"""Taskeen AIOps Production Operations & Batch Manager CLI.

Reuses build_short.py and engine/* modules for backlog management, weekly planning,
asset validation, resumable batch rendering, QC verification, manual approval,
YouTube Studio packaging, and weekly production reporting.
"""

import argparse
import glob
import json
import logging
import os
import sys
from typing import Any

from build_short import (
    JOBS_DIR,
    OUT_DIR,
    PUBLIC_DIR,
    SCRIPTS_DIR,
    get_job_paths,
    render_single_script,
    resolve_script_path,
)
from engine.approval import (
    DEFAULT_PUBLISHING_DIR,
    approve_job,
    build_review_record,
    load_metadata,
    mark_published,
    package_approved_job,
    reject_job,
    request_revision,
    save_metadata,
)
from engine.backlog import (
    BACKLOG_PATH,
    add_backlog_item,
    load_backlog,
    resolve_week_label,
    sync_backlog_with_workspace,
    update_backlog_item,
)
from engine.planner import (
    PLANS_DIR,
    SCHEDULE_CONFIG_PATH,
    assign_topic_to_slot,
    generate_weekly_plan,
    rollover_unfinished_jobs,
)
from engine.qc import run_quality_checks, write_qc_report
from engine.reporting import REPORTS_DIR, generate_weekly_report
from engine.schema import validate_all_job_assets

MANAGER_LOG_PATH = os.path.join("production", "production_manager.log")


def _setup_manager_logger() -> logging.Logger:
    os.makedirs(os.path.dirname(MANAGER_LOG_PATH) or ".", exist_ok=True)
    logger = logging.getLogger("owufy.production_manager")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        fh = logging.FileHandler(MANAGER_LOG_PATH, mode="a", encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(fh)
    return logger


def _items_for_scope(
    week_arg: str | None,
    item_id: str | None,
    sync: bool = True,
) -> tuple[list[dict[str, Any]], str | None]:
    if sync:
        backlog = sync_backlog_with_workspace(
            scripts_dir=SCRIPTS_DIR,
            jobs_dir=JOBS_DIR,
            out_dir=OUT_DIR,
            backlog_path=BACKLOG_PATH,
            import_untracked_scripts=True,
        )
    else:
        backlog = load_backlog(BACKLOG_PATH)

    items = backlog["items"]
    if item_id:
        filtered = [it for it in items if it["id"] == item_id]
        if not filtered:
            raise KeyError(f"Backlog item '{item_id}' not found")
        return filtered, None

    if week_arg:
        week_str = resolve_week_label(week_arg)
        plan = generate_weekly_plan(
            week_arg=week_str,
            backlog_path=BACKLOG_PATH,
            config_path=SCHEDULE_CONFIG_PATH,
            plans_dir=PLANS_DIR,
        )
        slot_ids = [s["contentId"] for s in plan["slots"] if s.get("contentId")]
        by_id = {it["id"]: it for it in items}
        scoped = [by_id[cid] for cid in slot_ids if cid in by_id]
        for it in items:
            if it.get("targetWeek") == week_str and it["id"] not in slot_ids:
                scoped.append(it)
        return scoped, week_str

    return items, None


def cmd_status(args: argparse.Namespace) -> int:
    backlog = sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
    )
    week_filter = resolve_week_label(args.week) if args.week else None
    items = [
        it
        for it in backlog["items"]
        if not week_filter or it.get("targetWeek") == week_filter
    ]

    counts: dict[str, int] = {}
    for it in items:
        counts[it["status"]] = counts.get(it["status"], 0) + 1

    print(f"Taskeen AIOps Production Status ({len(items)} items)" + (f" [week={week_filter}]" if week_filter else ""))
    print("Status breakdown:", json.dumps(counts))
    for it in items:
        print(
            f"  - {it['id']} | week={it.get('targetWeek','-')} | day={it.get('scheduledDay') or '-'} "
            f"| status={it['status']} | tpl={it.get('template')} | {it['topic']}"
        )
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
    )

    if args.rollover_from:
        res = rollover_unfinished_jobs(
            from_week_arg=args.rollover_from,
            to_week_arg=args.week or "current",
            backlog_path=BACKLOG_PATH,
            config_path=SCHEDULE_CONFIG_PATH,
            plans_dir=PLANS_DIR,
        )
        print(f"Rolled over {len(res['rolledOverIds'])} job(s) from {res['fromWeek']} -> {res['toWeek']}: {res['rolledOverIds']}")
        plan = res["plan"]
    elif args.assign_day and args.id:
        plan = assign_topic_to_slot(
            week_arg=args.week or "current",
            day=args.assign_day,
            content_id=args.id,
            topic=args.topic,
            backlog_path=BACKLOG_PATH,
            config_path=SCHEDULE_CONFIG_PATH,
            plans_dir=PLANS_DIR,
        )
    else:
        plan = generate_weekly_plan(
            week_arg=args.week or "current",
            backlog_path=BACKLOG_PATH,
            config_path=SCHEDULE_CONFIG_PATH,
            plans_dir=PLANS_DIR,
        )

    print(f"Weekly Plan — {plan['week']} (Target: {plan['weeklyTarget']} Shorts, Auto-Publish: {plan['autoPublish']})")
    for s in plan["slots"]:
        print(
            f"  [{s['day']:9s} {s['date']}] {s['slotCategory']} -> "
            f"{s['contentId'] or 'MISSING'} ({s['status']}) {s['topic'] or ''}"
        )
    print("Summary:", json.dumps(plan["summary"]))
    if plan["delayedJobs"]:
        print("Delayed Jobs:")
        for dj in plan["delayedJobs"]:
            print(f"  ! {dj['id']} ({dj['targetWeek']}, {dj['status']}): {dj['reason']}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    logger = _setup_manager_logger()
    items, _ = _items_for_scope(args.week, args.id)
    failures = 0
    checked = 0

    for it in items:
        script_ref = it.get("scriptRef")
        if not script_ref:
            print(f"  [WARN] {it['id']}: no scriptRef configured yet (status={it['status']})")
            continue
        try:
            script_path = resolve_script_path(script_ref)
            report = validate_all_job_assets(script_path, public_dir=PUBLIC_DIR)
            checked += 1
            if report["valid"]:
                warn_txt = f" (warnings: {len(report['warnings'])})" if report["warnings"] else ""
                print(f"  [OK] {it['id']} -> {len(report['assets'])} assets validated{warn_txt}")
                for w in report["warnings"]:
                    print(f"       WARN: {w}")
            else:
                failures += 1
                print(f"  [FAIL] {it['id']}: {'; '.join(report['errors'])}", file=sys.stderr)
                logger.error("Validation failed for %s: %s", it["id"], report["errors"])
        except Exception as exc:
            failures += 1
            print(f"  [FAIL] {it['id']}: {exc}", file=sys.stderr)
            logger.error("Validation exception for %s: %s", it["id"], exc)

    print(f"Validation summary: checked={checked}, failures={failures}")
    return 1 if failures > 0 else 0


def cmd_render(args: argparse.Namespace) -> int:
    storyboard_enabled = bool(
        getattr(args, "storyboard", False) or getattr(args, "storyboard_prepare_only", False)
    )
    storyboard_port = int(getattr(args, "storyboard_port", 8765))
    if storyboard_enabled and not args.id:
        print(
            "Error: --storyboard mode requires --id <backlog_item_id> to avoid blocking batch runs.",
            file=sys.stderr,
        )
        return 1
    if storyboard_port < 0 or storyboard_port > 65535:
        print(
            f"Error: --storyboard-port must be between 0 and 65535 (got {storyboard_port}).",
            file=sys.stderr,
        )
        return 1

    logger = _setup_manager_logger()
    items, week_str = _items_for_scope(args.week or "current", args.id)
    if not items:
        print("No backlog items matched render scope.")
        return 0

    logger.info("Starting batch render for week=%s (%d items)", week_str or "all", len(items))
    rendered = 0
    skipped = 0
    failed: list[str] = []

    for idx, it in enumerate(items, start=1):
        script_ref = it.get("scriptRef")
        if not script_ref:
            print(f"[{idx}/{len(items)}] Skipping {it['id']} (no scriptRef configured)")
            skipped += 1
            continue
        try:
            script_path = resolve_script_path(script_ref)
        except FileNotFoundError as exc:
            print(f"[{idx}/{len(items)}] FAILED {it['id']}: {exc}", file=sys.stderr)
            failed.append(it["id"])
            continue

        render_kwargs: dict[str, Any] = {}
        if storyboard_enabled:
            render_kwargs.update(
                {
                    "storyboard": True,
                    "storyboard_port": storyboard_port,
                    "open_browser": not bool(getattr(args, "no_browser", False)),
                    "storyboard_prepare_only": bool(
                        getattr(args, "storyboard_prepare_only", False)
                    ),
                }
            )
        ok, was_skipped = render_single_script(
            script_path=script_path,
            idx=idx,
            total=len(items),
            force=args.force,
            disable_music=args.no_music,
            strict_assets=args.strict_assets,
            concurrency=max(1, args.concurrency),
            retries=max(0, args.retries),
            video_id_override=it["id"],
            **render_kwargs,
        )
        if not ok:
            failed.append(it["id"])
        elif was_skipped:
            skipped += 1
        else:
            rendered += 1

    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Production render summary: rendered={rendered}, skipped={skipped}, failed={len(failed)}")
    if failed:
        logger.error("Batch render failures: %s", failed)
        return 1
    return 0


def cmd_quality_check(args: argparse.Namespace) -> int:
    items, _ = _items_for_scope(args.week, args.id)
    failures = 0
    checked = 0

    for it in items:
        vid = it["id"]
        paths = get_job_paths(vid)
        mp4_path = paths["output"] if os.path.isfile(paths["output"]) else paths["out_mp4"]
        if not os.path.isfile(mp4_path):
            print(f"  [SKIP] {vid}: no rendered MP4 found yet")
            continue

        props: dict[str, Any] = {}
        has_props_json = os.path.isfile(paths["props"])
        if has_props_json:
            with open(paths["props"], "r", encoding="utf-8-sig") as pf:
                props = json.load(pf)
        else:
            script_ref = it.get("scriptRef")
            if script_ref and os.path.isfile(script_ref):
                with open(script_ref, "r", encoding="utf-8-sig") as sf:
                    s_data = json.load(sf)
                props = {
                    "hookTitle": s_data.get("hookTitle", vid),
                    "channelName": s_data.get("channelName", "Taskeen AIOps"),
                    "channelHandle": s_data.get("channelHandle", "@taskeen_aiops"),
                    "slides": [{} for _ in (s_data.get("slides") or [])],
                    "scenes": s_data.get("scenes") or [],
                }

        meta: dict[str, Any] = {}
        if os.path.isfile(paths["metadata"]):
            meta = load_metadata(paths["metadata"])

        has_render_log = os.path.isfile(paths["log"])
        render_log = ""
        if has_render_log:
            with open(paths["log"], "r", encoding="utf-8", errors="ignore") as lf:
                render_log = lf.read()

        has_narration = bool(props.get("audioFileName")) or (not has_props_json)
        approval_state = (meta.get("approval") or {}).get("decision") or (
            "not_reviewed" if not os.path.isfile(paths["metadata"]) else "pending"
        )
        qc = run_quality_checks(
            mp4_path=mp4_path,
            props=props,
            asset_validation=meta.get("assetValidation"),
            has_narration=has_narration,
            render_log=render_log,
            has_props_json=has_props_json,
            has_render_log=has_render_log,
            approval_status=approval_state,
        )
        write_qc_report(paths["qc_report"], qc)
        checked += 1

        if os.path.isfile(paths["metadata"]):
            meta["qualityControl"] = qc
            if not qc["passed"]:
                meta["status"] = "quality_check_failed"
                meta["error"] = "; ".join(qc["errors"])
            elif meta.get("status") in {"rendered", "quality_check_failed"}:
                meta["status"] = "awaiting_approval"
            save_metadata(paths["metadata"], meta)
        else:
            # Persist QC metadata for pre-job legacy MP4s without altering their 'rendered' stage
            legacy_meta: dict[str, Any] = {
                "videoId": vid,
                "scriptPath": it.get("scriptRef") or "",
                "status": "rendered" if qc["passed"] else "quality_check_failed",
                "outPath": mp4_path,
                "qcReportPath": paths["qc_report"],
                "qualityControl": qc,
            }
            if not qc["passed"]:
                legacy_meta["error"] = "; ".join(qc["errors"])
            save_metadata(paths["metadata"], legacy_meta)

        meta_status = (qc.get("metadataCompleteness") or {}).get("status", "unknown")
        if qc["passed"]:
            print(f"  [{qc['status'].upper()} | metadata={meta_status}] {vid} -> {paths['qc_report']}")
        else:
            failures += 1
            print(f"  [FAILED | metadata={meta_status}] {vid} -> {'; '.join(qc['errors'])}", file=sys.stderr)

    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Quality check summary: checked={checked}, failed={failures}")
    return 1 if failures > 0 else 0


def cmd_approval_list(args: argparse.Namespace) -> int:
    backlog = sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
    )
    records: list[dict[str, Any]] = []
    for it in backlog["items"]:
        vid = it["id"]
        paths = get_job_paths(vid)
        if not os.path.isfile(paths["metadata"]):
            continue
        meta = load_metadata(paths["metadata"])
        props: dict[str, Any] = {}
        if os.path.isfile(paths["props"]):
            with open(paths["props"], "r", encoding="utf-8-sig") as pf:
                props = json.load(pf)
        rec = build_review_record(vid, meta, props, it.get("category", ""))
        rec["jobStatus"] = meta.get("status")
        records.append(rec)

    if args.json:
        print(json.dumps(records, indent=2))
        return 0

    print(f"Approval Queue ({len(records)} jobs with metadata):")
    for rec in records:
        print(
            f"  - {rec['videoId']} | status={rec['jobStatus']} | qc={rec['qcStatus']} "
            f"| approval={rec['approvalStatus']} | preview={rec['previewPath']}"
        )
        if rec["qcErrors"]:
            print(f"      QC Errors: {'; '.join(rec['qcErrors'])}")
    return 0


def cmd_approve(args: argparse.Namespace) -> int:
    backlog = load_backlog(BACKLOG_PATH)
    item = next((it for it in backlog["items"] if it["id"] == args.id), None)
    category = item.get("category", "") if item else ""
    meta = approve_job(
        video_id=args.id,
        jobs_dir=JOBS_DIR,
        notes=args.notes,
        schedule_slot=args.schedule_date or "",
        force=args.force,
        category=category,
    )
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Approved '{args.id}' -> {meta.get('publishReadyPath')}")
    return 0


def cmd_reject(args: argparse.Namespace) -> int:
    meta = reject_job(video_id=args.id, jobs_dir=JOBS_DIR, notes=args.notes)
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Rejected '{args.id}' -> status={meta['status']}")
    return 0


def cmd_request_revision(args: argparse.Namespace) -> int:
    meta = request_revision(video_id=args.id, jobs_dir=JOBS_DIR, notes=args.notes)
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Revision requested for '{args.id}' -> {meta['approval']['notes']}")
    return 0


def cmd_package(args: argparse.Namespace) -> int:
    backlog = sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    by_id = {it["id"]: it for it in backlog["items"]}

    targets: list[str] = []
    if args.id:
        targets = [args.id]
    elif args.approved:
        for meta_path in sorted(glob.glob(os.path.join(JOBS_DIR, "*", "metadata.json"))):
            meta = load_metadata(meta_path)
            if meta.get("status") == "approved":
                targets.append(meta["videoId"])
    else:
        print("Specify --approved or --id <video-id>", file=sys.stderr)
        return 1

    if not targets:
        print("No approved jobs found ready for packaging.")
        return 0

    for vid in targets:
        item = by_id.get(vid, {})
        pkg = package_approved_job(
            video_id=vid,
            jobs_dir=JOBS_DIR,
            publishing_dir=DEFAULT_PUBLISHING_DIR,
            suggested_date=args.date,
            content_category=item.get("category", ""),
        )
        print(f"Packaged '{vid}' -> {os.path.dirname(pkg['finalMp4'])}")

    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    return 0


def cmd_mark_published(args: argparse.Namespace) -> int:
    meta = mark_published(
        video_id=args.id,
        jobs_dir=JOBS_DIR,
        published_at=args.date,
        youtube_url=args.url,
    )
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
        import_untracked_scripts=False,
    )
    print(f"Marked '{args.id}' as published at {meta.get('publishedAt')}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    sync_backlog_with_workspace(
        scripts_dir=SCRIPTS_DIR,
        jobs_dir=JOBS_DIR,
        out_dir=OUT_DIR,
        backlog_path=BACKLOG_PATH,
    )
    report = generate_weekly_report(
        week_arg=args.week or "current",
        backlog_path=BACKLOG_PATH,
        config_path=SCHEDULE_CONFIG_PATH,
        plans_dir=PLANS_DIR,
        jobs_dir=JOBS_DIR,
        reports_dir=REPORTS_DIR,
    )
    print(f"Weekly Report ({report['week']}) exported:")
    print(f"  JSON:     {report['jsonReportPath']}")
    print(f"  Markdown: {report['markdownReportPath']}")
    print("Metrics:", json.dumps(report["metrics"]))
    return 0


def cmd_add_item(args: argparse.Namespace) -> int:
    item = add_backlog_item(
        {
            "id": args.id,
            "topic": args.topic,
            "category": args.category,
            "objective": args.objective,
            "hook": args.hook or args.topic,
            "scriptRef": args.script_ref or "",
            "template": args.template,
            "targetWeek": args.week or "current",
            "scheduledDay": args.day or "",
            "priority": args.priority,
            "status": args.status,
        },
        backlog_path=BACKLOG_PATH,
    )
    print(f"Added backlog item '{item['id']}' ({item['status']})")
    return 0


def cmd_update_item(args: argparse.Namespace) -> int:
    updates = {
        "topic": args.topic,
        "category": args.category,
        "hook": args.hook,
        "scriptRef": args.script_ref,
        "template": args.template,
        "targetWeek": args.week,
        "scheduledDay": args.day,
        "priority": args.priority,
        "status": args.status,
        "notes": args.notes,
    }
    item = update_backlog_item(args.id, updates, backlog_path=BACKLOG_PATH)
    print(f"Updated backlog item '{item['id']}' -> status={item['status']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Taskeen AIOps Production Operations & Batch Manager"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show backlog and production status")
    p_status.add_argument("--week", type=str, default=None)
    p_status.set_defaults(func=cmd_status)

    p_plan = sub.add_parser("plan", help="Generate or inspect weekly 3-Shorts plan")
    p_plan.add_argument("--week", type=str, default="current")
    p_plan.add_argument("--rollover-from", type=str, default=None)
    p_plan.add_argument("--assign-day", type=str, default=None)
    p_plan.add_argument("--id", type=str, default=None)
    p_plan.add_argument("--topic", type=str, default=None)
    p_plan.set_defaults(func=cmd_plan)

    p_val = sub.add_parser("validate", help="Validate scripts and all referenced assets")
    p_val.add_argument("--week", type=str, default=None)
    p_val.add_argument("--id", type=str, default=None)
    p_val.set_defaults(func=cmd_validate)

    p_ren = sub.add_parser("render", help="Batch render shorts for a week or specific item")
    p_ren.add_argument("--week", type=str, default="current")
    p_ren.add_argument("--id", type=str, default=None)
    p_ren.add_argument("--force", action="store_true")
    p_ren.add_argument("--no-music", action="store_true")
    p_ren.add_argument("--strict-assets", action="store_true")
    p_ren.add_argument("--concurrency", type=int, default=2)
    p_ren.add_argument("--retries", type=int, default=1)
    p_ren.add_argument("--storyboard", action="store_true")
    p_ren.add_argument("--storyboard-port", type=int, default=8765)
    p_ren.add_argument("--no-browser", action="store_true")
    p_ren.add_argument("--storyboard-prepare-only", action="store_true")
    p_ren.set_defaults(func=cmd_render)

    p_qc = sub.add_parser("quality-check", help="Run FFprobe & metadata QC across rendered jobs")
    p_qc.add_argument("--week", type=str, default=None)
    p_qc.add_argument("--id", type=str, default=None)
    p_qc.set_defaults(func=cmd_quality_check)

    p_app_list = sub.add_parser("approval-list", help="List rendered jobs and approval/QC statuses")
    p_app_list.add_argument("--json", action="store_true")
    p_app_list.set_defaults(func=cmd_approval_list)

    p_app = sub.add_parser("approve", help="Explicitly approve a QC-passed video")
    p_app.add_argument("id", type=str)
    p_app.add_argument("--notes", type=str, default="")
    p_app.add_argument("--schedule-date", type=str, default="")
    p_app.add_argument("--force", action="store_true")
    p_app.set_defaults(func=cmd_approve)

    p_rej = sub.add_parser("reject", help="Reject a video with feedback notes")
    p_rej.add_argument("id", type=str)
    p_rej.add_argument("--notes", type=str, default="")
    p_rej.set_defaults(func=cmd_reject)

    p_rev = sub.add_parser("request-revision", help="Request revisions on a rendered video")
    p_rev.add_argument("id", type=str)
    p_rev.add_argument("--notes", type=str, default="")
    p_rev.set_defaults(func=cmd_request_revision)

    p_pkg = sub.add_parser("package", help="Create YouTube Studio handoff packages in publishing/ready/")
    p_pkg.add_argument("--approved", action="store_true")
    p_pkg.add_argument("--id", type=str, default=None)
    p_pkg.add_argument("--date", type=str, default=None)
    p_pkg.set_defaults(func=cmd_package)

    p_pub = sub.add_parser("mark-published", help="Record manual YouTube Studio publication details")
    p_pub.add_argument("id", type=str)
    p_pub.add_argument("--date", type=str, default=None)
    p_pub.add_argument("--url", type=str, default=None)
    p_pub.set_defaults(func=cmd_mark_published)

    p_rep = sub.add_parser("report", help="Export weekly Markdown and JSON production report")
    p_rep.add_argument("--week", type=str, default="current")
    p_rep.set_defaults(func=cmd_report)

    p_add = sub.add_parser("add-item", help="Add a new item to the production backlog")
    p_add.add_argument("--id", required=True)
    p_add.add_argument("--topic", required=True)
    p_add.add_argument("--category", required=True)
    p_add.add_argument("--objective", default="Build authority with practical AI systems")
    p_add.add_argument("--hook", default=None)
    p_add.add_argument("--script-ref", default="")
    p_add.add_argument("--template", default="code_tutorial", choices=["workflow_demo", "ai_explainer", "code_tutorial"])
    p_add.add_argument("--week", default="current")
    p_add.add_argument("--day", default="")
    p_add.add_argument("--priority", default="medium", choices=["high", "medium", "low"])
    p_add.add_argument("--status", default="idea")
    p_add.set_defaults(func=cmd_add_item)

    p_upd = sub.add_parser("update-item", help="Update an existing backlog item")
    p_upd.add_argument("id", type=str)
    p_upd.add_argument("--topic", default=None)
    p_upd.add_argument("--category", default=None)
    p_upd.add_argument("--hook", default=None)
    p_upd.add_argument("--script-ref", default=None)
    p_upd.add_argument("--template", default=None)
    p_upd.add_argument("--week", default=None)
    p_upd.add_argument("--day", default=None)
    p_upd.add_argument("--priority", default=None)
    p_upd.add_argument("--status", default=None)
    p_upd.add_argument("--notes", default=None)
    p_upd.set_defaults(func=cmd_update_item)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
