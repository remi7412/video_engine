"""Owufy Systems YouTube Shorts Engine — Mixed-Media & Batch Production Renderer.

Public Channel Identity:
  Channel Name: Taskeen AIOps
  Handle:       @taskeen_aiops
  Tagline:      BUILD AI SYSTEMS THAT WORK
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import glob
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from typing import Any
import webbrowser

from engine.approval import approve_job, load_metadata, reject_job
from engine.storyboard import apply_storyboard_transition, get_storyboard_state
from engine.storyboard_preview import (
    DEFAULT_COMPOSITION_ID,
    DEFAULT_IMAGE_FORMAT,
    DEFAULT_PREVIEW_SCALE,
    PreviewGenerationError,
    compute_preview_cache_key,
    extract_preview_targets,
    generate_storyboard_previews,
    is_preview_cache_valid,
)
from engine.storyboard_server import (
    DEFAULT_PORT as DEFAULT_STORYBOARD_PORT,
    LOCAL_HOST,
    StoryboardServerError,
    create_storyboard_server,
    load_or_sync_review,
    verify_manifest_and_previews,
)
from engine.duration import (
    analyze_narration_pacing,
    compute_intelligent_scene_timings,
    resolve_duration_config,
)
from engine.media_tools import probe_media
from engine.narration import align_text_to_duration, process_narration
from engine.qc import run_quality_checks, write_qc_report
from engine.schema import (
    is_scene_based_script,
    link_or_copy,
    resolve_input_asset_path,
    stage_scene_assets,
    stage_thumbnail_asset,
    validate_script_data,
)
from engine.templates import apply_template_defaults

APP_NAME = "Owufy Systems YouTube Shorts Engine"
FPS = 30
SCRIPTS_DIR = "scripts"
PUBLIC_DIR = "public"
JOBS_DIR = "jobs"
OUT_DIR = "out"

DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"
DEFAULT_CHANNEL_NAME = "Taskeen AIOps"
DEFAULT_CHANNEL_HANDLE = "@taskeen_aiops"
DEFAULT_CHANNEL_TAGLINE = "BUILD AI SYSTEMS THAT WORK"
DEFAULT_BG_MUSIC = "bg_music.mp3"
DEFAULT_BG_MUSIC_VOLUME = 0.08
REEL_SHOWCASE_BG_MUSIC_VOLUME = 0.12

POST_RENDER_OR_APPROVAL_STATUSES = frozenset(
    {
        "rendered",
        "quality_check_passed",
        "quality_check_failed",
        "awaiting_approval",
        "approved",
        "rejected",
        "packaged",
        "published",
    }
)

PROTECTED_DELIVERABLE_STATUSES = frozenset(
    {
        "awaiting_approval",
        "approved",
        "packaged",
        "published",
    }
)


class StoryboardValidationError(RuntimeError):
    """Raised when pre-render storyboard integrity validation blocks rendering."""


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _canonical_props_sha256(props: dict[str, Any]) -> str:
    payload = json.dumps(
        props, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _compute_script_input_asset_hashes(
    data: dict[str, Any],
    script_path: str,
) -> dict[str, str]:
    """Hash raw input media referenced by a script so asset swaps invalidate stale prep."""
    refs: list[str] = []
    if isinstance(data.get("baseVideo"), str) and data["baseVideo"].strip():
        refs.append(data["baseVideo"].strip())
    if isinstance(data.get("thumbnail"), str) and data["thumbnail"].strip():
        refs.append(data["thumbnail"].strip())
    narration = data.get("narration")
    if (
        isinstance(narration, dict)
        and narration.get("mode") == "human"
        and isinstance(narration.get("audioFile"), str)
        and narration["audioFile"].strip()
    ):
        refs.append(narration["audioFile"].strip())
    for scene in data.get("scenes") or []:
        if not isinstance(scene, dict):
            continue
        for key in ("src", "asset"):
            val = scene.get(key)
            if isinstance(val, str) and val.strip():
                refs.append(val.strip())
    for slide in data.get("slides") or []:
        if isinstance(slide, dict) and isinstance(slide.get("mediaSrc"), str) and slide["mediaSrc"].strip():
            refs.append(slide["mediaSrc"].strip())

    hashes: dict[str, str] = {}
    for raw in sorted(set(refs)):
        resolved = resolve_input_asset_path(raw, script_path)
        if resolved and os.path.isfile(resolved):
            hashes[raw] = _sha256_file(resolved)
        else:
            hashes[raw] = "__missing__"
    return hashes


def check_protected_storyboard_deliverables(
    paths: dict[str, str],
    metadata: dict[str, Any] | None = None,
) -> str | None:
    """Return a refusal reason if the job already has protected outputs or post-render approvals."""
    if os.path.isfile(paths["output"]) and os.path.getsize(paths["output"]) > 0:
        return f"existing job output MP4 present at '{paths['output']}'"
    if os.path.isfile(paths["out_mp4"]) and os.path.getsize(paths["out_mp4"]) > 0:
        return f"existing output MP4 present at '{paths['out_mp4']}'"

    pub_ready_path = os.path.join(paths["job_dir"], "publish_ready.json")
    if os.path.isfile(pub_ready_path):
        return f"existing publish_ready.json present at '{pub_ready_path}'"

    if isinstance(metadata, dict):
        meta_pub_ready = metadata.get("publishReadyPath")
        if isinstance(meta_pub_ready, str) and meta_pub_ready.strip() and os.path.isfile(meta_pub_ready):
            return f"existing publish_ready.json present at '{meta_pub_ready}'"

        status = metadata.get("status")
        if status in PROTECTED_DELIVERABLE_STATUSES:
            return f"job status is '{status}' (protected post-render/approval state)"

        approval = metadata.get("approval")
        if isinstance(approval, dict) and (
            approval.get("reviewedAt")
            or approval.get("decision") in {"pending", "approved", "rejected", "revision_requested"}
        ):
            return (
                f"existing post-render approval record present "
                f"(decision='{approval.get('decision')}')"
            )

    return None


def sanitize_video_id(raw_name: str) -> str:
    """Derive a filesystem-safe video ID from a script filename stem."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", raw_name).strip("._-")
    return cleaned or "short"


def get_job_paths(video_id: str) -> dict[str, str]:
    """Return isolated per-video paths for metadata, props, logs, QC reports, and output."""
    job_dir = os.path.join(JOBS_DIR, video_id)
    public_job_dir = os.path.join(PUBLIC_DIR, "jobs", video_id)
    return {
        "job_dir": job_dir,
        "public_job_dir": public_job_dir,
        "props": os.path.join(job_dir, "props.json"),
        "metadata": os.path.join(job_dir, "metadata.json"),
        "qc_report": os.path.join(job_dir, "qc_report.json"),
        "log": os.path.join(job_dir, "render.log"),
        "output": os.path.join(job_dir, "output.mp4"),
        "output_tmp": os.path.join(job_dir, "output.tmp.mp4"),
        "out_mp4": os.path.join(OUT_DIR, f"{video_id}.mp4"),
    }


def _create_job_logger(video_id: str, log_path: str) -> tuple[logging.Logger, logging.FileHandler]:
    os.makedirs(os.path.dirname(log_path) or ".", exist_ok=True)
    logger = logging.getLogger(f"owufy.job.{video_id}")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    for existing in list(logger.handlers):
        logger.removeHandler(existing)
        existing.close()

    handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    )
    logger.addHandler(handler)
    return logger, handler


def build_timed_slides(
    raw_slides: list[dict[str, Any]], total_frames: int
) -> list[dict[str, Any]]:
    """Distribute video frames across slides while preserving Milestone 1 and reelShowcase fields."""
    count = len(raw_slides)
    has_weights = any(
        isinstance(s.get("durationSeconds"), (int, float)) and float(s["durationSeconds"]) > 0
        for s in raw_slides
    )
    timed_slides: list[dict[str, Any]] = []

    if has_weights:
        weights = [
            float(s["durationSeconds"])
            if isinstance(s.get("durationSeconds"), (int, float)) and float(s["durationSeconds"]) > 0
            else 1.0
            for s in raw_slides
        ]
        total_weight = sum(weights)
        cursor = 0
        for i, (slide, w) in enumerate(zip(raw_slides, weights)):
            start_frame = cursor
            if i == count - 1:
                end_frame = max(start_frame, total_frames)
            else:
                alloc = max(1, int(round(total_frames * (w / total_weight))))
                remaining_min = count - 1 - i
                end_frame = min(total_frames - remaining_min - 1, start_frame + alloc - 1)
                end_frame = max(start_frame, end_frame)
            cursor = end_frame + 1
            timed_slides.append(_format_timed_slide(slide, start_frame, end_frame))
        return timed_slides

    frames_per_slide = max(1, total_frames // count)
    for i, slide in enumerate(raw_slides):
        start_frame = i * frames_per_slide
        end_frame = (
            total_frames if i == count - 1 else (i + 1) * frames_per_slide - 1
        )
        timed_slides.append(_format_timed_slide(slide, start_frame, end_frame))
    return timed_slides


def _format_timed_slide(
    slide: dict[str, Any], start_frame: int, end_frame: int
) -> dict[str, Any]:
    """Build a single timed slide payload preserving optional reelShowcase properties."""
    formatted: dict[str, Any] = {
        "startFrame": start_frame,
        "endFrame": end_frame,
        "mode": slide.get("mode", "code"),
        "badge": slide["badge"],
        "logos": slide.get("logos", []),
        "codeTitle": slide.get("codeTitle", ""),
        "codeSnippet": slide.get("codeSnippet", ""),
        "nodes": slide.get("nodes", []),
    }
    if isinstance(slide.get("bgGradient"), str) and slide["bgGradient"].strip():
        formatted["bgGradient"] = slide["bgGradient"].strip()
    if isinstance(slide.get("mediaSrc"), str) and slide["mediaSrc"].strip():
        formatted["mediaSrc"] = slide["mediaSrc"].strip().lstrip("/\\").replace("\\", "/")
    if isinstance(slide.get("title"), str) and slide["title"].strip():
        formatted["title"] = slide["title"].strip()
    if isinstance(slide.get("subtitle"), str) and slide["subtitle"].strip():
        formatted["subtitle"] = slide["subtitle"].strip()
    if isinstance(slide.get("motion"), str) and slide["motion"].strip():
        formatted["motion"] = slide["motion"].strip()
    return formatted


def build_timed_scenes(
    raw_scenes: list[dict[str, Any]],
    total_frames: int,
    captions: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Delegate scene timing computation to engine.duration.compute_intelligent_scene_timings."""
    return compute_intelligent_scene_timings(
        raw_scenes=raw_scenes,
        total_frames=total_frames,
        captions=captions,
        fps=FPS,
    )


def build_sentence_captions_from_words(
    captions: list[dict[str, Any]], max_words: int = 7
) -> list[dict[str, Any]]:
    """Group word-level captions into readable sentence/phrase blocks."""
    if not captions:
        return []
    sentences: list[dict[str, Any]] = []
    chunk: list[dict[str, Any]] = []
    for idx, item in enumerate(captions):
        chunk.append(item)
        word = str(item.get("word", ""))
        next_gap = (
            int(captions[idx + 1]["startFrame"]) - int(item["endFrame"])
            if idx + 1 < len(captions)
            else 999
        )
        ends_sentence = word.endswith((".", "!", "?"))
        if len(chunk) >= max_words or ends_sentence or next_gap > 12:
            sentences.append(
                {
                    "text": " ".join(c["word"] for c in chunk),
                    "startFrame": chunk[0]["startFrame"],
                    "endFrame": chunk[-1]["endFrame"],
                }
            )
            chunk = []
    if chunk:
        sentences.append(
            {
                "text": " ".join(c["word"] for c in chunk),
                "startFrame": chunk[0]["startFrame"],
                "endFrame": chunk[-1]["endFrame"],
            }
        )
    return sentences


def resolve_bg_music(
    data: dict[str, Any], disable_music_cli: bool
) -> tuple[bool, str, float]:
    """Resolve optional background music configuration without breaking missing-file renders."""
    audio_cfg = data.get("audioConfig") if isinstance(data.get("audioConfig"), dict) else {}
    default_vol = (
        REEL_SHOWCASE_BG_MUSIC_VOLUME
        if data.get("styleMode") == "reelShowcase"
        else DEFAULT_BG_MUSIC_VOLUME
    )
    vol = float(audio_cfg.get("bgMusicVolume", data.get("bgMusicVolume", default_vol)))

    if disable_music_cli or data.get("enableBgMusic") is False:
        return False, "", vol

    raw_music = data["bgMusic"] if "bgMusic" in data else data.get("bgMusicFileName", DEFAULT_BG_MUSIC)
    if raw_music is None or str(raw_music).strip() == "":
        return False, "", vol

    music_rel = str(raw_music).strip().lstrip("/\\").replace("\\", "/")
    music_fs = os.path.join(PUBLIC_DIR, *music_rel.split("/"))
    if not os.path.isfile(music_fs) or os.path.getsize(music_fs) == 0:
        print(
            f"  [WARN] Optional background music '{music_fs}' not found; rendering without background music."
        )
        return False, "", vol

    return True, music_rel, vol


def normalize_sfx_events(raw_events: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Normalize optional sound effect cue entries for props.json."""
    normalized: list[dict[str, Any]] = []
    for ev in raw_events or []:
        clean_file = str(ev["file"]).strip().lstrip("/\\").replace("\\", "/")
        normalized.append(
            {
                "atSecond": float(ev["atSecond"]),
                "file": clean_file,
                "volume": float(ev.get("volume", 0.35)),
            }
        )
    return normalized


def resolve_base_video(
    raw_base_video: str,
    script_path: str,
    video_id: str,
) -> tuple[str, float, int]:
    """Locate baseVideo in public/ (or stage it there) and return (rel_path, duration_sec, total_frames)."""
    clean_rel = raw_base_video.strip().lstrip("/\\").replace("\\", "/")
    public_candidate = os.path.join(PUBLIC_DIR, *clean_rel.split("/"))
    if os.path.isfile(public_candidate):
        resolved_fs = public_candidate
        rel_path = clean_rel
    else:
        found = resolve_input_asset_path(raw_base_video, script_path)
        if not found:
            raise FileNotFoundError(f"Base video not found: '{raw_base_video}'")
        ext = os.path.splitext(found)[1].lower()
        staged_name = f"base_video{ext}"
        public_dst = os.path.join(PUBLIC_DIR, "jobs", video_id, staged_name)
        link_or_copy(found, public_dst)
        resolved_fs = public_dst
        rel_path = f"jobs/{video_id}/{staged_name}"

    probe = probe_media(resolved_fs)
    duration_sec = float(probe.get("duration") or 0.0)
    if duration_sec <= 0.0:
        raise RuntimeError(f"Base video has invalid duration ({duration_sec}s): {resolved_fs}")
    total_frames = max(1, int(round(duration_sec * FPS)))
    return rel_path, duration_sec, total_frames


def resolve_channel_branding(data: dict[str, Any]) -> dict[str, str]:
    """Resolve channel branding, preserving empty strings for unbranded client deliverables."""
    has_explicit_handle = "channelHandle" in data and data["channelHandle"] is not None
    raw_handle = str(data.get("channelHandle", DEFAULT_CHANNEL_HANDLE))
    if has_explicit_handle and raw_handle.strip() == "":
        return {
            "channelName": str(data.get("channelName", "")).strip(),
            "channelHandle": "",
            "channelTagline": str(data.get("channelTagline", "")).strip(),
        }
    return {
        "channelName": str(data.get("channelName", DEFAULT_CHANNEL_NAME)).strip(),
        "channelHandle": raw_handle.strip() or DEFAULT_CHANNEL_HANDLE,
        "channelTagline": str(data.get("channelTagline", DEFAULT_CHANNEL_TAGLINE)).strip(),
    }


def _try_whisper_word_timestamps(media_path: str) -> list[dict[str, Any]]:
    """Extract word-level frame timestamps using faster-whisper or openai-whisper if installed."""
    if not media_path or not os.path.isfile(media_path):
        return []

    try:
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]

        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(media_path, word_timestamps=True)
        words: list[dict[str, Any]] = []
        for seg in segments:
            for w in getattr(seg, "words", None) or []:
                token = str(getattr(w, "word", "")).strip()
                if not token:
                    continue
                sf = max(0, int(round(float(w.start) * FPS)))
                ef = max(sf + 1, int(round(float(w.end) * FPS)))
                words.append({"word": token, "startFrame": sf, "endFrame": ef})
        if words:
            return words
    except Exception:
        pass

    try:
        import whisper  # type: ignore[import-not-found]

        model = whisper.load_model("base")
        result = model.transcribe(media_path, word_timestamps=True)
        words = []
        for seg in result.get("segments") or []:
            for w in seg.get("words") or []:
                token = str(w.get("word", "")).strip()
                if not token:
                    continue
                sf = max(0, int(round(float(w.get("start", 0.0)) * FPS)))
                ef = max(sf + 1, int(round(float(w.get("end", 0.0)) * FPS)))
                words.append({"word": token, "startFrame": sf, "endFrame": ef})
        if words:
            return words
    except Exception:
        pass

    return []


def transcribe_or_align_base_video(
    base_video_fs: str,
    narration_text: str,
    base_dur_sec: float,
    explicit_captions: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Generate WordBoundary-style timestamps from baseVideo via Whisper or proportional alignment."""
    if isinstance(explicit_captions, list) and len(explicit_captions) > 0:
        return explicit_captions
    whisper_words = _try_whisper_word_timestamps(base_video_fs)
    if whisper_words:
        return whisper_words
    if narration_text and narration_text.strip():
        return align_text_to_duration(narration_text, base_dur_sec)
    return []


def write_json_atomic(path: str, payload: dict[str, Any]) -> None:
    """Write JSON atomically via a temporary file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def copy_file_atomic(src: str, dst: str) -> None:
    """Copy a file atomically via a temporary file in the destination folder."""
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp_dst = f"{dst}.tmp"
    shutil.copy2(src, tmp_dst)
    os.replace(tmp_dst, dst)


def is_rendered(paths: dict[str, str]) -> bool:
    """Check whether a valid non-empty MP4 output already exists."""
    return (
        os.path.isfile(paths["out_mp4"]) and os.path.getsize(paths["out_mp4"]) > 0
    ) or (
        os.path.isfile(paths["output"]) and os.path.getsize(paths["output"]) > 0
    )


def resolve_script_path(script_arg: str) -> str:
    """Resolve --script argument from an explicit path, filename, or video ID."""
    candidates = [
        script_arg,
        os.path.join(SCRIPTS_DIR, script_arg),
        os.path.join(SCRIPTS_DIR, f"{script_arg}.json"),
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError(
        f"Script not found: '{script_arg}'. Checked {', '.join(candidates)}"
    )


def list_scripts() -> int:
    """Print available scripts, schema type, and production/approval status."""
    os.makedirs(SCRIPTS_DIR, exist_ok=True)
    script_files = sorted(glob.glob(os.path.join(SCRIPTS_DIR, "*.json")))
    if not script_files:
        print("No .json files found in scripts/.")
        return 0

    print(f"{APP_NAME} — Available Scripts ({len(script_files)}):")
    for idx, script_path in enumerate(script_files, start=1):
        base_name = os.path.splitext(os.path.basename(script_path))[0]
        video_id = sanitize_video_id(base_name)
        paths = get_job_paths(video_id)

        status = "draft"
        if is_rendered(paths):
            status = "rendered"
        if os.path.isfile(paths["metadata"]):
            try:
                meta = load_metadata(paths["metadata"])
                if meta.get("status"):
                    status = str(meta["status"])
            except Exception:
                pass

        try:
            with open(script_path, "r", encoding="utf-8-sig") as sf:
                data = json.load(sf)
            hook = data.get("hookTitle", "<missing hookTitle>")
            kind = "scenes" if is_scene_based_script(data) else "legacy_slides"
            count = len(data.get("scenes") or data.get("slides") or [])
            print(
                f"  [{idx:02d}] {video_id} | status={status} | mode={kind}({count}) | {hook}"
            )
        except Exception as exc:
            print(f"  [{idx:02d}] {video_id} | status=invalid_json ({exc})")
    return 0


def _load_existing_metadata_if_present(metadata_path: str) -> dict[str, Any]:
    """Load existing metadata.json when present, validating that it is a JSON object."""
    if not os.path.isfile(metadata_path):
        return {}
    loaded = load_metadata(metadata_path)
    if not isinstance(loaded, dict):
        raise ValueError(
            f"Invalid metadata format in '{metadata_path}': expected JSON object"
        )
    return loaded


def _resolve_narration_for_job(
    data: dict[str, Any],
    script_path: str,
    video_id: str,
    base_video_rel: str | None,
    base_dur_sec: float,
    base_total_frames: int,
) -> tuple[dict[str, Any], int, list[dict[str, Any]], list[dict[str, Any]]]:
    """Resolve narration audio, frame count, word captions, and sentence captions."""
    keep_base_audio = bool(data.get("keepBaseAudio", True))
    narration_field = data.get("narration")
    is_explicit_human_audio = (
        isinstance(narration_field, dict) and narration_field.get("mode") == "human"
    )

    if base_video_rel is not None and keep_base_audio and not is_explicit_human_audio:
        narration_text = ""
        if isinstance(narration_field, str):
            narration_text = narration_field
        elif isinstance(narration_field, dict):
            narration_text = str(
                narration_field.get("text") or narration_field.get("transcript") or ""
            )
        elif isinstance(data.get("transcript"), str):
            narration_text = data["transcript"]

        base_video_fs = os.path.join(PUBLIC_DIR, *base_video_rel.split("/"))
        captions = transcribe_or_align_base_video(
            base_video_fs=base_video_fs,
            narration_text=narration_text,
            base_dur_sec=base_dur_sec,
            explicit_captions=data.get("captions"),
        )
        sentence_captions = data.get("sentenceCaptions") or []
        total_frames = base_total_frames
        narration_result = {
            "mode": "base_video_audio",
            "provider": "base_video",
            "hasNarration": len(captions) > 0,
            "audioRel": "",
            "audioJobPath": "",
            "audioPublicPath": "",
            "audioDurationSeconds": round(base_dur_sec, 3),
            "captions": captions,
            "sentenceCaptions": sentence_captions,
            "totalFrames": total_frames,
        }
        return narration_result, total_frames, captions, sentence_captions

    narration_result = process_narration(
        data=data,
        script_path=script_path,
        video_id=video_id,
        default_voice=DEFAULT_VOICE,
        jobs_dir=JOBS_DIR,
        public_dir=PUBLIC_DIR,
    )
    total_frames = int(narration_result["totalFrames"])
    captions = narration_result["captions"]
    sentence_captions = narration_result["sentenceCaptions"]
    if base_video_rel is not None and narration_result["mode"] == "none":
        total_frames = base_total_frames
        if (
            not captions
            and isinstance(data.get("transcript"), str)
            and data["transcript"].strip()
        ):
            captions = align_text_to_duration(data["transcript"], base_dur_sec)
    return narration_result, total_frames, captions, sentence_captions


def _build_props_payload(
    data: dict[str, Any],
    narration_result: dict[str, Any],
    timed_slides: list[dict[str, Any]],
    timed_scenes: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    sentence_captions: list[dict[str, Any]],
    duration_cfg: dict[str, Any] | None,
    actual_duration_seconds: float,
    enable_bg_music: bool,
    bg_music_file: str,
    bg_music_vol: float,
    base_video_rel: str | None,
    scene_mode: bool,
) -> dict[str, Any]:
    """Assemble the Remotion props.json payload from prepared script assets and timings."""
    branding = resolve_channel_branding(data)
    keep_base_audio = bool(data.get("keepBaseAudio", True))
    props: dict[str, Any] = {
        "hookTitle": data["hookTitle"],
        "channelName": branding["channelName"],
        "channelHandle": branding["channelHandle"],
        "channelTagline": branding["channelTagline"],
        "audioFileName": narration_result["audioRel"],
        "enableBgMusic": enable_bg_music,
        "bgMusicFileName": bg_music_file,
        "bgMusicVolume": bg_music_vol,
        "slides": timed_slides,
        "captions": captions,
    }
    if duration_cfg is not None:
        props["duration"] = duration_cfg
        props["actualDurationSeconds"] = actual_duration_seconds
    if data.get("template"):
        props["template"] = data["template"]
    if data.get("styleMode"):
        props["styleMode"] = data["styleMode"]
    if data.get("captionStyle"):
        props["captionStyle"] = data["captionStyle"]
    if data.get("captionPositionMode"):
        props["captionPositionMode"] = data["captionPositionMode"]
    if data.get("captionY") is not None:
        props["captionY"] = data["captionY"]
    if "captionBackdrop" in data:
        props["captionBackdrop"] = bool(data["captionBackdrop"])
    if base_video_rel is not None:
        props["baseVideo"] = base_video_rel
        props["keepBaseAudio"] = keep_base_audio
        if data.get("baseVideoScale") is not None:
            props["baseVideoScale"] = float(data["baseVideoScale"])
        if data.get("baseVideoOffsetY") is not None:
            props["baseVideoOffsetY"] = float(data["baseVideoOffsetY"])
    if data.get("sfxEvents"):
        props["sfxEvents"] = normalize_sfx_events(data["sfxEvents"])
    if data.get("audioConfig"):
        props["audioConfig"] = data["audioConfig"]
    if data.get("captionConfig"):
        props["captionConfig"] = data["captionConfig"]
    if sentence_captions:
        props["sentenceCaptions"] = sentence_captions
    if scene_mode:
        props["scenes"] = timed_scenes
    return props


def _build_prepared_metadata(
    prior_meta: dict[str, Any],
    video_id: str,
    script_path: str,
    paths: dict[str, str],
    data: dict[str, Any],
    scene_mode: bool,
    staged_thumb: str | None,
    duration_cfg: dict[str, Any] | None,
    actual_duration_seconds: float,
    pacing_info: dict[str, Any],
    narration_result: dict[str, Any],
    asset_validation: dict[str, Any] | None,
    total_frames: int,
    timed_scenes: list[dict[str, Any]],
    timed_slides: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    enable_bg_music: bool,
    preserve_post_render_status: bool,
    started_at: str | None,
) -> dict[str, Any]:
    """Merge prepared job fields onto existing metadata without clobbering approval records."""
    metadata = deepcopy(prior_meta)
    prior_status = metadata.get("status")
    resolved_started_at = (
        started_at
        or metadata.get("startedAt")
        or datetime.now(timezone.utc).isoformat()
    )
    duration_variance = (
        round(
            actual_duration_seconds - float(duration_cfg["targetDurationSeconds"]),
            2,
        )
        if duration_cfg is not None
        else None
    )

    if preserve_post_render_status and prior_status in POST_RENDER_OR_APPROVAL_STATUSES:
        next_status = prior_status
    else:
        next_status = "assets_ready"
        metadata.pop("error", None)
        metadata.pop("failedAt", None)

    metadata.update(
        {
            "videoId": video_id,
            "scriptPath": script_path,
            "status": next_status,
            "startedAt": resolved_started_at,
            "propsPath": paths["props"],
            "outputPath": paths["output"],
            "outPath": paths["out_mp4"],
            "qcReportPath": paths["qc_report"],
            "logPath": paths["log"],
            "schemaMode": "scenes" if scene_mode else "legacy_slides",
            "template": data.get("template", "code_tutorial"),
            "thumbnailPath": staged_thumb,
            "durationMode": duration_cfg["mode"] if duration_cfg else None,
            "targetDurationSeconds": duration_cfg["targetDurationSeconds"]
            if duration_cfg
            else None,
            "minimumDurationSeconds": duration_cfg["minimumDurationSeconds"]
            if duration_cfg
            else None,
            "maximumDurationSeconds": duration_cfg["maximumDurationSeconds"]
            if duration_cfg
            else None,
            "actualDurationSeconds": actual_duration_seconds,
            "durationVarianceSeconds": duration_variance,
            "pacing": pacing_info,
            "narration": {
                "mode": narration_result["mode"],
                "provider": narration_result["provider"],
                "audioPath": narration_result["audioJobPath"],
                "audioStaticPath": narration_result["audioRel"],
                "durationSeconds": narration_result["audioDurationSeconds"],
            },
            "assetValidation": asset_validation,
            "totalFrames": total_frames,
            "durationSeconds": actual_duration_seconds,
            "sceneCount": len(timed_scenes) if scene_mode else 0,
            "slideCount": len(timed_slides),
            "captionCount": len(captions),
            "enableBgMusic": enable_bg_music,
        }
    )
    return metadata


def prepare_job_props(
    script_path: str,
    disable_music: bool = False,
    strict_assets: bool = False,
    video_id_override: str | None = None,
    storyboard: bool = False,
    logger: logging.Logger | None = None,
    preserve_existing_metadata: bool = True,
    preserve_post_render_status: bool = True,
    started_at: str | None = None,
) -> dict[str, Any]:
    """Prepare staged assets, narration, timings, and props.json without triggering a render."""
    base_name = os.path.splitext(os.path.basename(script_path))[0]
    video_id = sanitize_video_id(video_id_override or base_name)
    paths = get_job_paths(video_id)

    prior_meta: dict[str, Any] = {}
    if preserve_existing_metadata:
        prior_meta = _load_existing_metadata_if_present(paths["metadata"])

    if storyboard:
        prior_meta = apply_storyboard_transition(prior_meta, "storyboard_preparing")

    with open(script_path, "r", encoding="utf-8-sig") as f:
        raw_data = json.load(f)
    data = apply_template_defaults(validate_script_data(raw_data, script_path))
    scene_mode = is_scene_based_script(data)

    os.makedirs(paths["job_dir"], exist_ok=True)
    os.makedirs(paths["public_job_dir"], exist_ok=True)

    owns_logger = logger is None
    log_handler: logging.FileHandler | None = None
    if logger is None:
        logger, log_handler = _create_job_logger(video_id, paths["log"])

    try:
        if storyboard and prior_meta:
            write_json_atomic(paths["metadata"], prior_meta)

        asset_validation: dict[str, Any] | None = None
        staged_scenes: list[dict[str, Any]] = []
        if scene_mode:
            staged_scenes, asset_validation = stage_scene_assets(
                scenes=data["scenes"],
                script_path=script_path,
                video_id=video_id,
                jobs_dir=JOBS_DIR,
                public_dir=PUBLIC_DIR,
                strict_assets=strict_assets,
            )

        staged_thumb = stage_thumbnail_asset(
            data=data,
            script_path=script_path,
            video_id=video_id,
            jobs_dir=JOBS_DIR,
        )

        base_video_rel: str | None = None
        base_dur_sec = 0.0
        base_total_frames = 0
        raw_base_video = data.get("baseVideo")
        if isinstance(raw_base_video, str) and raw_base_video.strip():
            base_video_rel, base_dur_sec, base_total_frames = resolve_base_video(
                raw_base_video=raw_base_video,
                script_path=script_path,
                video_id=video_id,
            )

        narration_result, total_frames, captions, sentence_captions = (
            _resolve_narration_for_job(
                data=data,
                script_path=script_path,
                video_id=video_id,
                base_video_rel=base_video_rel,
                base_dur_sec=base_dur_sec,
                base_total_frames=base_total_frames,
            )
        )

        duration_cfg = resolve_duration_config(data)
        timed_slides: list[dict[str, Any]] = []
        timed_scenes: list[dict[str, Any]] = []
        if scene_mode:
            timed_scenes, total_frames = compute_intelligent_scene_timings(
                staged_scenes, total_frames, captions=captions, fps=FPS
            )
            caption_cfg = data.get("captionConfig") or {}
            if caption_cfg.get("mode") == "sentence" and not sentence_captions:
                sentence_captions = build_sentence_captions_from_words(captions)
        else:
            raw_slides = data.get("slides") or [
                {"badge": data["hookTitle"], "motion": "none"}
            ]
            timed_slides = build_timed_slides(raw_slides, total_frames)

        actual_duration_seconds = round(total_frames / FPS, 2)
        word_count = (
            len(captions)
            if captions
            else sum(len(str(sc.get("text") or "").split()) for sc in sentence_captions)
        )
        pacing_info = analyze_narration_pacing(
            word_count, float(narration_result.get("audioDurationSeconds") or 0.0)
        )

        enable_bg_music, bg_music_file, bg_music_vol = resolve_bg_music(
            data, disable_music
        )

        props = _build_props_payload(
            data=data,
            narration_result=narration_result,
            timed_slides=timed_slides,
            timed_scenes=timed_scenes,
            captions=captions,
            sentence_captions=sentence_captions,
            duration_cfg=duration_cfg,
            actual_duration_seconds=actual_duration_seconds,
            enable_bg_music=enable_bg_music,
            bg_music_file=bg_music_file,
            bg_music_vol=bg_music_vol,
            base_video_rel=base_video_rel,
            scene_mode=scene_mode,
        )
        write_json_atomic(paths["props"], props)

        metadata = _build_prepared_metadata(
            prior_meta=prior_meta,
            video_id=video_id,
            script_path=script_path,
            paths=paths,
            data=data,
            scene_mode=scene_mode,
            staged_thumb=staged_thumb,
            duration_cfg=duration_cfg,
            actual_duration_seconds=actual_duration_seconds,
            pacing_info=pacing_info,
            narration_result=narration_result,
            asset_validation=asset_validation,
            total_frames=total_frames,
            timed_scenes=timed_scenes,
            timed_slides=timed_slides,
            captions=captions,
            enable_bg_music=enable_bg_music,
            preserve_post_render_status=preserve_post_render_status,
            started_at=started_at,
        )
        if storyboard:
            metadata = apply_storyboard_transition(
                metadata,
                "storyboard_ready",
                props_path=paths["props"],
            )
            metadata["storyboard"]["scriptSha256"] = _sha256_file(script_path)
            metadata["storyboard"]["propsSha256"] = _canonical_props_sha256(props)
            metadata["storyboard"]["inputAssetHashes"] = _compute_script_input_asset_hashes(
                data, script_path
            )

        write_json_atomic(paths["metadata"], metadata)
        logger.info("Prepared job props for '%s' (%d frames)", video_id, total_frames)

        return {
            "videoId": video_id,
            "scriptPath": script_path,
            "paths": paths,
            "data": data,
            "props": props,
            "metadata": metadata,
            "assetValidation": asset_validation,
            "narrationResult": narration_result,
            "pacing": pacing_info,
            "totalFrames": total_frames,
            "sceneMode": scene_mode,
        }
    finally:
        if owns_logger and log_handler is not None and logger is not None:
            logger.removeHandler(log_handler)
            log_handler.close()


def _execute_remotion_render_and_qc(
    *,
    video_id: str,
    paths: dict[str, str],
    props: dict[str, Any],
    metadata: dict[str, Any],
    asset_validation: dict[str, Any] | None,
    has_narration: bool,
    audio_duration_seconds: float | None,
    pacing_info: dict[str, Any] | None,
    idx: int,
    total: int,
    concurrency: int,
    retries: int,
    prod_t0: float,
    logger: logging.Logger,
) -> tuple[bool, dict[str, Any]]:
    """Run the existing Remotion render, QC gate, and post-render awaiting_approval transition."""
    # Render via Remotion with safe retries
    metadata["status"] = "rendering"
    write_json_atomic(paths["metadata"], metadata)

    cmd = [
        "npx.cmd" if os.name == "nt" else "npx",
        "remotion",
        "render",
        "TechShort",
        paths["output_tmp"],
        f"--props={paths['props']}",
        f"--concurrency={concurrency}",
    ]

    render_log = ""
    render_t0 = time.monotonic()
    attempts = max(1, 1 + max(0, retries))
    last_err: Exception | None = None

    for attempt in range(1, attempts + 1):
        if os.path.exists(paths["output_tmp"]):
            os.remove(paths["output_tmp"])
        print(f"[{idx}/{total}] Rendering {video_id} -> {paths['out_mp4']} (attempt {attempt}/{attempts})...")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        render_log = (proc.stdout or "") + "\n" + (proc.stderr or "")
        if proc.stdout:
            print(proc.stdout.rstrip())
        if proc.stderr:
            print(proc.stderr.rstrip(), file=sys.stderr)

        if proc.returncode == 0 and os.path.isfile(paths["output_tmp"]) and os.path.getsize(paths["output_tmp"]) > 0:
            last_err = None
            break

        last_err = RuntimeError(f"Remotion render exited with code {proc.returncode}")
        logger.warning("Render attempt %d/%d failed: %s", attempt, attempts, last_err)
        if attempt < attempts:
            time.sleep(3)

    render_elapsed = round(time.monotonic() - render_t0, 2)
    if last_err is not None:
        raise last_err

    os.replace(paths["output_tmp"], paths["output"])
    copy_file_atomic(paths["output"], paths["out_mp4"])

    metadata["status"] = "rendered"
    metadata["renderedAt"] = datetime.now(timezone.utc).isoformat()
    metadata["outputBytes"] = os.path.getsize(paths["output"])
    metadata["renderDurationSeconds"] = render_elapsed
    write_json_atomic(paths["metadata"], metadata)
    logger.info("Render finished in %.2fs (%d bytes)", render_elapsed, metadata["outputBytes"])

    # Quality Control Gate
    qc_result = run_quality_checks(
        mp4_path=paths["output"],
        props=props,
        asset_validation=asset_validation,
        has_narration=has_narration,
        render_log=render_log,
        has_props_json=True,
        has_render_log=True,
        approval_status="pending",
        audio_duration_seconds=audio_duration_seconds,
        pacing_info=pacing_info,
    )
    write_qc_report(paths["qc_report"], qc_result)
    metadata["qualityControl"] = qc_result
    metadata["productionReadinessChecklist"] = qc_result.get("productionReadinessChecklist")
    metadata["productionDurationSeconds"] = round(time.monotonic() - prod_t0, 2)

    if not qc_result["passed"]:
        metadata["status"] = "quality_check_failed"
        metadata["error"] = "; ".join(qc_result["errors"])
        write_json_atomic(paths["metadata"], metadata)
        logger.error("QC FAILED (%s): %s", qc_result["status"], metadata["error"])
        print(
            f"[{idx}/{total}] QC FAILED for {video_id}: {metadata['error']}",
            file=sys.stderr,
        )
        return False, metadata

    metadata["status"] = "quality_check_passed"
    write_json_atomic(paths["metadata"], metadata)
    logger.info("QC status=%s", qc_result["status"])

    # Transition to awaiting_approval (never auto-publish)
    metadata["status"] = "awaiting_approval"
    metadata["approval"] = {
        "decision": "pending",
        "autoPublish": False,
    }
    write_json_atomic(paths["metadata"], metadata)
    logger.info("Job '%s' transitioned to awaiting_approval", video_id)
    print(
        f"[{idx}/{total}] QC {qc_result['status'].upper()} -> {video_id} is now 'awaiting_approval'."
    )
    return True, metadata


def _collect_staged_props_asset_errors(props: dict[str, Any]) -> list[str]:
    """Verify every staged asset referenced by props.json exists and is non-empty."""
    rels: list[str] = []
    for key in ("audioFileName", "baseVideo"):
        val = props.get(key)
        if isinstance(val, str) and val.strip():
            rels.append(val.strip())
    if props.get("enableBgMusic"):
        bg = props.get("bgMusicFileName")
        if isinstance(bg, str) and bg.strip():
            rels.append(bg.strip())
    for slide in props.get("slides") or []:
        if isinstance(slide, dict) and isinstance(slide.get("mediaSrc"), str) and slide["mediaSrc"].strip():
            rels.append(slide["mediaSrc"].strip())
    for scene in props.get("scenes") or []:
        if not isinstance(scene, dict) or scene.get("missingAsset"):
            continue
        src_val = scene.get("src")
        if isinstance(src_val, str) and src_val.strip():
            rels.append(src_val.strip())
    for ev in props.get("sfxEvents") or []:
        if isinstance(ev, dict) and isinstance(ev.get("file"), str) and ev["file"].strip():
            rels.append(ev["file"].strip())

    errors: list[str] = []
    for raw_rel in sorted(set(rels)):
        clean_rel = raw_rel.lstrip("/\\").replace("\\", "/")
        fs_path = os.path.join(PUBLIC_DIR, *clean_rel.split("/"))
        if not os.path.isfile(fs_path):
            errors.append(f"Missing staged asset in public/: '{fs_path}'")
        elif os.path.getsize(fs_path) <= 0:
            errors.append(f"Empty staged asset in public/: '{fs_path}'")
    return errors


def _resolve_narration_qc_fields(
    props: dict[str, Any], metadata: dict[str, Any]
) -> tuple[bool, float | None]:
    """Reconstruct QC narration parameters from prepared props and metadata."""
    narration_meta = metadata.get("narration") if isinstance(metadata.get("narration"), dict) else {}
    mode = str(narration_meta.get("mode") or "")
    if mode in {"ai", "human"}:
        has_narration = True
    elif mode == "base_video_audio":
        has_narration = len(props.get("captions") or []) > 0
    else:
        has_narration = bool(props.get("audioFileName"))
    audio_duration_seconds = float(narration_meta.get("durationSeconds") or 0.0) or None
    return has_narration, audio_duration_seconds


def _sync_storyboard_state_in_metadata(
    paths: dict[str, str],
    target_status: str,
    *,
    notes: str | None = None,
) -> dict[str, Any] | None:
    """Safely transition metadata['storyboard'] without altering post-render/approval fields."""
    if not os.path.isfile(paths["metadata"]):
        return None
    meta = _load_existing_metadata_if_present(paths["metadata"])
    if not meta:
        return None
    sb_status = get_storyboard_state(meta).get("status", "not_started")
    if target_status == "storyboard_approved" and sb_status == "changes_requested":
        meta = apply_storyboard_transition(
            meta, "storyboard_ready", notes=notes, props_path=paths["props"]
        )
    elif sb_status == "not_started" and target_status == "storyboard_approved":
        meta = apply_storyboard_transition(
            meta, "storyboard_ready", notes=notes, props_path=paths["props"]
        )
    meta = apply_storyboard_transition(
        meta, target_status, notes=notes, props_path=paths["props"]
    )
    write_json_atomic(paths["metadata"], meta)
    return meta


def _invalidate_storyboard_approval(paths: dict[str, str], reason: str) -> None:
    """Invalidate any prior storyboard approval in review JSON and metadata on drift."""
    now_iso = datetime.now(timezone.utc).isoformat()
    if os.path.isfile(paths["metadata"]):
        meta = _load_existing_metadata_if_present(paths["metadata"])
        if meta:
            sb_status = get_storyboard_state(meta).get("status")
            if sb_status == "storyboard_approved":
                meta = apply_storyboard_transition(
                    meta,
                    "storyboard_ready",
                    notes=reason,
                    props_path=paths["props"],
                    timestamp=now_iso,
                )
                write_json_atomic(paths["metadata"], meta)

    review_path = os.path.join(paths["job_dir"], "storyboard_review.json")
    if os.path.isfile(review_path):
        try:
            with open(review_path, "r", encoding="utf-8-sig") as f:
                review = json.load(f)
        except Exception:
            return
        if isinstance(review, dict) and (
            review.get("decision") == "approved" or review.get("approval") is not None
        ):
            review["decision"] = "awaiting_review"
            review["approval"] = None
            review["reviewRound"] = int(review.get("reviewRound") or 1) + 1
            review["invalidatedReason"] = reason
            review["invalidatedAt"] = now_iso
            review["updatedAt"] = now_iso
            for scene in review.get("scenes") or []:
                if isinstance(scene, dict):
                    scene["verdict"] = "pending"
                    scene["updatedAt"] = now_iso
            write_json_atomic(review_path, review)


def _storyboard_inputs_need_refresh(
    *,
    script_path: str,
    paths: dict[str, str],
    metadata: dict[str, Any],
    disable_music: bool,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Determine if script/props/assets changed so TTS/prep refresh is actually required."""
    if not os.path.isfile(paths["props"]):
        return True, "props.json missing", None
    try:
        with open(paths["props"], "r", encoding="utf-8-sig") as f:
            props = json.load(f)
    except Exception as exc:
        return True, f"corrupt props.json: {exc}", None
    if not isinstance(props, dict):
        return True, "invalid props.json payload", None

    sb = metadata.get("storyboard")
    if not isinstance(sb, dict) or sb.get("status", "not_started") == "not_started":
        return True, "storyboard state not yet prepared", None

    current_script_hash = _sha256_file(script_path)
    if sb.get("scriptSha256") != current_script_hash:
        return True, "script file changed since last storyboard preparation", None

    if sb.get("propsSha256") != _canonical_props_sha256(props):
        return True, "props.json changed since last storyboard preparation", None

    try:
        with open(script_path, "r", encoding="utf-8-sig") as f:
            raw_data = json.load(f)
        data = apply_template_defaults(validate_script_data(raw_data, script_path))
    except Exception as exc:
        return True, f"unable to validate script inputs: {exc}", None

    if sb.get("inputAssetHashes") != _compute_script_input_asset_hashes(data, script_path):
        return True, "input media asset changed since last storyboard preparation", None

    music_enabled, _, _ = resolve_bg_music(data, disable_music)
    if bool(props.get("enableBgMusic")) != bool(music_enabled):
        return True, "background music configuration changed", None

    asset_errors = _collect_staged_props_asset_errors(props)
    if asset_errors:
        return True, asset_errors[0], None

    return False, "", props


def _preview_dimensions() -> dict[str, Any]:
    return {
        "width": max(1, int(round(1080 * DEFAULT_PREVIEW_SCALE))),
        "height": max(1, int(round(1920 * DEFAULT_PREVIEW_SCALE))),
        "scale": DEFAULT_PREVIEW_SCALE,
        "imageFormat": DEFAULT_IMAGE_FORMAT,
    }


def validate_storyboard_for_render(
    *,
    video_id: str,
    script_path: str,
    paths: dict[str, str],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Verify full pre-render integrity (script, props, assets, cache, manifest, approval)."""
    if not os.path.isfile(script_path):
        reason = f"Script file not found: '{script_path}'"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)
    if not os.path.isfile(paths["metadata"]):
        reason = f"Metadata not found: '{paths['metadata']}'"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)
    if not os.path.isfile(paths["props"]):
        reason = f"Prepared props.json not found: '{paths['props']}'"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    meta = load_metadata(paths["metadata"])
    deliverable_block = check_protected_storyboard_deliverables(paths, meta)
    if deliverable_block:
        raise StoryboardValidationError(f"Protected job deliverables exist: {deliverable_block}")

    sb = get_storyboard_state(meta)
    try:
        with open(paths["props"], "r", encoding="utf-8-sig") as f:
            props = json.load(f)
    except Exception as exc:
        reason = f"Corrupt props.json: {exc}"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason) from exc
    if not isinstance(props, dict):
        reason = "Invalid props.json object"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    current_script_hash = _sha256_file(script_path)
    if sb.get("scriptSha256") != current_script_hash:
        reason = "Script SHA-256 mismatch since storyboard preparation"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    with open(script_path, "r", encoding="utf-8-sig") as f:
        raw_data = json.load(f)
    data = apply_template_defaults(validate_script_data(raw_data, script_path))
    if sb.get("inputAssetHashes") != _compute_script_input_asset_hashes(data, script_path):
        reason = "Raw script media assets changed since storyboard preparation"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    current_props_hash = _canonical_props_sha256(props)
    if sb.get("propsSha256") != current_props_hash:
        reason = "props.json SHA-256 mismatch since storyboard preparation"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    staged_errors = _collect_staged_props_asset_errors(props)
    if staged_errors:
        reason = f"Staged asset check failed: {staged_errors[0]}"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    dims = _preview_dimensions()
    cache_key, source_hashes, asset_errors = compute_preview_cache_key(
        props,
        DEFAULT_COMPOSITION_ID,
        dims,
        project_root=".",
        public_dir=PUBLIC_DIR,
    )
    if asset_errors:
        reason = f"Preview cache asset error: {asset_errors[0]}"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    targets = extract_preview_targets(props, image_format=DEFAULT_IMAGE_FORMAT)
    manifest_path = os.path.join(paths["job_dir"], "preview_manifest.json")
    previews_dir = os.path.join(paths["job_dir"], "previews")
    cache_ok, _, cache_reason = is_preview_cache_valid(
        manifest_path,
        cache_key,
        source_hashes,
        targets,
        dims,
        previews_dir,
    )
    if not cache_ok:
        reason = f"Preview cache invalidated: {cache_reason}"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    try:
        manifest, manifest_sha256, _ = verify_manifest_and_previews(paths["job_dir"], video_id)
    except StoryboardServerError as exc:
        reason = f"Preview manifest verification failed: {exc}"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason) from exc

    review_path = os.path.join(paths["job_dir"], "storyboard_review.json")
    if not os.path.isfile(review_path):
        raise StoryboardValidationError("Storyboard has not been reviewed or approved yet")
    try:
        with open(review_path, "r", encoding="utf-8-sig") as f:
            review = json.load(f)
    except Exception as exc:
        raise StoryboardValidationError(f"Corrupt storyboard_review.json: {exc}") from exc

    if not isinstance(review, dict) or review.get("videoId") != video_id:
        raise StoryboardValidationError("Invalid storyboard_review.json payload")
    if review.get("previewManifestHash") != manifest_sha256:
        reason = "Storyboard review manifest hash is stale relative to preview_manifest.json"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)
    if review.get("decision") != "approved":
        raise StoryboardValidationError(
            f"Storyboard is not approved (decision='{review.get('decision')}')"
        )

    approval = review.get("approval")
    if (
        not isinstance(approval, dict)
        or approval.get("approvedManifestHash") != manifest_sha256
        or not isinstance(approval.get("approvedAt"), str)
        or not approval["approvedAt"].strip()
        or not isinstance(approval.get("approvedBy"), str)
        or not approval["approvedBy"].strip()
    ):
        reason = "Storyboard approval record is missing, incomplete, or mismatched"
        _invalidate_storyboard_approval(paths, reason)
        raise StoryboardValidationError(reason)

    manifest_pairs = [
        (s.get("sceneId"), s.get("sceneIndex")) for s in (manifest.get("scenes") or [])
    ]
    review_scenes = review.get("scenes")
    if not isinstance(review_scenes, list) or len(review_scenes) != len(manifest_pairs) or not review_scenes:
        raise StoryboardValidationError("Storyboard review scene list does not match preview manifest")
    for expected_pair, rev_scene in zip(manifest_pairs, review_scenes):
        if (
            not isinstance(rev_scene, dict)
            or (rev_scene.get("sceneId"), rev_scene.get("sceneIndex")) != expected_pair
        ):
            raise StoryboardValidationError("Storyboard review scene ordering mismatch")
        if rev_scene.get("verdict") != "accepted":
            raise StoryboardValidationError(
                f"Scene '{rev_scene.get('sceneId')}' verdict is '{rev_scene.get('verdict')}' (must be 'accepted')"
            )

    updated_meta = _sync_storyboard_state_in_metadata(
        paths,
        "storyboard_approved",
        notes=f"Approved manifest {manifest_sha256[:12]}",
    )
    return props, (updated_meta or meta)


def _await_storyboard_review(
    *,
    video_id: str,
    paths: dict[str, str],
    storyboard_port: int,
    open_browser: bool,
    logger: logging.Logger,
) -> tuple[bool, str]:
    """Start local StoryboardHTTPServer and wait until approved or interrupted."""
    server = create_storyboard_server(
        port=storyboard_port,
        jobs_dir=JOBS_DIR,
        default_job_id=video_id,
        host=LOCAL_HOST,
    )
    actual_port = server.server_port
    url = f"http://{LOCAL_HOST}:{actual_port}/?job={video_id}"
    print(f"Storyboard review URL: {url}", flush=True)
    logger.info("Storyboard review server listening at %s", url)

    server_thread = threading.Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.25},
        daemon=True,
    )
    server_thread.start()

    if open_browser:
        threading.Thread(
            target=webbrowser.open,
            args=(url,),
            kwargs={"new": 2},
            daemon=True,
        ).start()

    review_path = os.path.join(paths["job_dir"], "storyboard_review.json")
    last_decision: str | None = None
    try:
        while True:
            if os.path.isfile(review_path):
                try:
                    with open(review_path, "r", encoding="utf-8-sig") as f:
                        review = json.load(f)
                except Exception:
                    review = None
                if isinstance(review, dict):
                    decision = str(review.get("decision") or "")
                    if decision != last_decision:
                        last_decision = decision
                        if decision == "revision_requested":
                            _sync_storyboard_state_in_metadata(
                                paths,
                                "changes_requested",
                                notes="Reviewer requested scene changes in storyboard UI",
                            )
                        elif decision == "awaiting_review":
                            _sync_storyboard_state_in_metadata(
                                paths,
                                "storyboard_ready",
                                notes="Awaiting storyboard approval",
                            )
                    approval = review.get("approval")
                    if (
                        decision == "approved"
                        and isinstance(approval, dict)
                        and approval.get("approvedManifestHash")
                    ):
                        return True, "approved"
            time.sleep(0.25)
    except KeyboardInterrupt:
        print("\nStoryboard review cancelled by user; full MP4 render aborted.", flush=True)
        logger.info("Storyboard review interrupted by user for '%s'", video_id)
        return False, "cancelled"
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=5.0)


def _run_storyboard_render_flow(
    *,
    video_id: str,
    script_path: str,
    paths: dict[str, str],
    idx: int,
    total: int,
    disable_music: bool,
    strict_assets: bool,
    concurrency: int,
    retries: int,
    storyboard_port: int,
    open_browser: bool,
    prepare_only: bool,
    started_at: str,
    prod_t0: float,
    logger: logging.Logger,
) -> tuple[bool, bool]:
    """Orchestrate pre-render storyboard prep, previews, interactive review, gate, and render."""
    existing_meta = _load_existing_metadata_if_present(paths["metadata"])
    need_refresh, refresh_reason, existing_props = _storyboard_inputs_need_refresh(
        script_path=script_path,
        paths=paths,
        metadata=existing_meta,
        disable_music=disable_music,
    )

    if need_refresh:
        logger.info("Preparing storyboard job '%s' (%s)", video_id, refresh_reason)
        if existing_meta:
            _invalidate_storyboard_approval(paths, f"Input change detected: {refresh_reason}")
        prep = prepare_job_props(
            script_path=script_path,
            disable_music=disable_music,
            strict_assets=strict_assets,
            video_id_override=video_id,
            storyboard=True,
            logger=logger,
            preserve_existing_metadata=True,
            preserve_post_render_status=False,
            started_at=started_at,
        )
        props = prep["props"]
        metadata = prep["metadata"]
    else:
        logger.info("Reusing prepared props and TTS audio for '%s' (inputs unchanged)", video_id)
        props = existing_props or {}
        metadata = existing_meta

    manifest = generate_storyboard_previews(
        video_id,
        jobs_dir=JOBS_DIR,
        public_dir=PUBLIC_DIR,
        project_root=".",
        force=need_refresh,
        script_path=script_path,
    )
    if manifest.get("status") != "generated":
        raise PreviewGenerationError(
            f"Storyboard preview generation incomplete for '{video_id}' (status={manifest.get('status')})"
        )

    _, _, manifest_hash, _, _ = load_or_sync_review(video_id, jobs_dir=JOBS_DIR)
    logger.info(
        "Storyboard previews ready for '%s' (%d scenes, manifest=%s)",
        video_id,
        len(manifest.get("scenes") or []),
        manifest_hash[:12],
    )

    if prepare_only:
        print(
            f"[{idx}/{total}] Storyboard prepared for {video_id} ({len(manifest.get('scenes') or [])} previews)."
        )
        return True, True

    try:
        props, metadata = validate_storyboard_for_render(
            video_id=video_id,
            script_path=script_path,
            paths=paths,
        )
    except StoryboardValidationError as exc:
        logger.info("Storyboard approval required for '%s': %s", video_id, exc)
        approved_ok, wait_status = _await_storyboard_review(
            video_id=video_id,
            paths=paths,
            storyboard_port=storyboard_port,
            open_browser=open_browser,
            logger=logger,
        )
        if not approved_ok:
            return (True, True) if wait_status == "cancelled" else (False, False)

        # Final pre-render integrity gate immediately before Remotion MP4 render
        props, metadata = validate_storyboard_for_render(
            video_id=video_id,
            script_path=script_path,
            paths=paths,
        )

    has_narration, audio_duration_seconds = _resolve_narration_qc_fields(props, metadata)
    ok, _ = _execute_remotion_render_and_qc(
        video_id=video_id,
        paths=paths,
        props=props,
        metadata=metadata,
        asset_validation=metadata.get("assetValidation"),
        has_narration=has_narration,
        audio_duration_seconds=audio_duration_seconds,
        pacing_info=metadata.get("pacing"),
        idx=idx,
        total=total,
        concurrency=concurrency,
        retries=retries,
        prod_t0=prod_t0,
        logger=logger,
    )
    return ok, False


def render_single_script(
    script_path: str,
    idx: int,
    total: int,
    force: bool = False,
    disable_music: bool = False,
    strict_assets: bool = False,
    concurrency: int = 2,
    retries: int = 0,
    video_id_override: str | None = None,
    *,
    storyboard: bool = False,
    storyboard_port: int = DEFAULT_STORYBOARD_PORT,
    open_browser: bool = True,
    storyboard_prepare_only: bool = False,
) -> tuple[bool, bool]:
    """Render one script (legacy or scene-based) in an isolated job workspace."""
    base_name = os.path.splitext(os.path.basename(script_path))[0]
    video_id = sanitize_video_id(video_id_override or base_name)
    paths = get_job_paths(video_id)

    if storyboard:
        existing_meta = _load_existing_metadata_if_present(paths["metadata"])
        protected_reason = check_protected_storyboard_deliverables(paths, existing_meta)
        if protected_reason:
            print(
                f"[{idx}/{total}] Refusing storyboard mode for '{video_id}': {protected_reason}. "
                f"Existing outputs and approval records are protected.",
                file=sys.stderr,
            )
            return False, False
    elif not force and is_rendered(paths):
        # Ensure output exists in both jobs/<id>/output.mp4 and out/<id>.mp4 if one was removed
        if os.path.isfile(paths["output"]) and not os.path.isfile(paths["out_mp4"]):
            copy_file_atomic(paths["output"], paths["out_mp4"])
        elif os.path.isfile(paths["out_mp4"]) and not os.path.isfile(paths["output"]):
            copy_file_atomic(paths["out_mp4"], paths["output"])
        print(
            f"[{idx}/{total}] Skipping {paths['out_mp4']} (already exists; use --force to re-render)"
        )
        return True, True

    os.makedirs(paths["job_dir"], exist_ok=True)
    os.makedirs(paths["public_job_dir"], exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    logger, log_handler = _create_job_logger(video_id, paths["log"])
    prod_t0 = time.monotonic()

    # Detect interrupted prior run
    prior_meta_raw = _load_existing_metadata_if_present(paths["metadata"])
    prior_status = prior_meta_raw.get("status") if prior_meta_raw else None
    if prior_status in {"preparing", "assets_ready", "rendering"}:
        logger.warning(
            "Recovering interrupted job '%s' from previous status '%s'",
            video_id,
            prior_status,
        )
        print(f"  [RESUME] Recovering interrupted job '{video_id}' (was '{prior_status}')")
    if os.path.exists(paths["output_tmp"]):
        os.remove(paths["output_tmp"])

    started_at = (
        str(prior_meta_raw.get("startedAt") or "")
        if storyboard and prior_meta_raw and prior_meta_raw.get("startedAt")
        else datetime.now(timezone.utc).isoformat()
    )
    if storyboard and prior_meta_raw:
        metadata = deepcopy(prior_meta_raw)
    else:
        prior_storyboard = (
            deepcopy(prior_meta_raw["storyboard"])
            if prior_meta_raw and isinstance(prior_meta_raw.get("storyboard"), dict)
            else None
        )
        metadata = {
            "videoId": video_id,
            "scriptPath": script_path,
            "status": "draft",
            "startedAt": started_at,
            "propsPath": paths["props"],
            "outputPath": paths["output"],
            "outPath": paths["out_mp4"],
            "qcReportPath": paths["qc_report"],
            "logPath": paths["log"],
        }
        if prior_storyboard is not None:
            metadata["storyboard"] = prior_storyboard
        write_json_atomic(paths["metadata"], metadata)
    logger.info("Starting job '%s' from script '%s' (storyboard=%s)", video_id, script_path, storyboard)

    try:
        if storyboard:
            return _run_storyboard_render_flow(
                video_id=video_id,
                script_path=script_path,
                paths=paths,
                idx=idx,
                total=total,
                disable_music=disable_music,
                strict_assets=strict_assets,
                concurrency=concurrency,
                retries=retries,
                storyboard_port=storyboard_port,
                open_browser=open_browser,
                prepare_only=storyboard_prepare_only,
                started_at=started_at,
                prod_t0=prod_t0,
                logger=logger,
            )

        prep = prepare_job_props(
            script_path=script_path,
            disable_music=disable_music,
            strict_assets=strict_assets,
            video_id_override=video_id,
            storyboard=False,
            logger=logger,
            preserve_existing_metadata=True,
            preserve_post_render_status=False,
            started_at=started_at,
        )
        props = prep["props"]
        metadata = prep["metadata"]
        asset_validation = prep["assetValidation"]
        narration_result = prep["narrationResult"]
        pacing_info = prep["pacing"]
        total_frames = prep["totalFrames"]
        logger.info("Assets staged; starting Remotion render (%d frames)", total_frames)

        ok, metadata = _execute_remotion_render_and_qc(
            video_id=video_id,
            paths=paths,
            props=props,
            metadata=metadata,
            asset_validation=asset_validation,
            has_narration=bool(narration_result["hasNarration"]),
            audio_duration_seconds=float(narration_result.get("audioDurationSeconds") or 0.0) or None,
            pacing_info=pacing_info,
            idx=idx,
            total=total,
            concurrency=concurrency,
            retries=retries,
            prod_t0=prod_t0,
            logger=logger,
        )
        return ok, False

    except Exception as exc:
        if os.path.exists(paths["output_tmp"]):
            os.remove(paths["output_tmp"])
        if os.path.isfile(paths["metadata"]):
            latest_meta = _load_existing_metadata_if_present(paths["metadata"])
            if latest_meta:
                metadata = latest_meta
        metadata.update(
            {
                "status": "failed",
                "failedAt": datetime.now(timezone.utc).isoformat(),
                "productionDurationSeconds": round(time.monotonic() - prod_t0, 2),
                "error": str(exc),
            }
        )
        write_json_atomic(paths["metadata"], metadata)
        logger.exception("Job '%s' failed: %s", video_id, exc)
        print(f"[{idx}/{total}] FAILED {video_id}: {exc}", file=sys.stderr)
        return False, False
    finally:
        logger.removeHandler(log_handler)
        log_handler.close()


def batch_render(
    script_arg: str | None = None,
    force: bool = False,
    disable_music: bool = False,
    strict_assets: bool = False,
    concurrency: int = 2,
    retries: int = 0,
    *,
    storyboard: bool = False,
    storyboard_port: int = DEFAULT_STORYBOARD_PORT,
    open_browser: bool = True,
    storyboard_prepare_only: bool = False,
) -> int:
    """Render one targeted script or all scripts in scripts/*.json."""
    if storyboard and not script_arg:
        print(
            "Error: --storyboard mode requires --script <path> to avoid blocking batch runs.",
            file=sys.stderr,
        )
        return 1

    os.makedirs(SCRIPTS_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(JOBS_DIR, exist_ok=True)

    if script_arg:
        try:
            script_files = [resolve_script_path(script_arg)]
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1
    else:
        script_files = sorted(glob.glob(os.path.join(SCRIPTS_DIR, "*.json")))

    if not script_files:
        print("No .json files found in scripts/. Add at least one script file.")
        return 0

    rendered_count = 0
    skipped_count = 0
    failed_scripts: list[str] = []

    for idx, script_path in enumerate(script_files, start=1):
        render_kwargs: dict[str, Any] = {}
        if storyboard:
            render_kwargs.update(
                {
                    "storyboard": True,
                    "storyboard_port": storyboard_port,
                    "open_browser": open_browser,
                    "storyboard_prepare_only": storyboard_prepare_only,
                }
            )
        ok, skipped = render_single_script(
            script_path=script_path,
            idx=idx,
            total=len(script_files),
            force=force,
            disable_music=disable_music,
            strict_assets=strict_assets,
            concurrency=concurrency,
            retries=retries,
            **render_kwargs,
        )
        if not ok:
            failed_scripts.append(script_path)
        elif skipped:
            skipped_count += 1
        else:
            rendered_count += 1
            if idx < len(script_files):
                time.sleep(3)

    print(
        f"Batch summary: rendered={rendered_count}, skipped={skipped_count}, failed={len(failed_scripts)}"
    )
    if failed_scripts:
        print("Failed scripts:", ", ".join(failed_scripts), file=sys.stderr)
        return 1

    if storyboard_prepare_only or (storyboard and rendered_count == 0):
        print("Storyboard run finished without full MP4 rendering.")
    else:
        print("All Shorts rendered cleanly in jobs/ and out/!")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments while preserving zero-arg batch_render compatibility."""
    parser = argparse.ArgumentParser(
        description=f"{APP_NAME} ({DEFAULT_CHANNEL_NAME} / {DEFAULT_CHANNEL_HANDLE})"
    )
    parser.add_argument(
        "--script",
        type=str,
        default=None,
        help="Render a single script file (e.g., 01_llm_fallback.json or scripts/01_llm_fallback.json)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-render even if the output MP4 already exists (or force approval)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all scripts in scripts/ and their production/approval status",
    )
    parser.add_argument(
        "--no-music",
        action="store_true",
        help="Disable background music for this render run",
    )
    parser.add_argument(
        "--strict-assets",
        action="store_true",
        help="Abort immediately if any scene media asset is missing or unsupported",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=2,
        help="Remotion render concurrency (default: 2)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=0,
        help="Number of retries per failed Remotion render (default: 0)",
    )
    parser.add_argument(
        "--approve",
        type=str,
        default=None,
        metavar="VIDEO_ID",
        help="Manually approve a QC-passed job and prepare publish_ready.json",
    )
    parser.add_argument(
        "--reject",
        type=str,
        default=None,
        metavar="VIDEO_ID",
        help="Reject a rendered job with feedback notes",
    )
    parser.add_argument(
        "--status",
        type=str,
        default=None,
        metavar="VIDEO_ID",
        help="Inspect full metadata, QC, and approval status for a job",
    )
    parser.add_argument(
        "--notes",
        type=str,
        default="",
        help="Reviewer notes for --approve or --reject",
    )
    parser.add_argument(
        "--schedule-slot",
        type=str,
        default="",
        help="Optional target publish slot (e.g. 2026-12-11T14:00:00Z) for --approve",
    )
    parser.add_argument(
        "--storyboard",
        action="store_true",
        help="Generate scene previews and require local storyboard approval before MP4 rendering",
    )
    parser.add_argument(
        "--storyboard-port",
        type=int,
        default=DEFAULT_STORYBOARD_PORT,
        help=f"Localhost port for storyboard review UI (default: {DEFAULT_STORYBOARD_PORT}; 0 for auto)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically launch a browser tab for storyboard review",
    )
    parser.add_argument(
        "--storyboard-prepare-only",
        action="store_true",
        help="Prepare storyboard props and scene previews, then exit without browser UI or MP4 render",
    )
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    if args.list:
        return list_scripts()
    if args.status:
        meta = load_metadata(os.path.join(JOBS_DIR, args.status, "metadata.json"))
        print(json.dumps(meta, indent=2))
        return 0
    if args.approve:
        meta = approve_job(
            video_id=args.approve,
            jobs_dir=JOBS_DIR,
            notes=args.notes,
            schedule_slot=args.schedule_slot,
            force=args.force,
        )
        print(f"Approved '{args.approve}' -> {meta.get('publishReadyPath')}")
        return 0
    if args.reject:
        meta = reject_job(
            video_id=args.reject,
            jobs_dir=JOBS_DIR,
            notes=args.notes,
        )
        print(f"Rejected '{args.reject}' -> status={meta['status']}")
        return 0

    storyboard_enabled = bool(args.storyboard or args.storyboard_prepare_only)
    if storyboard_enabled and not args.script:
        print(
            "Error: --storyboard mode requires --script <path>.",
            file=sys.stderr,
        )
        return 1
    if args.storyboard_port < 0 or args.storyboard_port > 65535:
        print(
            f"Error: --storyboard-port must be between 0 and 65535 (got {args.storyboard_port}).",
            file=sys.stderr,
        )
        return 1

    batch_kwargs: dict[str, Any] = {}
    if storyboard_enabled:
        batch_kwargs.update(
            {
                "storyboard": True,
                "storyboard_port": args.storyboard_port,
                "open_browser": not args.no_browser,
                "storyboard_prepare_only": bool(args.storyboard_prepare_only),
            }
        )
    return batch_render(
        script_arg=args.script,
        force=args.force,
        disable_music=args.no_music,
        strict_assets=args.strict_assets,
        concurrency=max(1, args.concurrency),
        retries=max(0, args.retries),
        **batch_kwargs,
    )


if __name__ == "__main__":
    raise SystemExit(main())
