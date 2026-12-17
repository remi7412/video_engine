"""Lightweight JSON-based manual approval and hardened YouTube Studio handoff packaging."""

from datetime import datetime, timezone
import json
import os
import re
import shutil
from typing import Any

APPROVAL_STATUSES = {
    "draft",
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
}

DEFAULT_PUBLISHING_DIR = os.path.join("publishing", "ready")


def load_metadata(metadata_path: str) -> dict[str, Any]:
    if not os.path.isfile(metadata_path):
        raise FileNotFoundError(f"Job metadata not found: {metadata_path}")
    with open(metadata_path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def save_metadata(metadata_path: str, payload: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(metadata_path) or ".", exist_ok=True)
    tmp = f"{metadata_path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    os.replace(tmp, metadata_path)


def _derive_description_and_hashtags(
    props: dict[str, Any],
    category: str = "",
) -> tuple[str, list[str]]:
    hook = str(props.get("hookTitle") or "").strip()
    channel_name = str(props.get("channelName") or "Taskeen AIOps").strip()
    handle = str(props.get("channelHandle") or "@taskeen_aiops").strip()
    tagline = str(props.get("channelTagline") or "BUILD AI SYSTEMS THAT WORK").strip()

    hashtags = ["#Shorts", "#TaskeenAIOps", "#AI", "#AIAutomation"]
    blob = (hook + " " + category).lower()
    if "n8n" in blob:
        hashtags.append("#n8n")
    if "python" in blob:
        hashtags.append("#Python")
    if "agent" in blob or "mcp" in blob:
        hashtags.append("#AIAgents")
    if "llm" in blob:
        hashtags.append("#LLM")

    seen: set[str] = set()
    unique_tags = []
    for tag in hashtags:
        if tag.lower() not in seen:
            seen.add(tag.lower())
            unique_tags.append(tag)

    description = (
        f"{hook}\n\n"
        f"{channel_name} ({handle}) — {tagline}\n\n"
        f"{' '.join(unique_tags)}"
    )
    return description, unique_tags


def build_review_record(
    video_id: str,
    meta: dict[str, Any],
    props: dict[str, Any],
    category: str = "",
) -> dict[str, Any]:
    """Assemble full review metadata with explicit separation of QC and approval state."""
    qc = meta.get("qualityControl") or {}
    tech_qc = qc.get("technicalQc") or qc
    meta_comp = qc.get("metadataCompleteness") or {}
    approval = meta.get("approval") or {}
    description, hashtags = _derive_description_and_hashtags(props, category)
    return {
        "videoId": video_id,
        "previewPath": meta.get("outputPath") or os.path.join("jobs", video_id, "output.mp4"),
        "outputPath": meta.get("outPath") or os.path.join("out", f"{video_id}.mp4"),
        "videoTitle": props.get("hookTitle") or video_id,
        "description": meta.get("description") or description,
        "hashtags": meta.get("hashtags") or hashtags,
        "thumbnailPath": meta.get("thumbnailPath"),
        "qcStatus": tech_qc.get("status") or ("passed" if tech_qc.get("passed") else "unknown"),
        "metadataCompleteness": meta_comp.get("status") or "unknown",
        "qcErrors": tech_qc.get("errors") or [],
        "productionReadinessChecklist": meta.get("productionReadinessChecklist") or qc.get("productionReadinessChecklist"),
        "approvalStatus": approval.get("decision") or "pending",
        "approvalTimestamp": approval.get("reviewedAt"),
        "notes": approval.get("notes") or "",
    }


def approve_job(
    video_id: str,
    jobs_dir: str = "jobs",
    notes: str = "",
    schedule_slot: str = "",
    force: bool = False,
    category: str = "",
) -> dict[str, Any]:
    """Mark a QC-passed job as explicitly approved and write publish_ready.json."""
    job_dir = os.path.join(jobs_dir, video_id)
    metadata_path = os.path.join(job_dir, "metadata.json")
    props_path = os.path.join(job_dir, "props.json")
    meta = load_metadata(metadata_path)

    qc = meta.get("qualityControl") or {}
    tech_qc = qc.get("technicalQc") or qc
    qc_passed = bool(tech_qc.get("passed")) and tech_qc.get("status") != "failed"
    current_status = meta.get("status")

    if not qc_passed:
        raise RuntimeError(
            f"Cannot approve '{video_id}': technical QC has not passed (status='{tech_qc.get('status')}', errors={tech_qc.get('errors')})."
        )
    if not force and current_status not in {
        "quality_check_passed",
        "awaiting_approval",
        "approved",
        "packaged",
    }:
        raise RuntimeError(
            f"Cannot approve '{video_id}': job status='{current_status}' is not ready for approval."
        )

    now = datetime.now(timezone.utc).isoformat()
    props: dict[str, Any] = {}
    if os.path.isfile(props_path):
        with open(props_path, "r", encoding="utf-8-sig") as pf:
            props = json.load(pf)

    description, hashtags = _derive_description_and_hashtags(props, category)
    meta["status"] = "approved"
    meta["description"] = meta.get("description") or description
    meta["hashtags"] = meta.get("hashtags") or hashtags
    meta["approval"] = {
        "decision": "approved",
        "reviewedAt": now,
        "notes": notes,
        "scheduledSlot": schedule_slot or None,
        "autoPublish": False,
    }
    if isinstance(meta.get("qualityControl"), dict):
        meta["qualityControl"]["approvalStatus"] = "approved"

    publish_ready = {
        "videoId": video_id,
        "approvedAt": now,
        "channelName": props.get("channelName", "Taskeen AIOps"),
        "channelHandle": props.get("channelHandle", "@taskeen_aiops"),
        "title": props.get("hookTitle", video_id),
        "description": meta["description"],
        "hashtags": meta["hashtags"],
        "previewPath": meta.get("outputPath"),
        "videoPath": meta.get("outPath") or meta.get("outputPath"),
        "thumbnailPath": meta.get("thumbnailPath"),
        "durationSeconds": meta.get("durationSeconds"),
        "template": props.get("template", "code_tutorial"),
        "qcStatus": tech_qc.get("status", "passed"),
        "scheduledSlot": schedule_slot or None,
        "privacyStatus": "private",
        "readyForUpload": True,
        "autoPublished": False,
        "notes": notes,
    }
    publish_ready_path = os.path.join(job_dir, "publish_ready.json")
    save_metadata(publish_ready_path, publish_ready)

    meta["publishReadyPath"] = publish_ready_path
    save_metadata(metadata_path, meta)
    return meta


def reject_job(
    video_id: str,
    jobs_dir: str = "jobs",
    notes: str = "",
) -> dict[str, Any]:
    """Mark a rendered job as rejected with reviewer feedback notes."""
    job_dir = os.path.join(jobs_dir, video_id)
    metadata_path = os.path.join(job_dir, "metadata.json")
    meta = load_metadata(metadata_path)

    now = datetime.now(timezone.utc).isoformat()
    meta["status"] = "rejected"
    meta["approval"] = {
        "decision": "rejected",
        "reviewedAt": now,
        "notes": notes or "Rejected during manual review",
        "autoPublish": False,
    }
    if isinstance(meta.get("qualityControl"), dict):
        meta["qualityControl"]["approvalStatus"] = "rejected"
    save_metadata(metadata_path, meta)
    return meta


def request_revision(
    video_id: str,
    jobs_dir: str = "jobs",
    notes: str = "",
) -> dict[str, Any]:
    """Request revisions on a reviewed video and record actionable feedback."""
    job_dir = os.path.join(jobs_dir, video_id)
    metadata_path = os.path.join(job_dir, "metadata.json")
    meta = load_metadata(metadata_path)

    now = datetime.now(timezone.utc).isoformat()
    meta["status"] = "rejected"
    meta["approval"] = {
        "decision": "revision_requested",
        "reviewedAt": now,
        "notes": notes or "Revision requested",
        "autoPublish": False,
    }
    if isinstance(meta.get("qualityControl"), dict):
        meta["qualityControl"]["approvalStatus"] = "revision_requested"
    save_metadata(metadata_path, meta)
    return meta


def package_approved_job(
    video_id: str,
    jobs_dir: str = "jobs",
    publishing_dir: str = DEFAULT_PUBLISHING_DIR,
    suggested_date: str | None = None,
    content_category: str = "",
) -> dict[str, Any]:
    """Create a YouTube Studio upload handoff package after independently verifying approval, QC, MP4, and manifest."""
    job_dir = os.path.join(jobs_dir, video_id)
    metadata_path = os.path.join(job_dir, "metadata.json")
    props_path = os.path.join(job_dir, "props.json")
    meta = load_metadata(metadata_path)

    # 1. Verify job identity matches
    if meta.get("videoId") and meta.get("videoId") != video_id:
        raise RuntimeError(
            f"Metadata videoId mismatch: expected '{video_id}', got '{meta.get('videoId')}'"
        )

    # 2. Independently verify explicit approval exists
    approval = meta.get("approval") or {}
    if (
        meta.get("status") not in {"approved", "packaged"}
        or approval.get("decision") != "approved"
        or not approval.get("reviewedAt")
    ):
        raise RuntimeError(
            f"Cannot package '{video_id}': explicit approval missing "
            f"(status='{meta.get('status')}', decision='{approval.get('decision')}')."
        )

    # 3. Independently verify QC has not failed
    qc = meta.get("qualityControl") or {}
    tech_qc = qc.get("technicalQc") or qc
    if not qc or tech_qc.get("status") == "failed" or not bool(tech_qc.get("passed")):
        raise RuntimeError(
            f"Cannot package '{video_id}': QC has failed or has not passed "
            f"(qcStatus='{tech_qc.get('status')}', errors={tech_qc.get('errors')})."
        )

    # 4. Verify source MP4 exists, is non-empty, and is readable
    mp4_src = meta.get("outPath") or meta.get("outputPath")
    if not mp4_src or not os.path.isfile(mp4_src):
        raise FileNotFoundError(f"Approved MP4 not found for packaging: {mp4_src}")
    src_size = os.path.getsize(mp4_src)
    if src_size <= 0:
        raise RuntimeError(f"Approved MP4 is empty (0 bytes): {mp4_src}")
    try:
        with open(mp4_src, "rb") as mf:
            mf.read(1)
    except OSError as exc:
        raise RuntimeError(f"Approved MP4 is unreadable ({exc}): {mp4_src}") from exc

    props: dict[str, Any] = {}
    if os.path.isfile(props_path):
        with open(props_path, "r", encoding="utf-8-sig") as pf:
            props = json.load(pf)

    # 5. Consistency check against publish_ready.json when present
    pub_ready_path = meta.get("publishReadyPath") or os.path.join(job_dir, "publish_ready.json")
    pub_ready: dict[str, Any] = {}
    if os.path.isfile(pub_ready_path):
        with open(pub_ready_path, "r", encoding="utf-8-sig") as prf:
            pub_ready = json.load(prf)
        if pub_ready.get("videoId") != video_id:
            raise RuntimeError(
                f"publish_ready.json mismatch for '{video_id}': got '{pub_ready.get('videoId')}'"
            )

    pkg_dir = os.path.join(publishing_dir, video_id)
    os.makedirs(pkg_dir, exist_ok=True)

    mp4_dst = os.path.join(pkg_dir, f"{video_id}.mp4")
    tmp_mp4 = f"{mp4_dst}.tmp"
    shutil.copy2(mp4_src, tmp_mp4)
    os.replace(tmp_mp4, mp4_dst)

    thumb_dst: str | None = None
    thumb_src = meta.get("thumbnailPath")
    if thumb_src and os.path.isfile(thumb_src):
        ext = os.path.splitext(thumb_src)[1].lower()
        thumb_dst = os.path.join(pkg_dir, f"thumbnail{ext}")
        shutil.copy2(thumb_src, thumb_dst)

    title = str(props.get("hookTitle") or pub_ready.get("title") or video_id)
    channel_name = str(props.get("channelName") or pub_ready.get("channelName") or "Taskeen AIOps")
    channel_handle = str(props.get("channelHandle") or pub_ready.get("channelHandle") or "@taskeen_aiops")
    description, hashtags = _derive_description_and_hashtags(props, content_category)
    description = meta.get("description") or pub_ready.get("description") or description
    hashtags = meta.get("hashtags") or pub_ready.get("hashtags") or hashtags
    publish_date = (
        suggested_date
        or approval.get("scheduledSlot")
        or pub_ready.get("scheduledSlot")
        or None
    )

    package_manifest = {
        "videoId": video_id,
        "packagedAt": datetime.now(timezone.utc).isoformat(),
        "manualUploadOnly": True,
        "autoPublished": False,
        "approvedAt": approval["reviewedAt"],
        "qcStatus": tech_qc.get("status", "passed"),
        "channelName": channel_name,
        "channelHandle": channel_handle,
        "finalMp4": mp4_dst.replace("\\", "/"),
        "fileSizeBytes": os.path.getsize(mp4_dst),
        "suggestedTitle": title[:100],
        "description": description,
        "hashtags": hashtags,
        "thumbnail": thumb_dst.replace("\\", "/") if thumb_dst else None,
        "suggestedPublishDate": publish_date,
        "contentCategory": content_category or props.get("template", "code_tutorial"),
        "durationSeconds": meta.get("durationSeconds"),
    }

    # Verify manifest consistency with copied file & approved job
    if package_manifest["fileSizeBytes"] != src_size:
        raise RuntimeError(
            f"Packaged MP4 size mismatch for '{video_id}': expected {src_size}, got {package_manifest['fileSizeBytes']}"
        )
    if package_manifest["manualUploadOnly"] is not True or package_manifest["autoPublished"] is not False:
        raise RuntimeError("Packaging policy violation: manualUploadOnly must be True and autoPublished must be False")

    pkg_json_path = os.path.join(pkg_dir, "package.json")
    save_metadata(pkg_json_path, package_manifest)

    checklist_md = (
        f"# YouTube Studio Upload Package — {video_id}\n\n"
        f"- **Channel:** {package_manifest['channelName']} ({package_manifest['channelHandle']})\n"
        f"- **MP4 File:** `{package_manifest['finalMp4']}` ({package_manifest['fileSizeBytes']} bytes)\n"
        f"- **Thumbnail:** `{package_manifest['thumbnail'] or 'Auto / Not supplied'}`\n"
        f"- **Suggested Publish Date:** `{package_manifest['suggestedPublishDate'] or 'Unscheduled'}`\n"
        f"- **Category:** `{package_manifest['contentCategory']}`\n"
        f"- **QC / Approval:** `{package_manifest['qcStatus']}` / approved `{package_manifest['approvedAt']}`\n\n"
        f"## Suggested Title\n\n```text\n{package_manifest['suggestedTitle']}\n```\n\n"
        f"## Description & Hashtags\n\n```text\n{package_manifest['description']}\n```\n"
    )
    checklist_path = os.path.join(pkg_dir, "UPLOAD_CHECKLIST.md")
    with open(checklist_path, "w", encoding="utf-8") as cf:
        cf.write(checklist_md)

    meta["status"] = "packaged"
    meta["packagePath"] = pkg_dir
    meta["packageManifestPath"] = pkg_json_path
    save_metadata(metadata_path, meta)
    return package_manifest


def mark_published(
    video_id: str,
    jobs_dir: str = "jobs",
    published_at: str | None = None,
    youtube_url: str | None = None,
) -> dict[str, Any]:
    """Record manual YouTube Studio publication date and optional YouTube URL."""
    job_dir = os.path.join(jobs_dir, video_id)
    metadata_path = os.path.join(job_dir, "metadata.json")
    meta = load_metadata(metadata_path)

    if youtube_url and not re.match(r"^https?://", youtube_url.strip()):
        raise ValueError(f"Invalid YouTube URL '{youtube_url}' (must start with http:// or https://)")

    pub_date = published_at or datetime.now(timezone.utc).isoformat()
    meta["status"] = "published"
    meta["publishedAt"] = pub_date
    if youtube_url:
        meta["youtubeUrl"] = youtube_url.strip()
    save_metadata(metadata_path, meta)
    return meta
