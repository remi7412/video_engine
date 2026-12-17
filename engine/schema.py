"""Script schema validation, asset path resolution, readability checks, and isolated per-job staging."""

import json
import os
import re
import shutil
from typing import Any

from .duration import STORY_ROLES, resolve_duration_config
from .media_tools import preprocess_video_if_needed

SUPPORTED_VIDEO_EXTS = {".mp4", ".mov"}
SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
SUPPORTED_AUDIO_EXTS = {".mp3", ".wav"}

SUPPORTED_SCENE_TYPES = {
    "screen_recording",
    "ai_image",
    "image",
    "code",
    "diagram",
    "text",
    "video",
}

SUPPORTED_TEMPLATES = {"workflow_demo", "ai_explainer", "code_tutorial"}
SUPPORTED_STYLE_MODES = {"default", "reelShowcase"}
SUPPORTED_SLIDE_MOTIONS = {"none", "zoom-in", "zoom-out", "punch"}
SUPPORTED_TRANSITIONS = {"fade", "cut", "slide", "zoom", "crossfade"}
SUPPORTED_FIT_MODES = {"cover", "contain", "fill", "reframe"}
SUPPORTED_CAPTION_MODES = {"word", "sentence"}
SUPPORTED_CAPTION_STYLES = {"stacked", "pill", "dynamic-row"}
SUPPORTED_CAPTION_POSITION_MODES = {"fixed", "dynamic"}
SUPPORTED_CAPTION_POSITIONS = {"bottom", "middle", "top"}

KNOWN_SYNTHETIC_FIXTURE_BASENAMES = {
    "screen_demo_16x9.mp4",
    "screen_demo_clip.mov",
    "ai_arch_diagram.png",
    "ai_concept.jpg",
    "ai_flow.webp",
}


def is_synthetic_fixture_asset(path: str | None) -> bool:
    """Return True when an asset path points to a known synthetic repository test fixture."""
    if not path:
        return False
    norm = path.replace("\\", "/").lower()
    base = os.path.basename(norm)
    return base in KNOWN_SYNTHETIC_FIXTURE_BASENAMES or "/fixtures/assets/" in norm or norm.startswith("fixtures/assets/")


def is_scene_based_script(data: dict[str, Any]) -> bool:
    """Return True when the script uses the Milestone 2 scene-based schema."""
    return isinstance(data.get("scenes"), list) and len(data["scenes"]) > 0


def link_or_copy(src: str, dst: str) -> None:
    """Stage file into destination via copy or hardlink without mutating source."""
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    if os.path.abspath(src) == os.path.abspath(dst):
        return
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def check_file_readable(path: str) -> tuple[bool, str]:
    """Verify a file exists, is non-empty, and can be opened/read."""
    if not os.path.isfile(path):
        return False, f"File does not exist: {path}"
    try:
        size = os.path.getsize(path)
        if size <= 0:
            return False, f"File is empty (0 bytes): {path}"
        with open(path, "rb") as f:
            f.read(1)
        return True, f"Readable ({size} bytes)"
    except OSError as exc:
        return False, f"File is unreadable ({exc}): {path}"


def resolve_input_asset_path(raw_path: str, script_path: str) -> str | None:
    """Resolve an asset path relative to workspace root, script dir, or public/."""
    if not raw_path or not isinstance(raw_path, str):
        return None
    cleaned = raw_path.strip()
    if not cleaned:
        return None

    script_dir = os.path.dirname(os.path.abspath(script_path))
    candidates = [
        cleaned,
        os.path.join(script_dir, cleaned),
        os.path.join("public", cleaned.lstrip("/\\")),
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None


def validate_script_data(data: Any, script_path: str) -> dict[str, Any]:
    """Validate both legacy slide-based and Milestone 2 scene-based JSON scripts."""
    if not isinstance(data, dict):
        raise ValueError(f"{script_path}: root JSON value must be an object")

    hook_title = data.get("hookTitle")
    if not isinstance(hook_title, str) or not hook_title.strip():
        raise ValueError(f"{script_path}: 'hookTitle' must be a non-empty string")

    template = data.get("template")
    if template is not None and template not in SUPPORTED_TEMPLATES:
        raise ValueError(
            f"{script_path}: unsupported template '{template}'. Allowed: {sorted(SUPPORTED_TEMPLATES)}"
        )

    style_mode = data.get("styleMode")
    if style_mode is not None and style_mode not in SUPPORTED_STYLE_MODES:
        raise ValueError(
            f"{script_path}: unsupported styleMode '{style_mode}'. Allowed: {sorted(SUPPORTED_STYLE_MODES)}"
        )

    caption_style = data.get("captionStyle")
    if caption_style is not None and caption_style not in SUPPORTED_CAPTION_STYLES:
        raise ValueError(
            f"{script_path}: unsupported captionStyle '{caption_style}'. Allowed: {sorted(SUPPORTED_CAPTION_STYLES)}"
        )

    caption_pos_mode = data.get("captionPositionMode")
    if caption_pos_mode is not None and caption_pos_mode not in SUPPORTED_CAPTION_POSITION_MODES:
        raise ValueError(
            f"{script_path}: unsupported captionPositionMode '{caption_pos_mode}'. Allowed: {sorted(SUPPORTED_CAPTION_POSITION_MODES)}"
        )

    bg_music = data.get("bgMusic")
    if bg_music is not None and not isinstance(bg_music, str):
        raise ValueError(f"{script_path}: 'bgMusic' must be a string or null")

    caption_y = data.get("captionY")
    if caption_y is not None and (isinstance(caption_y, bool) or not isinstance(caption_y, (str, int, float))):
        raise ValueError(f"{script_path}: 'captionY' must be a CSS string or number")

    caption_backdrop = data.get("captionBackdrop")
    if caption_backdrop is not None and not isinstance(caption_backdrop, bool):
        raise ValueError(f"{script_path}: 'captionBackdrop' must be a boolean")

    base_video = data.get("baseVideo")
    if base_video is not None and not isinstance(base_video, str):
        raise ValueError(f"{script_path}: 'baseVideo' must be a string or null")

    keep_base_audio = data.get("keepBaseAudio")
    if keep_base_audio is not None and not isinstance(keep_base_audio, bool):
        raise ValueError(f"{script_path}: 'keepBaseAudio' must be a boolean")

    base_video_scale = data.get("baseVideoScale")
    if base_video_scale is not None and (
        isinstance(base_video_scale, bool)
        or not isinstance(base_video_scale, (int, float))
        or float(base_video_scale) <= 0
    ):
        raise ValueError(f"{script_path}: 'baseVideoScale' must be a positive number")

    base_video_offset_y = data.get("baseVideoOffsetY")
    if base_video_offset_y is not None and (
        isinstance(base_video_offset_y, bool)
        or not isinstance(base_video_offset_y, (int, float))
    ):
        raise ValueError(f"{script_path}: 'baseVideoOffsetY' must be a number")

    sfx_events = data.get("sfxEvents")
    if sfx_events is not None:
        if not isinstance(sfx_events, list):
            raise ValueError(f"{script_path}: 'sfxEvents' must be a list")
        for idx, ev in enumerate(sfx_events):
            if not isinstance(ev, dict):
                raise ValueError(f"{script_path}: sfxEvents[{idx}] must be an object")
            at_sec = ev.get("atSecond")
            if isinstance(at_sec, bool) or not isinstance(at_sec, (int, float)) or float(at_sec) < 0:
                raise ValueError(f"{script_path}: sfxEvents[{idx}].atSecond must be a number >= 0")
            s_file = ev.get("file")
            if not isinstance(s_file, str) or not s_file.strip():
                raise ValueError(f"{script_path}: sfxEvents[{idx}].file must be a non-empty string")
            vol = ev.get("volume")
            if vol is not None and (isinstance(vol, bool) or not isinstance(vol, (int, float)) or not (0.0 <= float(vol) <= 1.0)):
                raise ValueError(f"{script_path}: sfxEvents[{idx}].volume must be between 0.0 and 1.0")

    resolve_duration_config(data)

    if is_scene_based_script(data):
        return _validate_scene_script(data, script_path)
    return _validate_legacy_script(data, script_path)


def _validate_legacy_script(data: dict[str, Any], script_path: str) -> dict[str, Any]:
    has_base_video = isinstance(data.get("baseVideo"), str) and bool(data["baseVideo"].strip())
    narration = data.get("narration")
    if isinstance(narration, dict):
        mode = narration.get("mode", "ai")
        if mode not in {"ai", "human"}:
            raise ValueError(f"{script_path}: narration.mode must be 'ai' or 'human'")
        if mode == "ai" and (not isinstance(narration.get("text"), str) or not narration["text"].strip()):
            raise ValueError(f"{script_path}: AI narration requires non-empty narration.text")
    elif narration is not None:
        if not isinstance(narration, str) or not narration.strip():
            raise ValueError(f"{script_path}: 'narration' must be a non-empty string")
    elif not has_base_video:
        raise ValueError(f"{script_path}: 'narration' must be a non-empty string")

    slides = data.get("slides")
    if slides is None and has_base_video:
        return data
    if not isinstance(slides, list) or len(slides) == 0:
        raise ValueError(f"{script_path}: 'slides' must be a non-empty list")

    for idx, slide in enumerate(slides):
        if not isinstance(slide, dict):
            raise ValueError(f"{script_path}: slides[{idx}] must be an object")
        if "badge" not in slide or not isinstance(slide["badge"], str):
            raise ValueError(f"{script_path}: slides[{idx}].badge must be a string")
        for opt_str in ("bgGradient", "mediaSrc", "title", "subtitle"):
            if slide.get(opt_str) is not None and not isinstance(slide[opt_str], str):
                raise ValueError(f"{script_path}: slides[{idx}].{opt_str} must be a string")
        motion = slide.get("motion")
        if motion is not None and motion not in SUPPORTED_SLIDE_MOTIONS:
            raise ValueError(
                f"{script_path}: slides[{idx}].motion '{motion}' unsupported. Allowed: {sorted(SUPPORTED_SLIDE_MOTIONS)}"
            )
        dur = slide.get("durationSeconds")
        if dur is not None and (not isinstance(dur, (int, float)) or dur <= 0):
            raise ValueError(f"{script_path}: slides[{idx}].durationSeconds must be > 0")

    return data


def _validate_scene_script(data: dict[str, Any], script_path: str) -> dict[str, Any]:
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or len(scenes) == 0:
        raise ValueError(f"{script_path}: 'scenes' must be a non-empty list")

    seen_ids: set[str] = set()
    for idx, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"{script_path}: scenes[{idx}] must be an object")

        scene_id = scene.get("id")
        if not isinstance(scene_id, str) or not scene_id.strip():
            raise ValueError(f"{script_path}: scenes[{idx}].id must be a non-empty string")
        if scene_id in seen_ids:
            raise ValueError(f"{script_path}: duplicate scene id '{scene_id}'")
        seen_ids.add(scene_id)

        scene_type = scene.get("type")
        if scene_type not in SUPPORTED_SCENE_TYPES:
            raise ValueError(
                f"{script_path}: scenes[{idx}].type '{scene_type}' is unsupported. Allowed: {sorted(SUPPORTED_SCENE_TYPES)}"
            )

        dur = scene.get("durationSeconds")
        if dur is not None and (not isinstance(dur, (int, float)) or dur <= 0):
            raise ValueError(f"{script_path}: scenes[{idx}].durationSeconds must be > 0")

        role = scene.get("role")
        if role is not None and role not in STORY_ROLES:
            raise ValueError(
                f"{script_path}: scenes[{idx}].role '{role}' unsupported. Allowed: {sorted(STORY_ROLES)}"
            )

        transition = scene.get("transition")
        if isinstance(transition, dict):
            t_type = transition.get("type")
            if t_type is not None and t_type not in SUPPORTED_TRANSITIONS:
                raise ValueError(
                    f"{script_path}: scenes[{idx}].transition.type '{t_type}' unsupported"
                )

        effects = scene.get("effects")
        if isinstance(effects, dict):
            fit_mode = effects.get("fitMode")
            if fit_mode is not None and fit_mode not in SUPPORTED_FIT_MODES:
                raise ValueError(
                    f"{script_path}: scenes[{idx}].effects.fitMode '{fit_mode}' unsupported"
                )

    narration = data.get("narration")
    if isinstance(narration, str):
        if not narration.strip():
            raise ValueError(f"{script_path}: 'narration' string cannot be empty")
    elif isinstance(narration, dict):
        mode = narration.get("mode", "ai")
        if mode not in {"ai", "human"}:
            raise ValueError(f"{script_path}: narration.mode must be 'ai' or 'human'")
        if mode == "human":
            audio_src = narration.get("audioFile")
            if not isinstance(audio_src, str) or not audio_src.strip():
                raise ValueError(
                    f"{script_path}: narration.audioFile is required when narration.mode == 'human'"
                )
        else:
            has_text = isinstance(narration.get("text"), str) and bool(narration["text"].strip())
            has_seg = any(
                isinstance(s.get("narrationSegment"), str) and s["narrationSegment"].strip()
                for s in scenes
            )
            if not has_text and not has_seg:
                raise ValueError(
                    f"{script_path}: AI narration requires narration.text or scene narrationSegment"
                )
    elif narration is not None:
        raise ValueError(f"{script_path}: 'narration' must be a string or object")

    caption_cfg = data.get("captionConfig")
    if isinstance(caption_cfg, dict):
        c_mode = caption_cfg.get("mode")
        if c_mode is not None and c_mode not in SUPPORTED_CAPTION_MODES:
            raise ValueError(f"{script_path}: captionConfig.mode '{c_mode}' unsupported")
        c_pos = caption_cfg.get("position")
        if c_pos is not None and c_pos not in SUPPORTED_CAPTION_POSITIONS:
            raise ValueError(f"{script_path}: captionConfig.position '{c_pos}' unsupported")

    return data


def _sanitize_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._-") or "asset"


def validate_all_job_assets(
    script_path: str,
    public_dir: str = "public",
) -> dict[str, Any]:
    """Validate script JSON plus existence, extension, and readability of all referenced assets."""
    with open(script_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    validate_script_data(data, script_path)

    report: dict[str, Any] = {
        "scriptPath": script_path,
        "valid": True,
        "errors": [],
        "warnings": [],
        "assets": [],
    }

    # 1. Scene media (screen recordings, videos, AI/static images)
    for scene in data.get("scenes") or []:
        s_type = scene.get("type")
        if s_type not in {"screen_recording", "video", "ai_image", "image"}:
            continue
        raw_src = scene.get("src")
        is_video = s_type in {"screen_recording", "video"}
        allowed = SUPPORTED_VIDEO_EXTS if is_video else SUPPORTED_IMAGE_EXTS
        resolved = resolve_input_asset_path(raw_src or "", script_path) if raw_src else None

        if not raw_src or not resolved:
            msg = f"Scene '{scene.get('id')}' ({s_type}): missing asset '{raw_src}'"
            report["errors"].append(msg)
            report["assets"].append({"kind": s_type, "sceneId": scene.get("id"), "src": raw_src, "ok": False, "error": msg})
            continue

        ext = os.path.splitext(resolved)[1].lower()
        if ext not in allowed:
            msg = f"Scene '{scene.get('id')}' ({s_type}): unsupported file type '{ext}' ({resolved})"
            report["errors"].append(msg)
            report["assets"].append({"kind": s_type, "sceneId": scene.get("id"), "src": resolved, "ok": False, "error": msg})
            continue

        readable, detail = check_file_readable(resolved)
        if not readable:
            report["errors"].append(detail)
        report["assets"].append({"kind": s_type, "sceneId": scene.get("id"), "src": resolved, "ok": readable, "detail": detail})

    # 2. Human voiceover audio
    narration = data.get("narration")
    if isinstance(narration, dict) and narration.get("mode") == "human":
        raw_audio = narration.get("audioFile", "")
        resolved_audio = resolve_input_asset_path(raw_audio, script_path)
        if not resolved_audio:
            msg = f"Human narration audio missing: '{raw_audio}'"
            report["errors"].append(msg)
            report["assets"].append({"kind": "human_audio", "src": raw_audio, "ok": False, "error": msg})
        else:
            ext = os.path.splitext(resolved_audio)[1].lower()
            if ext not in SUPPORTED_AUDIO_EXTS:
                msg = f"Human narration unsupported extension '{ext}': {resolved_audio}"
                report["errors"].append(msg)
                report["assets"].append({"kind": "human_audio", "src": resolved_audio, "ok": False, "error": msg})
            else:
                readable, detail = check_file_readable(resolved_audio)
                if not readable:
                    report["errors"].append(detail)
                report["assets"].append({"kind": "human_audio", "src": resolved_audio, "ok": readable, "detail": detail})

    # 3. Optional background music (warning if missing, error if unreadable/corrupt)
    if data.get("enableBgMusic") is not False:
        raw_music = data["bgMusic"] if "bgMusic" in data else data.get("bgMusicFileName", "bg_music.mp3")
        if isinstance(raw_music, str) and raw_music.strip():
            music_rel = raw_music.strip().lstrip("/\\").replace("\\", "/")
            music_fs = os.path.join(public_dir, *music_rel.split("/"))
            if not os.path.isfile(music_fs):
                report["warnings"].append(f"Optional background music not found: {music_fs}")
            else:
                ext = os.path.splitext(music_fs)[1].lower()
                if ext not in SUPPORTED_AUDIO_EXTS:
                    report["errors"].append(f"Background music unsupported extension '{ext}': {music_fs}")
                else:
                    readable, detail = check_file_readable(music_fs)
                    if not readable:
                        report["errors"].append(detail)
                    report["assets"].append({"kind": "bg_music", "src": music_fs, "ok": readable, "detail": detail})

    # 4. Optional thumbnail & baseVideo / sfxEvents
    raw_base = data.get("baseVideo")
    if isinstance(raw_base, str) and raw_base.strip():
        clean_base = raw_base.strip().lstrip("/\\").replace("\\", "/")
        public_base = os.path.join(public_dir, *clean_base.split("/"))
        resolved_base = public_base if os.path.isfile(public_base) else resolve_input_asset_path(raw_base, script_path)
        if not resolved_base:
            msg = f"Base video not found: '{raw_base}'"
            report["errors"].append(msg)
            report["assets"].append({"kind": "base_video", "src": raw_base, "ok": False, "error": msg})
        else:
            ext = os.path.splitext(resolved_base)[1].lower()
            if ext not in SUPPORTED_VIDEO_EXTS:
                msg = f"Base video unsupported extension '{ext}': {resolved_base}"
                report["errors"].append(msg)
                report["assets"].append({"kind": "base_video", "src": resolved_base, "ok": False, "error": msg})
            else:
                readable, detail = check_file_readable(resolved_base)
                if not readable:
                    report["errors"].append(detail)
                report["assets"].append({"kind": "base_video", "src": resolved_base, "ok": readable, "detail": detail})

    for ev in data.get("sfxEvents") or []:
        raw_sfx = str(ev.get("file") or "").strip().lstrip("/\\").replace("\\", "/")
        if raw_sfx:
            sfx_fs = os.path.join(public_dir, *raw_sfx.split("/"))
            if not os.path.isfile(sfx_fs):
                report["warnings"].append(f"Optional SFX file not found: {sfx_fs}")

    thumb = data.get("thumbnail")
    if isinstance(thumb, str) and thumb.strip():
        resolved_thumb = resolve_input_asset_path(thumb, script_path)
        if not resolved_thumb:
            msg = f"Configured thumbnail not found: '{thumb}'"
            report["errors"].append(msg)
            report["assets"].append({"kind": "thumbnail", "src": thumb, "ok": False, "error": msg})
        else:
            ext = os.path.splitext(resolved_thumb)[1].lower()
            if ext not in SUPPORTED_IMAGE_EXTS:
                msg = f"Thumbnail unsupported extension '{ext}': {resolved_thumb}"
                report["errors"].append(msg)
                report["assets"].append({"kind": "thumbnail", "src": resolved_thumb, "ok": False, "error": msg})
            else:
                readable, detail = check_file_readable(resolved_thumb)
                if not readable:
                    report["errors"].append(detail)
                report["assets"].append({"kind": "thumbnail", "src": resolved_thumb, "ok": readable, "detail": detail})

    report["valid"] = len(report["errors"]) == 0
    return report


def stage_thumbnail_asset(
    data: dict[str, Any],
    script_path: str,
    video_id: str,
    jobs_dir: str = "jobs",
) -> str | None:
    """Stage optional thumbnail image into jobs/<video-id>/assets/images/ without mutating source."""
    thumb = data.get("thumbnail")
    if not isinstance(thumb, str) or not thumb.strip():
        return None
    resolved = resolve_input_asset_path(thumb, script_path)
    if not resolved:
        return None
    ext = os.path.splitext(resolved)[1].lower()
    if ext not in SUPPORTED_IMAGE_EXTS:
        return None
    readable, _ = check_file_readable(resolved)
    if not readable:
        return None

    images_job_dir = os.path.join(jobs_dir, video_id, "assets", "images")
    os.makedirs(images_job_dir, exist_ok=True)
    dst = os.path.join(images_job_dir, f"thumbnail{ext}")
    shutil.copy2(resolved, dst)
    return dst


def stage_scene_assets(
    scenes: list[dict[str, Any]],
    script_path: str,
    video_id: str,
    jobs_dir: str = "jobs",
    public_dir: str = "public",
    strict_assets: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Validate and stage scene media assets into isolated job and public directories."""
    recordings_job_dir = os.path.join(jobs_dir, video_id, "assets", "recordings")
    images_job_dir = os.path.join(jobs_dir, video_id, "assets", "images")
    os.makedirs(recordings_job_dir, exist_ok=True)
    os.makedirs(images_job_dir, exist_ok=True)

    staged_scenes: list[dict[str, Any]] = []
    validation_report: dict[str, Any] = {
        "totalMediaScenes": 0,
        "validAssets": [],
        "missingAssets": [],
        "unsupportedAssets": [],
    }

    for idx, scene in enumerate(scenes):
        scene_copy = dict(scene)
        scene_type = scene_copy["type"]
        raw_src = scene_copy.get("src")

        if scene_type in {"screen_recording", "video", "ai_image", "image"}:
            validation_report["totalMediaScenes"] += 1
            is_video = scene_type in {"screen_recording", "video"}
            allowed_exts = SUPPORTED_VIDEO_EXTS if is_video else SUPPORTED_IMAGE_EXTS

            if not raw_src or not isinstance(raw_src, str):
                msg = f"Scene '{scene_copy['id']}': missing 'src' path"
                validation_report["missingAssets"].append({"sceneId": scene_copy["id"], "src": raw_src, "reason": msg})
                if strict_assets:
                    raise FileNotFoundError(msg)
                scene_copy["missingAsset"] = True
                scene_copy["src"] = ""
                staged_scenes.append(scene_copy)
                continue

            resolved = resolve_input_asset_path(raw_src, script_path)
            if not resolved:
                msg = f"Scene '{scene_copy['id']}': asset file not found ({raw_src})"
                validation_report["missingAssets"].append({"sceneId": scene_copy["id"], "src": raw_src, "reason": msg})
                if strict_assets:
                    raise FileNotFoundError(msg)
                print(f"  [WARN] {msg}; rendering placeholder.", flush=True)
                scene_copy["missingAsset"] = True
                scene_copy["src"] = raw_src
                staged_scenes.append(scene_copy)
                continue

            ext = os.path.splitext(resolved)[1].lower()
            if ext not in allowed_exts:
                msg = f"Scene '{scene_copy['id']}': unsupported extension '{ext}' for {scene_type}"
                validation_report["unsupportedAssets"].append({"sceneId": scene_copy["id"], "src": raw_src, "reason": msg})
                if strict_assets:
                    raise ValueError(msg)
                print(f"  [WARN] {msg}; rendering placeholder.", flush=True)
                scene_copy["missingAsset"] = True
                scene_copy["src"] = raw_src
                staged_scenes.append(scene_copy)
                continue

            readable, read_detail = check_file_readable(resolved)
            if not readable:
                validation_report["missingAssets"].append({"sceneId": scene_copy["id"], "src": raw_src, "reason": read_detail})
                if strict_assets:
                    raise OSError(read_detail)
                print(f"  [WARN] {read_detail}; rendering placeholder.", flush=True)
                scene_copy["missingAsset"] = True
                scene_copy["src"] = raw_src
                staged_scenes.append(scene_copy)
                continue

            safe_base = _sanitize_filename(os.path.splitext(os.path.basename(resolved))[0])
            if is_video:
                out_name = f"{idx:02d}_{safe_base}.mp4"
                job_asset_path = os.path.join(recordings_job_dir, out_name)
                preprocess_video_if_needed(resolved, job_asset_path)
                rel_public = f"jobs/{video_id}/assets/recordings/{out_name}"
                public_asset_path = os.path.join(
                    public_dir, "jobs", video_id, "assets", "recordings", out_name
                )
            else:
                out_name = f"{idx:02d}_{safe_base}{ext}"
                job_asset_path = os.path.join(images_job_dir, out_name)
                shutil.copy2(resolved, job_asset_path)
                rel_public = f"jobs/{video_id}/assets/images/{out_name}"
                public_asset_path = os.path.join(
                    public_dir, "jobs", video_id, "assets", "images", out_name
                )

            link_or_copy(job_asset_path, public_asset_path)
            is_illustrative = bool(
                scene_copy.get("illustrative")
                or is_synthetic_fixture_asset(raw_src)
                or is_synthetic_fixture_asset(resolved)
            )
            scene_copy["src"] = rel_public
            scene_copy["sourceAsset"] = raw_src
            scene_copy["illustrative"] = is_illustrative
            scene_copy["missingAsset"] = False
            validation_report["validAssets"].append(
                {
                    "sceneId": scene_copy["id"],
                    "sceneType": scene_type,
                    "rawSource": raw_src,
                    "source": resolved,
                    "stagedJobPath": job_asset_path,
                    "staticPath": rel_public,
                    "illustrative": is_illustrative,
                    "authenticity": "illustrative_placeholder" if is_illustrative else "verified_local_media",
                }
            )

        staged_scenes.append(scene_copy)

    return staged_scenes, validation_report
