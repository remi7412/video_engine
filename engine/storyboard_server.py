"""Local-only HTTP server and review persistence for Phase C storyboard inspection.

Binds exclusively to ``127.0.0.1`` using Python's standard library, serves the
vanilla storyboard review UI and validated ``jobs/<job_id>/previews/*`` images,
and persists pre-render review feedback in ``jobs/<job_id>/storyboard_review.json``.

This module never modifies ``metadata["approval"]``, never calls post-render
approval/packaging functions, and never triggers Remotion rendering.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
import re
import secrets
import sys
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from .storyboard_preview import (
    DEFAULT_FPS,
    _inspect_image_file,
    load_preview_manifest,
)

REVIEW_SCHEMA_VERSION = 1
LOCAL_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_REQUEST_BODY_BYTES = 64 * 1024
MAX_COMMENT_LENGTH = 4000
SOCKET_TIMEOUT_SECONDS = 10
CSRF_HEADER_NAME = "X-Storyboard-CSRF"

ALLOWED_FETCH_SITES = frozenset({"same-origin"})
UI_CSP_POLICY = (
    "default-src 'none'; "
    "script-src 'unsafe-inline'; "
    "style-src 'unsafe-inline'; "
    "img-src 'self'; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'none'; "
    "form-action 'none'"
)
API_CSP_POLICY = "default-src 'none'; frame-ancestors 'none'"

VALID_SCENE_VERDICTS = frozenset({"pending", "accepted", "changes_requested"})
VALID_REVIEW_DECISIONS = frozenset({"awaiting_review", "revision_requested", "approved"})

_SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_SAFE_PREVIEW_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,180}\.(png|jpe?g|webp)$", re.IGNORECASE)

DEFAULT_UI_PATH = os.path.join(os.path.dirname(__file__), "assets", "storyboard_ui.html")


class StoryboardServerError(ValueError):
    """Base error for storyboard review validation, corruption, or security checks."""

    def __init__(self, message: str, *, status_code: int = 400, code: str = "bad_request") -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_json(path: str, payload: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def validate_safe_identifier(value: str, kind: str = "identifier") -> str:
    """Validate a job ID or scene ID against strict path-safe characters."""
    if not isinstance(value, str) or not value:
        raise StoryboardServerError(f"Missing {kind}", status_code=400, code=f"invalid_{kind}")
    if "\x00" in value or "/" in value or "\\" in value or ".." in value:
        raise StoryboardServerError(
            f"Unsafe {kind}: '{value}'", status_code=400, code=f"invalid_{kind}"
        )
    if not _SAFE_ID_RE.match(value):
        raise StoryboardServerError(
            f"Invalid {kind} format: '{value}'", status_code=400, code=f"invalid_{kind}"
        )
    return value


def resolve_job_directory(job_id: str, jobs_dir: str = "jobs") -> str:
    """Resolve and confine a job directory strictly inside ``jobs_dir``."""
    safe_id = validate_safe_identifier(job_id, kind="job_id")
    real_root = os.path.realpath(jobs_dir)
    real_job = os.path.realpath(os.path.join(real_root, safe_id))
    if os.path.commonpath([real_root, real_job]) != real_root or real_job == real_root:
        raise StoryboardServerError(
            f"Job path outside allowed directory: '{safe_id}'",
            status_code=403,
            code="forbidden_path",
        )
    if not os.path.isdir(real_job):
        raise StoryboardServerError(
            f"Job not found: '{safe_id}'", status_code=404, code="job_not_found"
        )
    return real_job


def _compute_review_decision(scenes: list[dict[str, Any]]) -> str:
    if any(s.get("verdict") == "changes_requested" for s in scenes):
        return "revision_requested"
    return "awaiting_review"


def compute_review_progress(scenes: list[dict[str, Any]]) -> dict[str, int]:
    """Count total, accepted, changes_requested, and pending scenes."""
    accepted = sum(1 for s in scenes if s.get("verdict") == "accepted")
    changes_requested = sum(1 for s in scenes if s.get("verdict") == "changes_requested")
    pending = len(scenes) - accepted - changes_requested
    return {
        "totalScenes": len(scenes),
        "accepted": accepted,
        "changesRequested": changes_requested,
        "awaitingReview": pending,
    }


def _build_initial_review(
    manifest: dict[str, Any],
    manifest_hash: str,
    *,
    review_round: int = 1,
    prior_scenes: dict[str, dict[str, Any]] | None = None,
    created_at: str | None = None,
) -> dict[str, Any]:
    now = _utc_now_iso()
    prior_map = prior_scenes or {}
    scenes: list[dict[str, Any]] = []
    for rec in manifest.get("scenes") or []:
        sid = str(rec["sceneId"])
        prev = prior_map.get(sid) or {}
        scenes.append(
            {
                "sceneId": sid,
                "sceneIndex": int(rec["sceneIndex"]),
                "verdict": "pending",
                "comment": str(prev.get("comment") or ""),
                "updatedAt": None,
            }
        )
    return {
        "schemaVersion": REVIEW_SCHEMA_VERSION,
        "videoId": str(manifest["videoId"]),
        "scriptPath": manifest.get("scriptPath"),
        "previewManifestHash": manifest_hash,
        "reviewRound": review_round,
        "decision": "awaiting_review",
        "createdAt": created_at or now,
        "updatedAt": now,
        "scenes": scenes,
        "approval": None,
    }


def _validate_review_structure(
    raw: Any,
    *,
    expected_video_id: str,
    manifest_scenes: list[dict[str, Any]],
    check_scene_ids: bool = True,
) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise StoryboardServerError(
            "Corrupt storyboard_review.json: expected JSON object",
            status_code=409,
            code="corrupt_review",
        )
    if raw.get("schemaVersion") != REVIEW_SCHEMA_VERSION:
        raise StoryboardServerError(
            f"Unsupported review schemaVersion: {raw.get('schemaVersion')}",
            status_code=409,
            code="corrupt_review",
        )
    if raw.get("videoId") != expected_video_id:
        raise StoryboardServerError(
            f"Review videoId mismatch: expected '{expected_video_id}', got '{raw.get('videoId')}'",
            status_code=409,
            code="corrupt_review",
        )
    decision = raw.get("decision")
    if decision not in VALID_REVIEW_DECISIONS:
        raise StoryboardServerError(
            f"Invalid review decision: '{decision}'",
            status_code=409,
            code="corrupt_review",
        )
    if not isinstance(raw.get("previewManifestHash"), str) or not raw["previewManifestHash"]:
        raise StoryboardServerError(
            "Missing previewManifestHash in storyboard_review.json",
            status_code=409,
            code="corrupt_review",
        )
    scenes = raw.get("scenes")
    if not isinstance(scenes, list):
        raise StoryboardServerError(
            "Corrupt storyboard_review.json: 'scenes' must be a list",
            status_code=409,
            code="corrupt_review",
        )

    expected_ids = [str(s["sceneId"]) for s in manifest_scenes]
    seen_ids: list[str] = []
    for entry in scenes:
        if not isinstance(entry, dict):
            raise StoryboardServerError(
                "Corrupt storyboard_review.json: scene entry must be an object",
                status_code=409,
                code="corrupt_review",
            )
        sid = entry.get("sceneId")
        verdict = entry.get("verdict")
        if not isinstance(sid, str) or verdict not in VALID_SCENE_VERDICTS:
            raise StoryboardServerError(
                f"Corrupt scene verdict entry in storyboard_review.json: {entry!r}",
                status_code=409,
                code="corrupt_review",
            )
        if not isinstance(entry.get("comment", ""), str):
            raise StoryboardServerError(
                f"Corrupt scene comment in storyboard_review.json for '{sid}'",
                status_code=409,
                code="corrupt_review",
            )
        seen_ids.append(sid)

    if check_scene_ids and seen_ids != expected_ids:
        raise StoryboardServerError(
            "Review scenes do not match preview manifest scenes",
            status_code=409,
            code="corrupt_review",
        )

    if decision == "approved":
        approval = raw.get("approval")
        if (
            not isinstance(approval, dict)
            or not approval.get("approvedAt")
            or approval.get("approvedManifestHash") != raw.get("previewManifestHash")
            or not all(s.get("verdict") == "accepted" for s in scenes)
        ):
            raise StoryboardServerError(
                "Corrupt approved state in storyboard_review.json",
                status_code=409,
                code="corrupt_review",
            )

    return deepcopy(raw)


def _resolve_registered_preview_entry(
    raw_preview: Any,
    job_dir: str,
    job_id: str,
) -> tuple[str, str]:
    """Validate a manifest previewPath and confine it strictly to ``jobs/<job_id>/previews/``."""
    if not isinstance(raw_preview, str) or not raw_preview.strip():
        raise StoryboardServerError(
            "Missing previewPath in manifest",
            status_code=409,
            code="corrupt_manifest",
        )
    if "\x00" in raw_preview:
        raise StoryboardServerError(
            "Invalid NUL byte in previewPath",
            status_code=409,
            code="corrupt_manifest",
        )

    norm = raw_preview.strip().replace("\\", "/")
    parts = [p for p in norm.split("/") if p not in {"", "."}]
    if ".." in parts or not parts:
        raise StoryboardServerError(
            f"Unsafe previewPath in manifest: '{raw_preview}'",
            status_code=409,
            code="corrupt_manifest",
        )

    filename = parts[-1]
    if not _SAFE_PREVIEW_FILENAME_RE.match(filename):
        raise StoryboardServerError(
            f"Invalid preview filename in manifest: '{filename}'",
            status_code=409,
            code="corrupt_manifest",
        )

    real_previews_dir = os.path.realpath(os.path.join(job_dir, "previews"))
    real_target = os.path.realpath(os.path.join(real_previews_dir, filename))
    if os.path.commonpath([real_previews_dir, real_target]) != real_previews_dir:
        raise StoryboardServerError(
            "Manifest previewPath resolves outside previews directory",
            status_code=403,
            code="forbidden_path",
        )

    if os.path.isabs(raw_preview):
        if os.path.realpath(raw_preview) != real_target:
            raise StoryboardServerError(
                f"Absolute previewPath outside job previews directory: '{raw_preview}'",
                status_code=403,
                code="forbidden_path",
            )
    else:
        valid_rel = parts == ["previews", filename] or (
            len(parts) >= 3 and parts[-2] == "previews" and parts[-3] == job_id
        )
        if not valid_rel:
            raise StoryboardServerError(
                f"Relative previewPath outside job previews directory: '{raw_preview}'",
                status_code=403,
                code="forbidden_path",
            )

    return filename, real_target


def verify_manifest_and_previews(
    job_dir: str,
    job_id: str,
) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Load preview_manifest.json and verify every scene preview image on disk."""
    manifest_path = os.path.join(job_dir, "preview_manifest.json")
    try:
        manifest = load_preview_manifest(manifest_path)
    except FileNotFoundError as exc:
        raise StoryboardServerError(
            str(exc), status_code=404, code="manifest_not_found"
        ) from exc
    except Exception as exc:
        raise StoryboardServerError(
            f"Corrupt preview_manifest.json: {exc}",
            status_code=409,
            code="corrupt_manifest",
        ) from exc

    if manifest.get("videoId") != job_id:
        raise StoryboardServerError(
            f"Manifest videoId mismatch: expected '{job_id}', got '{manifest.get('videoId')}'",
            status_code=409,
            code="corrupt_manifest",
        )

    manifest_hash = _sha256_file(manifest_path)
    dims = manifest.get("previewDimensions") or {}
    expected_w = int(dims.get("width") or 540)
    expected_h = int(dims.get("height") or 960)
    expected_fmt = str(dims.get("imageFormat") or "png")

    missing_or_corrupt: list[dict[str, Any]] = []
    for rec in manifest.get("scenes") or []:
        sid = str(rec.get("sceneId") or "")
        try:
            _, candidate = _resolve_registered_preview_entry(
                rec.get("previewPath"), job_dir, job_id
            )
        except StoryboardServerError as exc:
            missing_or_corrupt.append({"sceneId": sid, "error": str(exc)})
            continue

        ok, size, _, _, sha, err = _inspect_image_file(
            candidate, expected_fmt, expected_w, expected_h
        )
        if not ok:
            missing_or_corrupt.append({"sceneId": sid, "error": err})
            continue
        if rec.get("sha256") and rec["sha256"] != sha:
            missing_or_corrupt.append(
                {"sceneId": sid, "error": f"Preview SHA-256 mismatch for '{sid}'"}
            )
        elif rec.get("fileSizeBytes") and int(rec["fileSizeBytes"]) != size:
            missing_or_corrupt.append(
                {"sceneId": sid, "error": f"Preview size mismatch for '{sid}'"}
            )

    manifest_ok = manifest.get("status") == "generated" and not manifest.get("errors")
    integrity = {
        "valid": manifest_ok and len(missing_or_corrupt) == 0,
        "manifestStatus": manifest.get("status"),
        "missingOrCorruptScenes": missing_or_corrupt,
    }
    return manifest, manifest_hash, integrity


def load_or_sync_review(
    job_id: str,
    *,
    jobs_dir: str = "jobs",
) -> tuple[dict[str, Any], dict[str, Any], str, dict[str, Any], str | None]:
    """Load or initialize ``storyboard_review.json``, invalidating approval on manifest change."""
    job_dir = resolve_job_directory(job_id, jobs_dir=jobs_dir)
    manifest, manifest_hash, integrity = verify_manifest_and_previews(job_dir, job_id)
    review_path = os.path.join(job_dir, "storyboard_review.json")
    manifest_scenes = manifest.get("scenes") or []

    if not os.path.isfile(review_path):
        review = _build_initial_review(manifest, manifest_hash)
        _atomic_write_json(review_path, review)
        return review, manifest, manifest_hash, integrity, None

    try:
        with open(review_path, "r", encoding="utf-8-sig") as rf:
            raw = json.load(rf)
    except Exception as exc:
        raise StoryboardServerError(
            f"Corrupt storyboard_review.json: {exc}",
            status_code=409,
            code="corrupt_review",
        ) from exc

    validated = _validate_review_structure(
        raw,
        expected_video_id=job_id,
        manifest_scenes=manifest_scenes,
        check_scene_ids=False,
    )

    if validated.get("previewManifestHash") != manifest_hash:
        prior_by_id = {
            str(entry["sceneId"]): entry
            for entry in validated["scenes"]
            if isinstance(entry.get("sceneId"), str)
        }
        next_round = int(validated.get("reviewRound") or 1) + 1
        created_at = (
            validated.get("createdAt")
            if isinstance(validated.get("createdAt"), str)
            else None
        )
        review = _build_initial_review(
            manifest,
            manifest_hash,
            review_round=next_round,
            prior_scenes=prior_by_id,
            created_at=created_at,
        )
        _atomic_write_json(review_path, review)
        return review, manifest, manifest_hash, integrity, "manifest_hash_changed"

    review = _validate_review_structure(
        validated,
        expected_video_id=job_id,
        manifest_scenes=manifest_scenes,
        check_scene_ids=True,
    )
    return review, manifest, manifest_hash, integrity, None


def _compute_approval_gate(
    review: dict[str, Any],
    integrity: dict[str, Any],
) -> tuple[bool, str | None]:
    if not integrity["valid"]:
        issues = integrity.get("missingOrCorruptScenes") or []
        if issues:
            return False, f"Preview image missing or corrupt: {issues[0]['error']}"
        return False, f"Preview manifest is not ready (status={integrity.get('manifestStatus')})"

    scenes = review.get("scenes") or []
    if not scenes:
        return False, "No scenes available to approve"
    if any(s.get("verdict") == "changes_requested" for s in scenes):
        return False, "One or more scenes have requested changes"
    if any(s.get("verdict") != "accepted" for s in scenes):
        return False, "All scenes must be accepted before approving the storyboard"
    return True, None


def _read_props_context(job_dir: str) -> dict[str, Any]:
    props_path = os.path.join(job_dir, "props.json")
    if not os.path.isfile(props_path):
        return {}
    try:
        with open(props_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _derive_scene_title(prop_scene: dict[str, Any], scene_id: str) -> str:
    explainer = prop_scene.get("explainer") if isinstance(prop_scene.get("explainer"), dict) else {}
    for candidate in (
        prop_scene.get("title"),
        prop_scene.get("badge"),
        explainer.get("headline"),
        explainer.get("kicker"),
    ):
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return scene_id


def build_job_review_payload(
    job_id: str,
    *,
    jobs_dir: str = "jobs",
) -> dict[str, Any]:
    """Assemble full read-only storyboard manifest + props context + review state for the UI."""
    job_dir = resolve_job_directory(job_id, jobs_dir=jobs_dir)
    review, manifest, manifest_hash, integrity, invalidated_reason = load_or_sync_review(
        job_id, jobs_dir=jobs_dir
    )
    props = _read_props_context(job_dir)
    fps = int((manifest.get("compositionDimensions") or {}).get("fps") or DEFAULT_FPS)

    prop_scenes_by_id: dict[str, dict[str, Any]] = {}
    prop_scenes_list = props.get("scenes") if isinstance(props.get("scenes"), list) else []
    for idx, ps in enumerate(prop_scenes_list):
        if isinstance(ps, dict):
            sid = str(ps.get("id") or f"scene-{idx + 1}")
            prop_scenes_by_id[sid] = ps

    all_captions = props.get("captions") if isinstance(props.get("captions"), list) else []
    review_by_id = {str(s["sceneId"]): s for s in review["scenes"]}
    broken_by_id = {
        item["sceneId"]: item["error"] for item in integrity.get("missingOrCorruptScenes") or []
    }

    enriched_scenes: list[dict[str, Any]] = []
    for rec in manifest.get("scenes") or []:
        sid = str(rec["sceneId"])
        ps = prop_scenes_by_id.get(sid, {})
        start_f = int(rec["startFrame"])
        end_f = int(rec["endFrame"])
        duration_sec = round(max(1, end_f - start_f + 1) / max(1, fps), 2)
        scene_captions = [
            c
            for c in all_captions
            if isinstance(c, dict)
            and isinstance(c.get("endFrame"), int)
            and isinstance(c.get("startFrame"), int)
            and c["endFrame"] >= start_f
            and c["startFrame"] <= end_f
        ]
        caption_text = " ".join(str(c.get("word") or "") for c in scene_captions).strip()
        preview_filename = os.path.basename(str(rec.get("previewPath") or ""))
        rev = review_by_id[sid]
        enriched_scenes.append(
            {
                "sceneId": sid,
                "sceneIndex": int(rec["sceneIndex"]),
                "sceneType": rec.get("sceneType"),
                "title": _derive_scene_title(ps, sid),
                "badge": ps.get("badge") or "",
                "narration": ps.get("narrationSegment") or "",
                "captionText": caption_text,
                "captions": scene_captions,
                "startFrame": start_f,
                "endFrame": end_f,
                "selectedFrame": int(rec["selectedFrame"]),
                "durationSeconds": duration_sec,
                "previewUrl": f"/api/jobs/{job_id}/previews/{preview_filename}",
                "previewFilename": preview_filename,
                "previewWidth": rec.get("width", 540),
                "previewHeight": rec.get("height", 960),
                "previewValid": sid not in broken_by_id,
                "previewError": broken_by_id.get(sid),
                "verdict": rev["verdict"],
                "comment": rev["comment"],
                "updatedAt": rev["updatedAt"],
            }
        )

    can_approve, blocked_reason = _compute_approval_gate(review, integrity)
    return {
        "job": {
            "videoId": job_id,
            "hookTitle": props.get("hookTitle") or job_id,
            "channelName": props.get("channelName") or "Taskeen AIOps",
            "channelHandle": props.get("channelHandle") or "@taskeen_aiops",
            "scriptPath": manifest.get("scriptPath"),
            "fps": fps,
        },
        "manifest": {
            "schemaVersion": manifest.get("schemaVersion"),
            "compositionId": manifest.get("compositionId"),
            "previewManifestHash": manifest_hash,
            "cacheKey": manifest.get("cacheKey"),
            "generatedAt": manifest.get("generatedAt"),
            "status": manifest.get("status"),
            "sceneCount": manifest.get("sceneCount"),
            "previewDimensions": manifest.get("previewDimensions"),
        },
        "previewIntegrity": integrity,
        "review": review,
        "progress": compute_review_progress(review["scenes"]),
        "canApprove": can_approve,
        "approveBlockedReason": blocked_reason,
        "invalidatedReason": invalidated_reason,
        "scenes": enriched_scenes,
    }


def save_scene_feedback(
    job_id: str,
    scene_id: str,
    *,
    verdict: str,
    comment: str = "",
    jobs_dir: str = "jobs",
) -> dict[str, Any]:
    """Validate and atomically save verdict + comment for one scene."""
    validate_safe_identifier(scene_id, kind="scene_id")
    if verdict not in VALID_SCENE_VERDICTS:
        raise StoryboardServerError(
            f"Invalid verdict '{verdict}'. Allowed: {sorted(VALID_SCENE_VERDICTS)}",
            status_code=400,
            code="invalid_verdict",
        )
    if not isinstance(comment, str):
        raise StoryboardServerError(
            "Comment must be a string", status_code=400, code="invalid_comment"
        )
    cleaned_comment = comment.strip()
    if len(cleaned_comment) > MAX_COMMENT_LENGTH:
        raise StoryboardServerError(
            f"Comment exceeds {MAX_COMMENT_LENGTH} characters",
            status_code=400,
            code="comment_too_long",
        )

    job_dir = resolve_job_directory(job_id, jobs_dir=jobs_dir)
    review, _, _, integrity, _ = load_or_sync_review(job_id, jobs_dir=jobs_dir)
    target = next((s for s in review["scenes"] if s["sceneId"] == scene_id), None)
    if target is None:
        raise StoryboardServerError(
            f"Scene '{scene_id}' not found in job '{job_id}'",
            status_code=404,
            code="scene_not_found",
        )

    now = _utc_now_iso()
    target["verdict"] = verdict
    target["comment"] = cleaned_comment
    target["updatedAt"] = now

    review["decision"] = _compute_decision_from_scenes(review["scenes"])
    review["approval"] = None
    review["updatedAt"] = now

    review_path = os.path.join(job_dir, "storyboard_review.json")
    _atomic_write_json(review_path, review)

    can_approve, blocked_reason = _compute_approval_gate(review, integrity)
    return {
        "review": review,
        "progress": compute_review_progress(review["scenes"]),
        "canApprove": can_approve,
        "approveBlockedReason": blocked_reason,
    }


def _compute_decision_from_scenes(scenes: list[dict[str, Any]]) -> str:
    return _compute_review_decision(scenes)


def approve_storyboard_review(
    job_id: str,
    *,
    approved_by: str = "local user",
    expected_manifest_hash: str | None = None,
    jobs_dir: str = "jobs",
) -> dict[str, Any]:
    """Explicitly approve a storyboard only after all scenes are accepted and previews verified."""
    if not isinstance(approved_by, str) or not approved_by.strip():
        raise StoryboardServerError(
            "Field 'approvedBy' must be a non-empty string",
            status_code=400,
            code="invalid_approved_by",
        )
    if not isinstance(expected_manifest_hash, str) or not expected_manifest_hash.strip():
        raise StoryboardServerError(
            "Field 'manifestHash' is required for storyboard approval",
            status_code=400,
            code="missing_manifest_hash",
        )

    job_dir = resolve_job_directory(job_id, jobs_dir=jobs_dir)
    review, _, manifest_hash, integrity, invalidated_reason = load_or_sync_review(
        job_id, jobs_dir=jobs_dir
    )

    if invalidated_reason == "manifest_hash_changed":
        raise StoryboardServerError(
            "Preview manifest changed since previous review; scenes reset for re-review",
            status_code=409,
            code="manifest_changed",
        )
    if expected_manifest_hash.strip() != manifest_hash:
        raise StoryboardServerError(
            "Preview manifest hash mismatch; refresh storyboard before approving",
            status_code=409,
            code="manifest_hash_mismatch",
        )

    can_approve, blocked_reason = _compute_approval_gate(review, integrity)
    if not can_approve:
        raise StoryboardServerError(
            blocked_reason or "Storyboard cannot be approved",
            status_code=409,
            code="approval_blocked",
        )

    actor = approved_by.strip()[:120]
    now = _utc_now_iso()
    review["decision"] = "approved"
    review["updatedAt"] = now
    review["approval"] = {
        "approvedAt": now,
        "approvedBy": actor,
        "approvedManifestHash": manifest_hash,
    }

    review_path = os.path.join(job_dir, "storyboard_review.json")
    _atomic_write_json(review_path, review)
    return {
        "review": review,
        "progress": compute_review_progress(review["scenes"]),
        "canApprove": True,
        "approveBlockedReason": None,
    }


def resolve_preview_image_path(
    job_id: str,
    filename: str,
    *,
    jobs_dir: str = "jobs",
) -> str:
    """Resolve a preview image path strictly inside ``jobs/<job_id>/previews/`` and manifest."""
    if not isinstance(filename, str) or not _SAFE_PREVIEW_FILENAME_RE.match(filename):
        raise StoryboardServerError(
            f"Invalid preview filename: '{filename}'",
            status_code=400,
            code="invalid_filename",
        )
    if "/" in filename or "\\" in filename or ".." in filename or "\x00" in filename:
        raise StoryboardServerError(
            f"Unsafe preview filename: '{filename}'",
            status_code=400,
            code="invalid_filename",
        )

    job_dir = resolve_job_directory(job_id, jobs_dir=jobs_dir)
    manifest, _, _ = verify_manifest_and_previews(job_dir, job_id)

    allowed_targets: dict[str, str] = {}
    for rec in manifest.get("scenes") or []:
        if rec.get("previewPath"):
            reg_name, reg_path = _resolve_registered_preview_entry(
                rec.get("previewPath"), job_dir, job_id
            )
            allowed_targets[reg_name] = reg_path
        for frame_rec in rec.get("frames") or []:
            if isinstance(frame_rec, dict) and frame_rec.get("previewPath"):
                reg_name, reg_path = _resolve_registered_preview_entry(
                    frame_rec.get("previewPath"), job_dir, job_id
                )
                allowed_targets[reg_name] = reg_path

    if filename not in allowed_targets:
        raise StoryboardServerError(
            f"Preview image '{filename}' is not registered in manifest for '{job_id}'",
            status_code=404,
            code="preview_not_found",
        )

    real_target = allowed_targets[filename]
    if not os.path.isfile(real_target):
        raise StoryboardServerError(
            f"Preview image missing on disk: '{filename}'",
            status_code=404,
            code="preview_missing",
        )
    return real_target


class StoryboardHTTPServer(ThreadingHTTPServer):
    """Localhost-bound HTTP server carrying workspace configuration and CSRF secret."""

    allow_reuse_address = os.name != "nt"
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        RequestHandlerClass: type[BaseHTTPRequestHandler],
        *,
        jobs_dir: str = "jobs",
        default_job_id: str = "",
        ui_html_path: str = DEFAULT_UI_PATH,
    ) -> None:
        host, port = server_address
        if host != LOCAL_HOST:
            raise ValueError(
                f"Storyboard server must bind exclusively to {LOCAL_HOST} (got '{host}')"
            )
        if isinstance(port, bool) or not isinstance(port, int) or not (0 <= port <= 65535):
            raise ValueError(f"Invalid port {port!r}: expected integer in 0..65535")

        self.jobs_dir = jobs_dir
        self.default_job_id = default_job_id
        self.ui_html_path = ui_html_path
        self.csrf_token = secrets.token_urlsafe(32)
        super().__init__(server_address, RequestHandlerClass)

        actual_port = int(self.server_address[1])
        allowed_hosts = {f"127.0.0.1:{actual_port}", f"localhost:{actual_port}"}
        allowed_origins = {
            f"http://127.0.0.1:{actual_port}",
            f"http://localhost:{actual_port}",
        }
        if actual_port == 80:
            allowed_hosts.update({"127.0.0.1", "localhost"})
            allowed_origins.update({"http://127.0.0.1", "http://localhost"})
        self.allowed_hosts = frozenset(allowed_hosts)
        self.allowed_origins = frozenset(allowed_origins)


class StoryboardRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler for the local storyboard review UI and JSON/image endpoints."""

    server: StoryboardHTTPServer
    timeout = SOCKET_TIMEOUT_SECONDS

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_security_headers(self, *, is_html: bool = False) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            UI_CSP_POLICY if is_html else API_CSP_POLICY,
        )

    def _validate_host(self) -> None:
        raw_host = self.headers.get("Host")
        host = raw_host.strip().lower() if isinstance(raw_host, str) else ""
        if host not in self.server.allowed_hosts:
            raise StoryboardServerError(
                "Forbidden Host header",
                status_code=403,
                code="invalid_host",
            )

    def _validate_post_security(self) -> None:
        fetch_site = self.headers.get("Sec-Fetch-Site")
        if fetch_site is not None:
            normalized_site = fetch_site.strip().lower()
            if normalized_site not in ALLOWED_FETCH_SITES:
                raise StoryboardServerError(
                    f"Forbidden Sec-Fetch-Site: '{fetch_site}'",
                    status_code=403,
                    code="forbidden_fetch_site",
                )

        raw_origin = self.headers.get("Origin")
        origin = raw_origin.strip().lower() if isinstance(raw_origin, str) else ""
        if not origin or origin not in self.server.allowed_origins:
            raise StoryboardServerError(
                "Missing or disallowed Origin header",
                status_code=403,
                code="invalid_origin",
            )

        csrf_header = self.headers.get(CSRF_HEADER_NAME)
        if not isinstance(csrf_header, str) or not secrets.compare_digest(
            csrf_header.strip(), self.server.csrf_token
        ):
            raise StoryboardServerError(
                f"Missing or invalid {CSRF_HEADER_NAME} header",
                status_code=403,
                code="invalid_csrf_token",
            )

    def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._send_security_headers(is_html=False)
        self.end_headers()
        self.wfile.write(body)

    def _send_error_json(self, exc: StoryboardServerError) -> None:
        self._send_json(
            exc.status_code,
            {"error": str(exc), "code": exc.code, "approved": False},
        )

    def _read_json_body(self) -> dict[str, Any]:
        if self.headers.get("Transfer-Encoding") is not None:
            raise StoryboardServerError(
                "Unsupported Transfer-Encoding header",
                status_code=400,
                code="unsupported_transfer_encoding",
            )

        raw_ct = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if raw_ct != "application/json":
            raise StoryboardServerError(
                "Content-Type must be application/json",
                status_code=415,
                code="unsupported_media_type",
            )

        raw_len = self.headers.get("Content-Length")
        if raw_len is None:
            raise StoryboardServerError(
                "Content-Length header is required",
                status_code=411,
                code="length_required",
            )
        try:
            length = int(raw_len)
        except ValueError as exc:
            raise StoryboardServerError(
                "Invalid Content-Length header", status_code=400, code="bad_request"
            ) from exc
        if length < 0 or length > MAX_REQUEST_BODY_BYTES:
            raise StoryboardServerError(
                f"Request body too large (max {MAX_REQUEST_BODY_BYTES} bytes)",
                status_code=413,
                code="payload_too_large",
            )
        if length == 0:
            return {}
        try:
            raw_bytes = self.rfile.read(length)
        except TimeoutError as exc:
            raise StoryboardServerError(
                "Request body read timed out",
                status_code=408,
                code="request_timeout",
            ) from exc
        if len(raw_bytes) != length:
            raise StoryboardServerError(
                "Incomplete request body",
                status_code=400,
                code="incomplete_body",
            )
        try:
            parsed = json.loads(raw_bytes.decode("utf-8"))
        except Exception as exc:
            raise StoryboardServerError(
                f"Malformed JSON request body: {exc}",
                status_code=400,
                code="invalid_json",
            ) from exc
        if not isinstance(parsed, dict):
            raise StoryboardServerError(
                "Request JSON body must be an object",
                status_code=400,
                code="invalid_json",
            )
        return parsed

    def _serve_ui(self, query_job: str | None) -> None:
        if not os.path.isfile(self.server.ui_html_path):
            self._send_json(
                HTTPStatus.NOT_FOUND,
                {"error": "Storyboard UI template not found", "code": "ui_missing"},
            )
            return
        with open(self.server.ui_html_path, "r", encoding="utf-8") as f:
            html = f.read()

        initial_job = query_job or self.server.default_job_id
        if initial_job:
            try:
                validate_safe_identifier(initial_job, kind="job_id")
            except StoryboardServerError:
                initial_job = ""
        boot_json = json.dumps(
            {
                "defaultJobId": initial_job,
                "csrfToken": self.server.csrf_token,
            }
        )
        html = html.replace("__STORYBOARD_BOOT_CONFIG__", boot_json)
        data = html.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._send_security_headers(is_html=True)
        self.end_headers()
        self.wfile.write(data)

    def _serve_preview_image(self, job_id: str, filename: str) -> None:
        image_path = resolve_preview_image_path(
            job_id, filename, jobs_dir=self.server.jobs_dir
        )
        mime, _ = mimetypes.guess_type(image_path)
        content_type = mime or "application/octet-stream"
        with open(image_path, "rb") as f:
            data = f.read()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._send_security_headers(is_html=False)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        try:
            self._validate_host()
            parsed = urlparse(self.path)
            raw_path = parsed.path

            # Reject raw traversal segments before segment splitting
            decoded_check = unquote(raw_path)
            if (
                "\\" in decoded_check
                or "\x00" in decoded_check
                or "/../" in decoded_check
                or decoded_check.endswith("/..")
            ):
                raise StoryboardServerError(
                    "Path traversal is forbidden",
                    status_code=403,
                    code="forbidden_path",
                )

            if raw_path in {"/", "/index.html"}:
                qs = parse_qs(parsed.query)
                job_param = (qs.get("job") or [""])[0].strip() or None
                self._serve_ui(job_param)
                return

            if raw_path == "/api/health":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "host": LOCAL_HOST,
                        "defaultJobId": self.server.default_job_id,
                    },
                )
                return

            parts = [unquote(seg) for seg in raw_path.strip("/").split("/") if seg]
            if len(parts) == 3 and parts[0] == "api" and parts[1] == "jobs":
                payload = build_job_review_payload(
                    parts[2], jobs_dir=self.server.jobs_dir
                )
                self._send_json(HTTPStatus.OK, payload)
                return

            if (
                len(parts) == 5
                and parts[0] == "api"
                and parts[1] == "jobs"
                and parts[3] == "previews"
            ):
                self._serve_preview_image(parts[2], parts[4])
                return

            self._send_json(
                HTTPStatus.NOT_FOUND,
                {"error": "Endpoint not found", "code": "not_found"},
            )
        except StoryboardServerError as exc:
            self._send_error_json(exc)

    def do_POST(self) -> None:  # noqa: N802
        try:
            self._validate_host()
            self._validate_post_security()
            parsed = urlparse(self.path)
            decoded_check = unquote(parsed.path)
            if (
                "\\" in decoded_check
                or "\x00" in decoded_check
                or "/../" in decoded_check
                or decoded_check.endswith("/..")
            ):
                raise StoryboardServerError(
                    "Path traversal is forbidden",
                    status_code=403,
                    code="forbidden_path",
                )

            parts = [unquote(seg) for seg in parsed.path.strip("/").split("/") if seg]
            body = self._read_json_body()

            if (
                len(parts) == 6
                and parts[0] == "api"
                and parts[1] == "jobs"
                and parts[3] == "scenes"
                and parts[5] == "review"
            ):
                verdict = body.get("verdict")
                comment = body.get("comment", "")
                if not isinstance(verdict, str):
                    raise StoryboardServerError(
                        "Field 'verdict' must be a string",
                        status_code=400,
                        code="invalid_verdict",
                    )
                res = save_scene_feedback(
                    parts[2],
                    parts[4],
                    verdict=verdict,
                    comment=comment,
                    jobs_dir=self.server.jobs_dir,
                )
                self._send_json(HTTPStatus.OK, res)
                return

            if (
                len(parts) == 4
                and parts[0] == "api"
                and parts[1] == "jobs"
                and parts[3] == "approve"
            ):
                approved_by = body.get("approvedBy", "local user")
                if not isinstance(approved_by, str) or not approved_by.strip():
                    raise StoryboardServerError(
                        "Field 'approvedBy' must be a non-empty string",
                        status_code=400,
                        code="invalid_approved_by",
                    )
                expected_hash = body.get("manifestHash")
                if not isinstance(expected_hash, str) or not expected_hash.strip():
                    raise StoryboardServerError(
                        "Field 'manifestHash' is required and must be a non-empty string",
                        status_code=400,
                        code="missing_manifest_hash",
                    )
                res = approve_storyboard_review(
                    parts[2],
                    approved_by=approved_by,
                    expected_manifest_hash=expected_hash,
                    jobs_dir=self.server.jobs_dir,
                )
                self._send_json(HTTPStatus.OK, res)
                return

            self._send_json(
                HTTPStatus.NOT_FOUND,
                {"error": "Endpoint not found", "code": "not_found"},
            )
        except StoryboardServerError as exc:
            self._send_error_json(exc)


def create_storyboard_server(
    *,
    port: int = DEFAULT_PORT,
    jobs_dir: str = "jobs",
    default_job_id: str = "",
    ui_html_path: str = DEFAULT_UI_PATH,
    host: str = LOCAL_HOST,
) -> StoryboardHTTPServer:
    """Create a localhost-only ``ThreadingHTTPServer`` for storyboard review."""
    if host != LOCAL_HOST:
        raise ValueError(f"Only {LOCAL_HOST} binding is permitted (got '{host}')")
    if default_job_id:
        validate_safe_identifier(default_job_id, kind="job_id")
    return StoryboardHTTPServer(
        (LOCAL_HOST, int(port)),
        StoryboardRequestHandler,
        jobs_dir=jobs_dir,
        default_job_id=default_job_id,
        ui_html_path=ui_html_path,
    )


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Localhost-only Storyboard Review UI Server (127.0.0.1)"
    )
    parser.add_argument(
        "--job-id",
        default="08_freehand_phaseb_preview_20261214",
        help="Default prepared job ID to open in the UI",
    )
    parser.add_argument("--jobs-dir", default="jobs", help="Jobs directory (default: jobs)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Local port (default: 8765)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if not (0 <= args.port <= 65535):
        print(
            f"Invalid port {args.port}: must be between 0 and 65535",
            file=sys.stderr,
        )
        return 1

    try:
        server = create_storyboard_server(
            port=args.port,
            jobs_dir=args.jobs_dir,
            default_job_id=args.job_id,
        )
    except OSError as exc:
        print(
            f"Failed to bind storyboard server on {LOCAL_HOST}:{args.port}: {exc}",
            file=sys.stderr,
        )
        return 1
    except ValueError as exc:
        print(f"Invalid server configuration: {exc}", file=sys.stderr)
        return 1

    actual_port = server.server_address[1]
    url = f"http://{LOCAL_HOST}:{actual_port}/?job={args.job_id}"
    print(f"Taskeen AIOps Storyboard Review running at {url} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
