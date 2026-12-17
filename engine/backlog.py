"""JSON-based content production backlog manager for Taskeen AIOps."""

from datetime import datetime, timezone
import glob
import json
import os
import re
from typing import Any

from .schema import is_scene_based_script

BACKLOG_PATH = os.path.join("production", "backlog.json")

BACKLOG_STATUSES = (
    "idea",
    "planned",
    "scripting",
    "assets_pending",
    "assets_ready",
    "rendering",
    "rendered",
    "quality_check_passed",
    "quality_check_failed",
    "awaiting_approval",
    "approved",
    "rejected",
    "packaged",
    "published",
)

VALID_PRIORITIES = ("high", "medium", "low")
VALID_TEMPLATES = ("workflow_demo", "ai_explainer", "code_tutorial")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def current_iso_week(dt: datetime | None = None) -> str:
    now = dt or datetime.now(timezone.utc)
    iso_year, iso_week, _ = now.isocalendar()
    return f"{iso_year}-W{iso_week:02d}"


def resolve_week_label(week_arg: str | None) -> str:
    if not week_arg or week_arg.strip().lower() == "current":
        return current_iso_week()
    cleaned = week_arg.strip().upper()
    if not re.match(r"^\d{4}-W\d{2}$", cleaned):
        raise ValueError(f"Invalid ISO week format '{week_arg}'. Expected YYYY-Www (e.g. 2026-W50) or 'current'.")
    return cleaned


def _atomic_write_json(path: str, payload: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def load_backlog(backlog_path: str = BACKLOG_PATH) -> dict[str, Any]:
    """Load backlog JSON safely, initializing an empty backlog if absent."""
    if not os.path.isfile(backlog_path):
        return {
            "schemaVersion": 1,
            "channelName": "Taskeen AIOps",
            "channelHandle": "@taskeen_aiops",
            "updatedAt": utc_now_iso(),
            "items": [],
        }
    with open(backlog_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError(f"Corrupt backlog format in {backlog_path}")
    return data


def save_backlog(backlog: dict[str, Any], backlog_path: str = BACKLOG_PATH) -> None:
    backlog["updatedAt"] = utc_now_iso()
    _atomic_write_json(backlog_path, backlog)


def validate_backlog_item(item: dict[str, Any]) -> None:
    """Validate required fields and allowed values on a backlog item."""
    for key in ("id", "topic", "category", "status"):
        val = item.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Backlog item missing required non-empty field '{key}'")

    if item["status"] not in BACKLOG_STATUSES:
        raise ValueError(
            f"Invalid backlog status '{item['status']}' for '{item['id']}'. Allowed: {BACKLOG_STATUSES}"
        )

    priority = item.get("priority", "medium")
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Invalid priority '{priority}' for '{item['id']}'")

    template = item.get("template", "code_tutorial")
    if template not in VALID_TEMPLATES:
        raise ValueError(f"Invalid template '{template}' for '{item['id']}'")


def add_backlog_item(
    item_data: dict[str, Any],
    backlog_path: str = BACKLOG_PATH,
) -> dict[str, Any]:
    """Add a new item while enforcing unique content IDs and schema validation."""
    backlog = load_backlog(backlog_path)
    item_id = str(item_data.get("id", "")).strip()
    if any(existing["id"] == item_id for existing in backlog["items"]):
        raise ValueError(f"Duplicate content ID '{item_id}' already exists in backlog")

    now = utc_now_iso()
    item: dict[str, Any] = {
        "id": item_id,
        "topic": str(item_data.get("topic", "")).strip(),
        "category": str(item_data.get("category", "")).strip(),
        "objective": str(item_data.get("objective", "Build authority with practical AI demo")).strip(),
        "hook": str(item_data.get("hook", "")).strip(),
        "scriptRef": str(item_data.get("scriptRef", "")).strip(),
        "template": item_data.get("template", "code_tutorial"),
        "targetWeek": resolve_week_label(item_data.get("targetWeek")),
        "scheduledDay": item_data.get("scheduledDay", ""),
        "priority": item_data.get("priority", "medium"),
        "status": item_data.get("status", "idea"),
        "createdAt": item_data.get("createdAt", now),
        "updatedAt": now,
        "notes": item_data.get("notes", ""),
    }
    validate_backlog_item(item)
    backlog["items"].append(item)
    save_backlog(backlog, backlog_path)
    return item


def update_backlog_item(
    item_id: str,
    updates: dict[str, Any],
    backlog_path: str = BACKLOG_PATH,
) -> dict[str, Any]:
    """Safely update an existing backlog item and persist atomically."""
    backlog = load_backlog(backlog_path)
    for item in backlog["items"]:
        if item["id"] == item_id:
            for k, v in updates.items():
                if k in {"id", "createdAt"}:
                    continue
                if k == "targetWeek" and v is not None:
                    item[k] = resolve_week_label(str(v))
                elif v is not None:
                    item[k] = v
            item["updatedAt"] = utc_now_iso()
            validate_backlog_item(item)
            save_backlog(backlog, backlog_path)
            return item
    raise KeyError(f"Backlog item '{item_id}' not found")


def get_backlog_item(item_id: str, backlog_path: str = BACKLOG_PATH) -> dict[str, Any] | None:
    backlog = load_backlog(backlog_path)
    return next((it for it in backlog["items"] if it["id"] == item_id), None)


def _infer_category_and_template(script_data: dict[str, Any], script_path: str) -> tuple[str, str]:
    lower_blob = (
        script_path
        + " "
        + str(script_data.get("hookTitle", ""))
        + " "
        + str(script_data.get("narration", ""))
    ).lower()

    if "n8n" in lower_blob or "webhook" in lower_blob or "mcp" in lower_blob:
        category = "n8n and Workflow Automation"
        default_tpl = "workflow_demo"
    elif "agent" in lower_blob or "llm" in lower_blob or "ai" in lower_blob:
        category = "AI Systems and Agents"
        default_tpl = "ai_explainer"
    else:
        category = "Python and Technical Tutorials"
        default_tpl = "code_tutorial"

    template = script_data.get("template") or default_tpl
    if template not in VALID_TEMPLATES:
        template = default_tpl
    return category, template


def _map_job_status_to_backlog(job_meta: dict[str, Any], out_exists: bool) -> str:
    raw_status = str(job_meta.get("status") or "")
    if raw_status == "published":
        return "published"
    if raw_status == "packaged" or job_meta.get("packagePath"):
        return "packaged"
    if raw_status in {
        "approved",
        "rejected",
        "awaiting_approval",
        "quality_check_passed",
        "rendering",
        "rendered",
        "assets_ready",
    }:
        return raw_status
    if raw_status in {"failed", "quality_check_failed"}:
        return "quality_check_failed"
    return "rendered" if out_exists else "scripting"


def sync_backlog_with_workspace(
    scripts_dir: str = "scripts",
    jobs_dir: str = "jobs",
    out_dir: str = "out",
    backlog_path: str = BACKLOG_PATH,
    import_untracked_scripts: bool = True,
) -> dict[str, Any]:
    """Synchronize backlog item statuses with job metadata and optionally import scripts/*.json."""
    backlog = load_backlog(backlog_path)
    by_id: dict[str, dict[str, Any]] = {it["id"]: it for it in backlog["items"]}
    now = utc_now_iso()
    default_week = current_iso_week()

    if import_untracked_scripts and os.path.isdir(scripts_dir):
        for script_path in sorted(glob.glob(os.path.join(scripts_dir, "*.json"))):
            video_id = os.path.splitext(os.path.basename(script_path))[0]
            if video_id in by_id:
                continue
            try:
                with open(script_path, "r", encoding="utf-8-sig") as f:
                    data = json.load(f)
            except Exception:
                continue

            category, template = _infer_category_and_template(data, script_path)
            hook = str(data.get("hookTitle") or video_id)
            meta_path = os.path.join(jobs_dir, video_id, "metadata.json")
            out_path = os.path.join(out_dir, f"{video_id}.mp4")
            out_exists = os.path.isfile(out_path) and os.path.getsize(out_path) > 0

            status = "rendered" if out_exists else "scripting"
            if os.path.isfile(meta_path):
                try:
                    with open(meta_path, "r", encoding="utf-8-sig") as mf:
                        status = _map_job_status_to_backlog(json.load(mf), out_exists)
                except Exception:
                    pass

            item = {
                "id": video_id,
                "topic": hook,
                "category": category,
                "objective": "Demonstrate practical AI/automation expertise",
                "hook": hook,
                "scriptRef": script_path.replace("\\", "/"),
                "template": template,
                "targetWeek": default_week,
                "scheduledDay": "",
                "priority": "medium",
                "status": status,
                "createdAt": now,
                "updatedAt": now,
                "notes": "Imported from existing scripts/"
                + (" (scene-based)" if is_scene_based_script(data) else " (legacy)"),
            }
            validate_backlog_item(item)
            backlog["items"].append(item)
            by_id[video_id] = item

    # Refresh statuses from jobs/<id>/metadata.json for all items
    for item in backlog["items"]:
        vid = item["id"]
        meta_path = os.path.join(jobs_dir, vid, "metadata.json")
        out_path = os.path.join(out_dir, f"{vid}.mp4")
        out_exists = os.path.isfile(out_path) and os.path.getsize(out_path) > 0
        if os.path.isfile(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8-sig") as mf:
                    job_meta = json.load(mf)
                new_status = _map_job_status_to_backlog(job_meta, out_exists)
                if new_status != item["status"]:
                    item["status"] = new_status
                    item["updatedAt"] = now
                if job_meta.get("publishedAt"):
                    item["publishedAt"] = job_meta["publishedAt"]
                if job_meta.get("youtubeUrl"):
                    item["youtubeUrl"] = job_meta["youtubeUrl"]
            except Exception:
                pass
        elif out_exists and item["status"] in {"idea", "planned", "scripting", "assets_pending", "assets_ready"}:
            item["status"] = "rendered"
            item["updatedAt"] = now

    save_backlog(backlog, backlog_path)
    return backlog
