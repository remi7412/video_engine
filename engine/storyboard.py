"""Pre-render storyboard state definition and minimal Phase A transition helpers.

Storyboard state is strictly isolated from post-render QC and approval states
(``APPROVAL_STATUSES`` in ``engine.approval`` and ``BACKLOG_STATUSES`` in
``engine.backlog``) and is stored exclusively under ``metadata["storyboard"]``.
"""

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

from .approval import load_metadata, save_metadata

STORYBOARD_STATUSES: tuple[str, ...] = (
    "not_started",
    "storyboard_preparing",
    "storyboard_ready",
    "storyboard_approved",
    "changes_requested",
)

STORYBOARD_STATUS_SET: frozenset[str] = frozenset(STORYBOARD_STATUSES)

STORYBOARD_TRANSITIONS: dict[str, frozenset[str]] = {
    "not_started": frozenset({"storyboard_preparing", "storyboard_ready"}),
    "storyboard_preparing": frozenset(
        {"storyboard_ready", "changes_requested", "not_started"}
    ),
    "storyboard_ready": frozenset(
        {
            "storyboard_preparing",
            "storyboard_ready",
            "storyboard_approved",
            "changes_requested",
        }
    ),
    "storyboard_approved": frozenset(
        {
            "storyboard_preparing",
            "storyboard_ready",
            "storyboard_approved",
            "changes_requested",
        }
    ),
    "changes_requested": frozenset(
        {"storyboard_preparing", "storyboard_ready", "changes_requested"}
    ),
}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_storyboard_state() -> dict[str, Any]:
    """Return a fresh default storyboard state payload without mutating job metadata."""
    return {
        "status": "not_started",
        "updatedAt": None,
        "preparedAt": None,
        "reviewedAt": None,
        "propsPath": None,
        "notes": "",
        "revision": 0,
    }


def get_storyboard_state(meta: dict[str, Any]) -> dict[str, Any]:
    """Read and validate the pre-render storyboard state from job metadata."""
    raw = meta.get("storyboard")
    if raw is None:
        return default_storyboard_state()
    if not isinstance(raw, dict):
        raise ValueError("Invalid 'storyboard' record in metadata: expected object")

    status = raw.get("status", "not_started")
    if status not in STORYBOARD_STATUS_SET:
        raise ValueError(
            f"Invalid storyboard status '{status}'. Allowed: {STORYBOARD_STATUSES}"
        )

    state = default_storyboard_state()
    state.update(deepcopy(raw))
    state["status"] = status
    return state


def validate_storyboard_transition(current_status: str, target_status: str) -> None:
    """Validate that transitioning between two storyboard statuses is permitted."""
    if current_status not in STORYBOARD_STATUS_SET:
        raise ValueError(
            f"Invalid current storyboard status '{current_status}'. Allowed: {STORYBOARD_STATUSES}"
        )
    if target_status not in STORYBOARD_STATUS_SET:
        raise ValueError(
            f"Invalid target storyboard status '{target_status}'. Allowed: {STORYBOARD_STATUSES}"
        )
    allowed = STORYBOARD_TRANSITIONS.get(current_status, frozenset())
    if target_status not in allowed:
        raise ValueError(
            f"Disallowed storyboard transition: '{current_status}' -> '{target_status}'"
        )


def apply_storyboard_transition(
    meta: dict[str, Any],
    target_status: str,
    *,
    notes: str | None = None,
    props_path: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Return a new metadata dict with the storyboard state transitioned safely.

    Existing post-render metadata fields (``status``, ``approval``,
    ``qualityControl``, ``publishReadyPath``, ``packagePath``, ``publishedAt``)
    are preserved untouched.
    """
    current_state = get_storyboard_state(meta)
    validate_storyboard_transition(current_state["status"], target_status)

    ts = timestamp or _utc_now_iso()
    next_state = dict(current_state)
    next_state["status"] = target_status
    next_state["updatedAt"] = ts

    if props_path is not None:
        next_state["propsPath"] = props_path
    if notes is not None:
        next_state["notes"] = str(notes)

    if target_status == "storyboard_ready":
        next_state["preparedAt"] = ts
        next_state["revision"] = int(current_state.get("revision") or 0) + 1
    elif target_status in {"storyboard_approved", "changes_requested"}:
        next_state["reviewedAt"] = ts

    updated_meta = deepcopy(meta)
    updated_meta["storyboard"] = next_state
    return updated_meta


def transition_storyboard_state(
    metadata_path: str,
    target_status: str,
    *,
    notes: str | None = None,
    props_path: str | None = None,
) -> dict[str, Any]:
    """Load metadata.json, apply a validated storyboard transition, and save atomically."""
    meta = load_metadata(metadata_path)
    updated_meta = apply_storyboard_transition(
        meta,
        target_status,
        notes=notes,
        props_path=props_path,
    )
    save_metadata(metadata_path, updated_meta)
    return updated_meta
