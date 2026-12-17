"""Configurable weekly 3-Shorts production planner for Taskeen AIOps."""

from datetime import date, datetime, timedelta, timezone
import json
import os
from typing import Any

from .backlog import (
    BACKLOG_PATH,
    _atomic_write_json,
    add_backlog_item,
    load_backlog,
    resolve_week_label,
    save_backlog,
    utc_now_iso,
)

SCHEDULE_CONFIG_PATH = os.path.join("production", "schedule_config.json")
PLANS_DIR = os.path.join("production", "plans")

DEFAULT_SCHEDULE_CONFIG: dict[str, Any] = {
    "weeklyTarget": 3,
    "autoPublish": False,
    "slots": [
        {
            "day": "Monday",
            "weekdayIndex": 0,
            "category": "AI Systems and Agents",
            "defaultTemplate": "ai_explainer",
            "publishTime": "14:00",
            "recommendedDuration": {
                "mode": "extended",
                "minimumDurationSeconds": 45,
                "targetDurationSeconds": 55,
                "maximumDurationSeconds": 60,
            },
        },
        {
            "day": "Wednesday",
            "weekdayIndex": 2,
            "category": "n8n and Workflow Automation",
            "defaultTemplate": "workflow_demo",
            "publishTime": "14:00",
            "recommendedDuration": {
                "mode": "extended",
                "minimumDurationSeconds": 45,
                "targetDurationSeconds": 55,
                "maximumDurationSeconds": 60,
            },
        },
        {
            "day": "Friday",
            "weekdayIndex": 4,
            "category": "Python and Technical Tutorials",
            "defaultTemplate": "code_tutorial",
            "publishTime": "14:00",
            "recommendedDuration": {
                "mode": "standard",
                "minimumDurationSeconds": 30,
                "targetDurationSeconds": 45,
                "maximumDurationSeconds": 60,
            },
        },
    ],
}

COMPLETED_STATUSES = {"approved", "packaged", "published"}
IN_PROGRESS_EXCLUDED = {"published", "packaged", "approved"}


def _default_recommended_duration(day: str) -> dict[str, Any]:
    for s in DEFAULT_SCHEDULE_CONFIG["slots"]:
        if s["day"].lower() == day.lower():
            return dict(s["recommendedDuration"])
    return {
        "mode": "extended",
        "minimumDurationSeconds": 45,
        "targetDurationSeconds": 55,
        "maximumDurationSeconds": 60,
    }


def load_schedule_config(config_path: str = SCHEDULE_CONFIG_PATH) -> dict[str, Any]:
    if not os.path.isfile(config_path):
        _atomic_write_json(config_path, DEFAULT_SCHEDULE_CONFIG)
        return dict(DEFAULT_SCHEDULE_CONFIG)
    with open(config_path, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)
    for slot in cfg.get("slots", []):
        if "recommendedDuration" not in slot:
            slot["recommendedDuration"] = _default_recommended_duration(slot.get("day", ""))
    return cfg


def _date_for_iso_week_day(week_str: str, weekday_index: int) -> str:
    year_s, week_s = week_str.split("-W", 1)
    monday = date.fromisocalendar(int(year_s), int(week_s), 1)
    target = monday + timedelta(days=weekday_index)
    return target.isoformat()


def plan_file_path(week_str: str, plans_dir: str = PLANS_DIR) -> str:
    return os.path.join(plans_dir, f"{week_str}.json")


def generate_weekly_plan(
    week_arg: str | None = "current",
    backlog_path: str = BACKLOG_PATH,
    config_path: str = SCHEDULE_CONFIG_PATH,
    plans_dir: str = PLANS_DIR,
    auto_assign_from_backlog: bool = True,
) -> dict[str, Any]:
    """Generate or refresh the 3-Shorts weekly plan, tracking missing & delayed jobs."""
    week_str = resolve_week_label(week_arg)
    cfg = load_schedule_config(config_path)
    backlog = load_backlog(backlog_path)
    items = backlog["items"]
    now = utc_now_iso()

    existing_plan_path = plan_file_path(week_str, plans_dir)
    existing_slots: dict[str, str] = {}
    if os.path.isfile(existing_plan_path):
        try:
            with open(existing_plan_path, "r", encoding="utf-8-sig") as pf:
                old_plan = json.load(pf)
            for s in old_plan.get("slots", []):
                if s.get("contentId"):
                    existing_slots[s["day"]] = s["contentId"]
        except Exception:
            pass

    by_id = {it["id"]: it for it in items}
    used_ids: set[str] = set()
    planned_slots: list[dict[str, Any]] = []

    for slot_cfg in cfg.get("slots", []):
        day = slot_cfg["day"]
        category = slot_cfg["category"]
        assigned: dict[str, Any] | None = None

        # 1. Preserve explicit slot assignment if valid and still targeting this week
        prev_id = existing_slots.get(day)
        if prev_id and prev_id in by_id and prev_id not in used_ids:
            if by_id[prev_id].get("targetWeek") == week_str:
                assigned = by_id[prev_id]

        # 2. Match backlog items already targeted to this week and day
        if assigned is None:
            for it in items:
                if (
                    it["id"] not in used_ids
                    and it.get("targetWeek") == week_str
                    and it.get("scheduledDay") == day
                ):
                    assigned = it
                    break

        # 3. Auto-assign matching category items targeted to this week or unassigned
        if assigned is None and auto_assign_from_backlog:
            priority_rank = {"high": 0, "medium": 1, "low": 2}
            candidates = [
                it
                for it in items
                if it["id"] not in used_ids
                and it.get("status") != "published"
                and (
                    it.get("targetWeek") == week_str
                    or not it.get("targetWeek")
                )
            ]
            # Prefer exact category match first, then any open item for that week
            candidates.sort(
                key=lambda it: (
                    0 if it.get("category") == category else 1,
                    0 if it.get("targetWeek") == week_str else 1,
                    priority_rank.get(it.get("priority", "medium"), 1),
                    it.get("createdAt", ""),
                )
            )
            if candidates:
                assigned = candidates[0]

        slot_date = _date_for_iso_week_day(week_str, int(slot_cfg.get("weekdayIndex", 0)))
        rec_duration = slot_cfg.get("recommendedDuration") or _default_recommended_duration(day)
        if assigned is not None:
            used_ids.add(assigned["id"])
            assigned["targetWeek"] = week_str
            assigned["scheduledDay"] = day
            assigned["updatedAt"] = now

            planned_slots.append(
                {
                    "day": day,
                    "date": slot_date,
                    "publishTime": slot_cfg.get("publishTime", "14:00"),
                    "slotCategory": category,
                    "defaultTemplate": slot_cfg.get("defaultTemplate", "code_tutorial"),
                    "recommendedDuration": rec_duration,
                    "contentId": assigned["id"],
                    "topic": assigned["topic"],
                    "scriptRef": assigned.get("scriptRef", ""),
                    "template": assigned.get("template", slot_cfg.get("defaultTemplate", "code_tutorial")),
                    "status": assigned["status"],
                    "missing": False,
                }
            )
        else:
            planned_slots.append(
                {
                    "day": day,
                    "date": slot_date,
                    "publishTime": slot_cfg.get("publishTime", "14:00"),
                    "slotCategory": category,
                    "defaultTemplate": slot_cfg.get("defaultTemplate", "code_tutorial"),
                    "recommendedDuration": rec_duration,
                    "contentId": None,
                    "topic": None,
                    "scriptRef": None,
                    "template": slot_cfg.get("defaultTemplate", "code_tutorial"),
                    "status": "missing",
                    "missing": True,
                }
            )

    save_backlog(backlog, backlog_path)

    today_str = datetime.now(timezone.utc).date().isoformat()
    missing_slots = [s for s in planned_slots if s["missing"]]
    completed_slots = [s for s in planned_slots if s["status"] in COMPLETED_STATUSES]

    # Detect delayed jobs: past targetWeek (< week_str) and not yet approved/packaged/published,
    # OR scheduled slot date already passed in current week without completion.
    delayed_jobs: list[dict[str, Any]] = []
    for it in items:
        t_week = it.get("targetWeek") or ""
        if t_week and t_week < week_str and it["status"] not in COMPLETED_STATUSES:
            delayed_jobs.append(
                {
                    "id": it["id"],
                    "topic": it["topic"],
                    "targetWeek": t_week,
                    "status": it["status"],
                    "reason": f"Overdue from {t_week}",
                }
            )
    for slot in planned_slots:
        if not slot["missing"] and slot["date"] < today_str and slot["status"] not in COMPLETED_STATUSES:
            delayed_jobs.append(
                {
                    "id": slot["contentId"],
                    "topic": slot["topic"],
                    "targetWeek": week_str,
                    "status": slot["status"],
                    "reason": f"Slot {slot['day']} ({slot['date']}) passed without approval",
                }
            )

    plan = {
        "week": week_str,
        "generatedAt": now,
        "weeklyTarget": int(cfg.get("weeklyTarget", 3)),
        "autoPublish": False,
        "slots": planned_slots,
        "summary": {
            "assignedCount": len(planned_slots) - len(missing_slots),
            "missingSlotsCount": len(missing_slots),
            "completedCount": len(completed_slots),
            "delayedCount": len(delayed_jobs),
        },
        "delayedJobs": delayed_jobs,
    }
    _atomic_write_json(existing_plan_path, plan)
    return plan


def rollover_unfinished_jobs(
    from_week_arg: str,
    to_week_arg: str = "current",
    backlog_path: str = BACKLOG_PATH,
    config_path: str = SCHEDULE_CONFIG_PATH,
    plans_dir: str = PLANS_DIR,
) -> dict[str, Any]:
    """Roll unfinished items from an earlier week into a target week."""
    from_week = resolve_week_label(from_week_arg)
    to_week = resolve_week_label(to_week_arg)
    if from_week == to_week:
        raise ValueError("from_week and to_week must be different")

    backlog = load_backlog(backlog_path)
    now = utc_now_iso()
    rolled_ids: list[str] = []

    for it in backlog["items"]:
        if it.get("targetWeek") == from_week and it.get("status") not in COMPLETED_STATUSES:
            it["targetWeek"] = to_week
            it["scheduledDay"] = ""
            it["updatedAt"] = now
            note_prefix = (it.get("notes") or "").strip()
            tag = f"Rolled over from {from_week}"
            it["notes"] = f"{note_prefix}; {tag}".strip("; ")
            rolled_ids.append(it["id"])

    save_backlog(backlog, backlog_path)
    updated_plan = generate_weekly_plan(
        week_arg=to_week,
        backlog_path=backlog_path,
        config_path=config_path,
        plans_dir=plans_dir,
    )
    return {
        "fromWeek": from_week,
        "toWeek": to_week,
        "rolledOverIds": rolled_ids,
        "plan": updated_plan,
    }


def assign_topic_to_slot(
    week_arg: str,
    day: str,
    content_id: str,
    topic: str | None = None,
    backlog_path: str = BACKLOG_PATH,
    config_path: str = SCHEDULE_CONFIG_PATH,
    plans_dir: str = PLANS_DIR,
) -> dict[str, Any]:
    """Manually assign or change a backlog item for a weekly slot."""
    week_str = resolve_week_label(week_arg)
    cfg = load_schedule_config(config_path)
    slot_cfg = next((s for s in cfg.get("slots", []) if s["day"].lower() == day.lower()), None)
    if not slot_cfg:
        raise ValueError(f"Unknown schedule day '{day}'. Configured: {[s['day'] for s in cfg.get('slots', [])]}")

    backlog = load_backlog(backlog_path)
    now = utc_now_iso()
    target = next((it for it in backlog["items"] if it["id"] == content_id), None)

    if target is None:
        if not topic:
            raise ValueError(f"Content ID '{content_id}' not in backlog; pass topic to create it.")
        add_backlog_item(
            {
                "id": content_id,
                "topic": topic,
                "category": slot_cfg["category"],
                "template": slot_cfg["defaultTemplate"],
                "targetWeek": week_str,
                "scheduledDay": slot_cfg["day"],
                "status": "planned",
            },
            backlog_path=backlog_path,
        )
    else:
        # Clear previous item occupying the same week/day slot
        for it in backlog["items"]:
            if (
                it["id"] != content_id
                and it.get("targetWeek") == week_str
                and it.get("scheduledDay") == slot_cfg["day"]
            ):
                it["scheduledDay"] = ""
                it["updatedAt"] = now

        if topic:
            target["topic"] = topic
        target["targetWeek"] = week_str
        target["scheduledDay"] = slot_cfg["day"]
        if target["status"] == "idea":
            target["status"] = "planned"
        target["updatedAt"] = now
        save_backlog(backlog, backlog_path)

    return generate_weekly_plan(
        week_arg=week_str,
        backlog_path=backlog_path,
        config_path=config_path,
        plans_dir=plans_dir,
    )
