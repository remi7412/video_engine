"""Remotion storyboard preview generator with conservative deterministic caching.

Generates scaled 9:16 still-frame previews (default 540x960 from the 1080x1920
``TechShort`` composition) into ``jobs/<video_id>/previews/`` alongside
``jobs/<video_id>/preview_manifest.json``.

This module never modifies ``output.mp4``, ``out/<video_id>.mp4``,
``publish_ready.json``, ``metadata["status"]``, or ``metadata["approval"]``.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
from typing import Any

PREVIEW_SCHEMA_VERSION = 1
DEFAULT_COMPOSITION_ID = "TechShort"
DEFAULT_COMPOSITION_WIDTH = 1080
DEFAULT_COMPOSITION_HEIGHT = 1920
DEFAULT_FPS = 30
DEFAULT_PREVIEW_SCALE = 0.5
DEFAULT_IMAGE_FORMAT = "png"
DEFAULT_SETTLED_PROGRESS = 0.65
DEFAULT_TRANSITION_FRAMES = 10
DEFAULT_OPENING_SETTLE_FRAMES = 15

VALID_MANIFEST_STATUSES = frozenset({"generating", "generated", "partial", "failed"})
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_JPEG_SIGNATURE = b"\xff\xd8\xff"


class PreviewGenerationError(RuntimeError):
    """Raised when storyboard preview generation or validation fails."""

    def __init__(self, message: str, manifest: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.manifest = manifest


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _atomic_write_json(path: str, payload: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _sanitize_segment_id(raw_id: Any, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(raw_id or "")).strip("._-")
    return cleaned or fallback


def get_preview_paths(video_id: str, jobs_dir: str = "jobs") -> dict[str, str]:
    """Return isolated preview directory and manifest paths inside ``jobs/<video_id>/``."""
    job_dir = os.path.join(jobs_dir, video_id)
    return {
        "job_dir": job_dir,
        "props": os.path.join(job_dir, "props.json"),
        "metadata": os.path.join(job_dir, "metadata.json"),
        "previews_dir": os.path.join(job_dir, "previews"),
        "manifest": os.path.join(job_dir, "preview_manifest.json"),
    }


def select_representative_frame(
    segment: dict[str, Any],
    default_transition_frames: int = DEFAULT_TRANSITION_FRAMES,
    settled_progress: float = DEFAULT_SETTLED_PROGRESS,
) -> int:
    """Choose a settled frame ~65% into a scene, avoiding transition and opening animations."""
    raw_start = segment.get("startFrame")
    raw_end = segment.get("endFrame")
    if isinstance(raw_start, bool) or not isinstance(raw_start, int):
        raise ValueError(f"Scene missing integer 'startFrame': {segment!r}")
    if isinstance(raw_end, bool) or not isinstance(raw_end, int):
        raise ValueError(f"Scene missing integer 'endFrame': {segment!r}")
    if raw_end < raw_start:
        raise ValueError(f"Scene endFrame ({raw_end}) < startFrame ({raw_start})")

    duration_frames = raw_end - raw_start + 1
    if duration_frames <= 1:
        return raw_start

    target_offset = int(round((duration_frames - 1) * settled_progress))

    transition = segment.get("transition") if isinstance(segment.get("transition"), dict) else {}
    t_type = str(transition.get("type") or "fade").strip().lower()
    if t_type == "cut":
        t_frames = 0
    else:
        raw_tdur = transition.get("durationFrames", default_transition_frames)
        t_frames = min(
            max(1, int(raw_tdur) if isinstance(raw_tdur, (int, float)) else default_transition_frames),
            max(1, duration_frames // 2),
        )

    if duration_frames > t_frames + 2:
        min_settled = max(
            t_frames,
            min(DEFAULT_OPENING_SETTLE_FRAMES, duration_frames - 2),
        )
        offset = max(target_offset, min_settled)
    else:
        offset = target_offset

    offset = max(0, min(duration_frames - 1, offset))
    return raw_start + offset


def _scene_preview_strategy(segment: dict[str, Any], scene_type: str) -> str:
    effects = segment.get("effects") if isinstance(segment.get("effects"), dict) else {}
    if scene_type in {"screen_recording", "video"} or bool(effects.get("kenBurns")):
        return "motion_candidate"
    return "single_settled"


def extract_preview_targets(
    props: dict[str, Any],
    image_format: str = DEFAULT_IMAGE_FORMAT,
) -> list[dict[str, Any]]:
    """Build ordered preview frame targets from ``props['scenes']`` or legacy ``props['slides']``."""
    scenes = props.get("scenes")
    slides = props.get("slides")
    if isinstance(scenes, list) and len(scenes) > 0:
        segments = scenes
        source_kind = "scene"
    elif isinstance(slides, list) and len(slides) > 0:
        segments = slides
        source_kind = "slide"
    else:
        raise ValueError("props.json must contain a non-empty 'scenes' or 'slides' list")

    targets: list[dict[str, Any]] = []
    for idx, seg in enumerate(segments):
        if not isinstance(seg, dict):
            raise ValueError(f"{source_kind}[{idx}] must be an object")
        selected_frame = select_representative_frame(seg)
        scene_id = _sanitize_segment_id(
            seg.get("id") or f"{source_kind}-{idx + 1}",
            f"{source_kind}-{idx + 1}",
        )
        scene_type = str(seg.get("type") or seg.get("mode") or source_kind)
        filename = f"scene_{idx:02d}_{scene_id}_f{selected_frame}.{image_format}"
        targets.append(
            {
                "sceneId": scene_id,
                "sceneIndex": idx,
                "sceneType": scene_type,
                "startFrame": seg["startFrame"],
                "endFrame": seg["endFrame"],
                "selectedFrame": selected_frame,
                "previewStrategy": _scene_preview_strategy(seg, scene_type),
                "filename": filename,
            }
        )
    return targets


def compute_remotion_source_digest(project_root: str = ".") -> str:
    """Compute a deterministic SHA-256 digest of shared Remotion config and src/ files."""
    entries: list[dict[str, str]] = []
    root_files = ("remotion.config.ts", "package.json", "tsconfig.json")
    for rel in root_files:
        full = os.path.join(project_root, rel)
        if os.path.isfile(full):
            entries.append({"path": rel, "sha256": _sha256_file(full)})

    src_root = os.path.join(project_root, "src")
    if os.path.isdir(src_root):
        collected: list[tuple[str, str]] = []
        for dirpath, dirnames, filenames in os.walk(src_root):
            dirnames.sort()
            for fname in sorted(filenames):
                if fname.endswith((".ts", ".tsx", ".css", ".json")):
                    full = os.path.join(dirpath, fname)
                    rel = os.path.relpath(full, project_root).replace("\\", "/")
                    collected.append((rel, full))
        for rel, full in sorted(collected, key=lambda item: item[0]):
            entries.append({"path": rel, "sha256": _sha256_file(full)})

    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _sha256_bytes(canonical)


def collect_referenced_asset_hashes(
    props: dict[str, Any],
    public_dir: str = "public",
) -> tuple[dict[str, str], list[str]]:
    """Verify and hash all visual media assets referenced by ``props.json``."""
    asset_rels: list[str] = []
    errors: list[str] = []

    raw_base = props.get("baseVideo")
    if isinstance(raw_base, str) and raw_base.strip():
        asset_rels.append(raw_base.strip().lstrip("/\\").replace("\\", "/"))

    for idx, scene in enumerate(props.get("scenes") or []):
        if not isinstance(scene, dict):
            continue
        if scene.get("missingAsset"):
            errors.append(
                f"Scene {idx} ('{scene.get('id', idx)}') is flagged missingAsset=true"
            )
            continue
        raw_src = scene.get("src")
        if isinstance(raw_src, str) and raw_src.strip():
            asset_rels.append(raw_src.strip().lstrip("/\\").replace("\\", "/"))

    for idx, slide in enumerate(props.get("slides") or []):
        if not isinstance(slide, dict):
            continue
        raw_src = slide.get("mediaSrc")
        if isinstance(raw_src, str) and raw_src.strip():
            asset_rels.append(raw_src.strip().lstrip("/\\").replace("\\", "/"))

    hashes: dict[str, str] = {}
    for rel in sorted(set(asset_rels)):
        fs_path = os.path.join(public_dir, *rel.split("/"))
        if not os.path.isfile(fs_path):
            errors.append(f"Referenced media asset missing: '{fs_path}'")
            continue
        if os.path.getsize(fs_path) <= 0:
            errors.append(f"Referenced media asset is empty (0 bytes): '{fs_path}'")
            continue
        hashes[rel] = _sha256_file(fs_path)

    return hashes, errors


def compute_preview_cache_key(
    props: dict[str, Any],
    composition_id: str,
    preview_dimensions: dict[str, Any],
    project_root: str = ".",
    public_dir: str = "public",
) -> tuple[str, dict[str, Any], list[str]]:
    """Compute conservative deterministic cache key and source hashes for all inputs."""
    canonical_props = json.dumps(
        props, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    props_hash = _sha256_bytes(canonical_props)
    remotion_digest = compute_remotion_source_digest(project_root=project_root)
    asset_hashes, asset_errors = collect_referenced_asset_hashes(props, public_dir=public_dir)

    source_hashes = {
        "propsSha256": props_hash,
        "remotionSourceDigest": remotion_digest,
        "referencedAssets": asset_hashes,
    }
    key_payload = json.dumps(
        {
            "schemaVersion": PREVIEW_SCHEMA_VERSION,
            "compositionId": composition_id,
            "previewDimensions": preview_dimensions,
            "sourceHashes": source_hashes,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return _sha256_bytes(key_payload), source_hashes, asset_errors


def _inspect_image_file(
    path: str,
    image_format: str,
    expected_width: int,
    expected_height: int,
) -> tuple[bool, int, int, int, str, str]:
    """Verify preview image exists, is non-empty, has valid format/dimensions, and hash it."""
    if not os.path.isfile(path):
        return False, 0, 0, 0, "", f"Missing preview file: {path}"
    size = os.path.getsize(path)
    if size <= 0:
        return False, 0, 0, 0, "", f"Empty preview file (0 bytes): {path}"

    with open(path, "rb") as f:
        header = f.read(32)

    fmt = image_format.lower()
    width = 0
    height = 0
    if fmt == "png":
        if len(header) < 24 or header[:8] != _PNG_SIGNATURE or header[12:16] != b"IHDR":
            return False, size, 0, 0, "", f"Corrupt PNG header in preview: {path}"
        width, height = struct.unpack(">II", header[16:24])
        if (width, height) != (expected_width, expected_height):
            return (
                False,
                size,
                width,
                height,
                "",
                f"Unexpected PNG dimensions {width}x{height} (expected {expected_width}x{expected_height}) in {path}",
            )
    elif fmt in {"jpg", "jpeg"}:
        if not header.startswith(_JPEG_SIGNATURE):
            return False, size, 0, 0, "", f"Corrupt JPEG header in preview: {path}"
        width, height = expected_width, expected_height

    return True, size, width, height, _sha256_file(path), ""


def load_preview_manifest(manifest_path: str) -> dict[str, Any]:
    """Load and structurally validate ``preview_manifest.json``."""
    if not os.path.isfile(manifest_path):
        raise FileNotFoundError(f"Preview manifest not found: {manifest_path}")
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Corrupt preview manifest (expected JSON object): {manifest_path}")
    if data.get("schemaVersion") != PREVIEW_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported preview manifest schemaVersion: {data.get('schemaVersion')}"
        )
    if data.get("status") not in VALID_MANIFEST_STATUSES:
        raise ValueError(f"Invalid preview manifest status: {data.get('status')}")
    if not isinstance(data.get("scenes"), list):
        raise ValueError(f"Corrupt preview manifest 'scenes' list: {manifest_path}")
    return data


def is_preview_cache_valid(
    manifest_path: str,
    cache_key: str,
    source_hashes: dict[str, Any],
    targets: list[dict[str, Any]],
    expected_dimensions: dict[str, Any],
    previews_dir: str,
) -> tuple[bool, dict[str, Any] | None, str]:
    """Return ``(True, manifest, '')`` only when all cached previews match and pass integrity checks."""
    try:
        manifest = load_preview_manifest(manifest_path)
    except Exception as exc:
        return False, None, f"Manifest unavailable or corrupt: {exc}"

    if manifest.get("status") != "generated" or manifest.get("errors"):
        return False, None, f"Previous generation did not complete cleanly (status={manifest.get('status')})"
    if manifest.get("cacheKey") != cache_key:
        return False, None, "Cache key mismatch"
    if manifest.get("sourceHashes") != source_hashes:
        return False, None, "Source hashes mismatch"
    if manifest.get("previewDimensions") != expected_dimensions:
        return False, None, "Preview dimensions mismatch"

    recorded_scenes = manifest.get("scenes") or []
    if len(recorded_scenes) != len(targets):
        return False, None, "Scene count mismatch"

    expected_w = int(expected_dimensions["width"])
    expected_h = int(expected_dimensions["height"])
    expected_fmt = str(expected_dimensions["imageFormat"])

    for target, rec in zip(targets, recorded_scenes):
        if not isinstance(rec, dict) or rec.get("status") != "generated":
            return False, None, f"Scene {target['sceneIndex']} not marked generated"
        if (
            rec.get("sceneId") != target["sceneId"]
            or rec.get("sceneIndex") != target["sceneIndex"]
            or rec.get("selectedFrame") != target["selectedFrame"]
        ):
            return False, None, f"Scene metadata mismatch at index {target['sceneIndex']}"

        expected_file = os.path.join(previews_dir, target["filename"])
        recorded_path = str(rec.get("previewPath") or "")
        if os.path.abspath(recorded_path) != os.path.abspath(expected_file):
            return False, None, f"Preview path mismatch at index {target['sceneIndex']}"

        ok, size, _, _, sha, err = _inspect_image_file(
            expected_file, expected_fmt, expected_w, expected_h
        )
        if not ok:
            return False, None, err
        if rec.get("sha256") and rec["sha256"] != sha:
            return False, None, f"Preview SHA-256 mismatch at index {target['sceneIndex']}"
        if rec.get("fileSizeBytes") and int(rec["fileSizeBytes"]) != size:
            return False, None, f"Preview size mismatch at index {target['sceneIndex']}"

    return True, manifest, ""


def _resolve_remotion_command(project_root: str = ".") -> list[str]:
    bin_name = "remotion.cmd" if os.name == "nt" else "remotion"
    local_bin = os.path.join(project_root, "node_modules", ".bin", bin_name)
    if os.path.isfile(local_bin):
        return [local_bin]
    return ["npx.cmd" if os.name == "nt" else "npx", "remotion"]


def _render_still_frame(
    *,
    composition_id: str,
    props_path: str,
    public_dir: str,
    project_root: str,
    output_path: str,
    frame: int,
    scale: float,
    image_format: str,
    expected_width: int,
    expected_height: int,
) -> tuple[int, int, int, str]:
    """Render one Remotion still frame sequentially via temporary file + integrity check."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    tmp_output = f"{output_path}.tmp.{image_format}"
    if os.path.exists(tmp_output):
        os.remove(tmp_output)

    remotion_cmd = _resolve_remotion_command(project_root=project_root)
    cmd = [
        *remotion_cmd,
        "still",
        composition_id,
        os.path.abspath(tmp_output),
        f"--props={os.path.abspath(props_path)}",
        f"--public-dir={os.path.abspath(public_dir)}",
        f"--frame={frame}",
        f"--scale={scale}",
        f"--image-format={image_format}",
        "--overwrite",
        "--quiet",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(
                f"Remotion still failed (exit {proc.returncode}) at frame {frame}: {detail}"
            )
        ok, size, width, height, sha, err = _inspect_image_file(
            tmp_output, image_format, expected_width, expected_height
        )
        if not ok:
            raise RuntimeError(err)
        os.replace(tmp_output, output_path)
        return size, width, height, sha
    finally:
        if os.path.exists(tmp_output):
            os.remove(tmp_output)


def _clear_stale_previews(previews_dir: str) -> None:
    if not os.path.isdir(previews_dir):
        return
    for name in os.listdir(previews_dir):
        candidate = os.path.join(previews_dir, name)
        if os.path.isfile(candidate):
            os.remove(candidate)


def _read_script_path_from_metadata(metadata_path: str) -> str | None:
    if not os.path.isfile(metadata_path):
        return None
    try:
        with open(metadata_path, "r", encoding="utf-8-sig") as f:
            meta = json.load(f)
        if isinstance(meta, dict) and isinstance(meta.get("scriptPath"), str):
            return meta["scriptPath"]
    except Exception:
        return None
    return None


def generate_storyboard_previews(
    video_id: str,
    *,
    jobs_dir: str = "jobs",
    public_dir: str = "public",
    project_root: str = ".",
    composition_id: str = DEFAULT_COMPOSITION_ID,
    scale: float = DEFAULT_PREVIEW_SCALE,
    image_format: str = DEFAULT_IMAGE_FORMAT,
    force: bool = False,
    script_path: str | None = None,
) -> dict[str, Any]:
    """Generate or reuse cached Remotion still previews for every scene of a prepared job."""
    if scale <= 0:
        raise ValueError(f"Preview scale must be positive (got {scale})")

    paths = get_preview_paths(video_id, jobs_dir=jobs_dir)
    if not os.path.isdir(paths["job_dir"]):
        raise PreviewGenerationError(f"Job directory not found: {paths['job_dir']}")

    resolved_script = script_path or _read_script_path_from_metadata(paths["metadata"])
    preview_width = max(1, int(round(DEFAULT_COMPOSITION_WIDTH * scale)))
    preview_height = max(1, int(round(DEFAULT_COMPOSITION_HEIGHT * scale)))
    preview_dimensions = {
        "width": preview_width,
        "height": preview_height,
        "scale": scale,
        "imageFormat": image_format,
    }
    composition_dimensions = {
        "width": DEFAULT_COMPOSITION_WIDTH,
        "height": DEFAULT_COMPOSITION_HEIGHT,
        "fps": DEFAULT_FPS,
    }

    base_manifest: dict[str, Any] = {
        "schemaVersion": PREVIEW_SCHEMA_VERSION,
        "videoId": video_id,
        "scriptPath": resolved_script,
        "compositionId": composition_id,
        "compositionDimensions": composition_dimensions,
        "previewDimensions": preview_dimensions,
        "cacheKey": "",
        "sourceHashes": {},
        "generatedAt": _utc_now_iso(),
        "status": "failed",
        "fromCache": False,
        "sceneCount": 0,
        "generatedCount": 0,
        "scenes": [],
        "errors": [],
    }

    if not os.path.isfile(paths["props"]):
        msg = f"Prepared props.json not found: {paths['props']}"
        base_manifest["errors"] = [msg]
        _atomic_write_json(paths["manifest"], base_manifest)
        raise PreviewGenerationError(msg, manifest=base_manifest)

    try:
        with open(paths["props"], "r", encoding="utf-8-sig") as pf:
            props = json.load(pf)
        if not isinstance(props, dict):
            raise ValueError("props.json root must be a JSON object")
        targets = extract_preview_targets(props, image_format=image_format)
    except Exception as exc:
        msg = f"Invalid props.json for '{video_id}': {exc}"
        base_manifest["errors"] = [msg]
        _atomic_write_json(paths["manifest"], base_manifest)
        raise PreviewGenerationError(msg, manifest=base_manifest) from exc

    cache_key, source_hashes, asset_errors = compute_preview_cache_key(
        props=props,
        composition_id=composition_id,
        preview_dimensions=preview_dimensions,
        project_root=project_root,
        public_dir=public_dir,
    )
    base_manifest["cacheKey"] = cache_key
    base_manifest["sourceHashes"] = source_hashes
    base_manifest["sceneCount"] = len(targets)

    if asset_errors:
        base_manifest["errors"] = asset_errors
        _atomic_write_json(paths["manifest"], base_manifest)
        raise PreviewGenerationError("; ".join(asset_errors), manifest=base_manifest)

    if not force:
        cache_ok, cached_manifest, _ = is_preview_cache_valid(
            manifest_path=paths["manifest"],
            cache_key=cache_key,
            source_hashes=source_hashes,
            targets=targets,
            expected_dimensions=preview_dimensions,
            previews_dir=paths["previews_dir"],
        )
        if cache_ok and cached_manifest is not None:
            result = deepcopy(cached_manifest)
            result["fromCache"] = True
            return result

    generating_manifest = deepcopy(base_manifest)
    generating_manifest["status"] = "generating"
    generating_manifest["generatedAt"] = _utc_now_iso()
    _atomic_write_json(paths["manifest"], generating_manifest)

    os.makedirs(paths["previews_dir"], exist_ok=True)
    _clear_stale_previews(paths["previews_dir"])

    scene_records: list[dict[str, Any]] = []
    errors: list[str] = []
    generated_count = 0

    for target in targets:
        out_path = os.path.join(paths["previews_dir"], target["filename"])
        rel_preview = out_path.replace("\\", "/")
        try:
            size, width, height, sha = _render_still_frame(
                composition_id=composition_id,
                props_path=paths["props"],
                public_dir=public_dir,
                project_root=project_root,
                output_path=out_path,
                frame=target["selectedFrame"],
                scale=scale,
                image_format=image_format,
                expected_width=preview_width,
                expected_height=preview_height,
            )
            generated_count += 1
            frame_entry = {
                "frame": target["selectedFrame"],
                "role": "representative",
                "progress": DEFAULT_SETTLED_PROGRESS,
                "previewPath": rel_preview,
                "status": "generated",
                "width": width,
                "height": height,
                "fileSizeBytes": size,
                "sha256": sha,
            }
            scene_records.append(
                {
                    "sceneId": target["sceneId"],
                    "sceneIndex": target["sceneIndex"],
                    "sceneType": target["sceneType"],
                    "previewStrategy": target["previewStrategy"],
                    "startFrame": target["startFrame"],
                    "endFrame": target["endFrame"],
                    "selectedFrame": target["selectedFrame"],
                    "previewPath": rel_preview,
                    "status": "generated",
                    "width": width,
                    "height": height,
                    "fileSizeBytes": size,
                    "sha256": sha,
                    "frames": [frame_entry],
                    "error": None,
                }
            )
        except Exception as exc:
            err_msg = f"Scene {target['sceneIndex']} ('{target['sceneId']}'): {exc}"
            errors.append(err_msg)
            scene_records.append(
                {
                    "sceneId": target["sceneId"],
                    "sceneIndex": target["sceneIndex"],
                    "sceneType": target["sceneType"],
                    "previewStrategy": target["previewStrategy"],
                    "startFrame": target["startFrame"],
                    "endFrame": target["endFrame"],
                    "selectedFrame": target["selectedFrame"],
                    "previewPath": rel_preview,
                    "status": "failed",
                    "width": 0,
                    "height": 0,
                    "fileSizeBytes": 0,
                    "sha256": "",
                    "frames": [],
                    "error": str(exc),
                }
            )
            partial_manifest = deepcopy(base_manifest)
            partial_manifest["generatedAt"] = _utc_now_iso()
            partial_manifest["status"] = "partial" if generated_count > 0 else "failed"
            partial_manifest["generatedCount"] = generated_count
            partial_manifest["scenes"] = scene_records
            partial_manifest["errors"] = errors
            _atomic_write_json(paths["manifest"], partial_manifest)
            raise PreviewGenerationError(err_msg, manifest=partial_manifest) from exc

    final_manifest = deepcopy(base_manifest)
    final_manifest["generatedAt"] = _utc_now_iso()
    final_manifest["status"] = "generated"
    final_manifest["fromCache"] = False
    final_manifest["generatedCount"] = generated_count
    final_manifest["scenes"] = scene_records
    final_manifest["errors"] = []
    _atomic_write_json(paths["manifest"], final_manifest)
    return final_manifest


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate cached Remotion storyboard still previews for a prepared job"
    )
    parser.add_argument("--job-id", required=True, help="Prepared job/video ID under jobs/")
    parser.add_argument("--jobs-dir", default="jobs", help="Jobs directory (default: jobs)")
    parser.add_argument("--public-dir", default="public", help="Public assets directory (default: public)")
    parser.add_argument("--scale", type=float, default=DEFAULT_PREVIEW_SCALE, help="Preview scale (default: 0.5 -> 540x960)")
    parser.add_argument("--force", action="store_true", help="Ignore valid cache and regenerate all previews")
    parser.add_argument("--json", action="store_true", help="Print full preview manifest JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        manifest = generate_storyboard_previews(
            args.job_id,
            jobs_dir=args.jobs_dir,
            public_dir=args.public_dir,
            scale=args.scale,
            force=args.force,
        )
    except PreviewGenerationError as exc:
        print(f"Preview generation failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(manifest, indent=2))
    else:
        source_tag = "cache" if manifest.get("fromCache") else "rendered"
        dims = manifest["previewDimensions"]
        print(
            f"Storyboard previews ({source_tag}): {manifest['videoId']} -> "
            f"{manifest['generatedCount']}/{manifest['sceneCount']} scenes "
            f"({dims['width']}x{dims['height']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
