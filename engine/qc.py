"""Quality Control checks separating technical media QC, metadata completeness, and approval state."""

from datetime import datetime, timezone
import json
import os
import subprocess
from typing import Any

from .media_tools import find_ffprobe, probe_media
from .schema import is_synthetic_fixture_asset


def _probe_stream_durations(mp4_path: str) -> tuple[float | None, float | None]:
    """Measure independent video and audio stream durations via ffprobe when available."""
    ffprobe = find_ffprobe()
    if not ffprobe or not os.path.isfile(mp4_path):
        return None, None
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,duration",
        "-of",
        "json",
        mp4_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None, None
    data = json.loads(res.stdout or "{}")
    v_dur: float | None = None
    a_dur: float | None = None
    for s in data.get("streams", []):
        dur_val = s.get("duration")
        if dur_val is None:
            continue
        if s.get("codec_type") == "video" and v_dur is None:
            v_dur = float(dur_val)
        elif s.get("codec_type") == "audio" and a_dur is None:
            a_dur = float(dur_val)
    return v_dur, a_dur


def run_quality_checks(
    mp4_path: str,
    props: dict[str, Any],
    asset_validation: dict[str, Any] | None = None,
    has_narration: bool = True,
    render_log: str = "",
    has_props_json: bool = True,
    has_render_log: bool = True,
    approval_status: str = "pending",
    audio_duration_seconds: float | None = None,
    pacing_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate technical media integrity separately from metadata completeness and approval status."""
    tech_checks: list[dict[str, Any]] = []
    tech_errors: list[str] = []
    tech_warnings: list[str] = []

    meta_checks: list[dict[str, Any]] = []
    meta_warnings: list[str] = []
    missing_artifacts: list[str] = []

    def record_tech(name: str, passed: bool, detail: str, severity: str = "critical") -> None:
        status = "passed" if passed else ("warning" if severity == "warning" else "failed")
        tech_checks.append(
            {
                "name": name,
                "category": "technical_qc",
                "passed": passed,
                "status": status,
                "detail": detail,
            }
        )
        if not passed:
            if severity == "warning":
                tech_warnings.append(f"{name}: {detail}")
            else:
                tech_errors.append(f"{name}: {detail}")

    def record_meta(name: str, passed: bool, detail: str) -> None:
        status = "passed" if passed else "warning"
        meta_checks.append(
            {
                "name": name,
                "category": "metadata_completeness",
                "passed": passed,
                "status": status,
                "detail": detail,
            }
        )
        if not passed:
            meta_warnings.append(f"{name}: {detail}")

    # --- SECTION 1: TECHNICAL MEDIA QC ---
    exists = os.path.isfile(mp4_path)
    size_bytes = os.path.getsize(mp4_path) if exists else 0
    record_tech(
        "output_file_non_empty",
        exists and size_bytes > 0,
        f"size={size_bytes} bytes at {mp4_path}",
    )

    scenes = props.get("scenes") or []
    slides = props.get("slides") or []
    if scenes:
        empty_scenes = [
            s.get("id", "<unknown>")
            for s in scenes
            if (s.get("type") == "code" and not (s.get("codeSnippet") or "").strip())
            or (s.get("type") == "diagram" and not (s.get("nodes") or []))
        ]
        record_tech(
            "non_empty_scenes",
            len(empty_scenes) == 0,
            "All scenes populated" if not empty_scenes else f"Empty scenes: {empty_scenes}",
        )
    elif has_props_json:
        record_tech(
            "non_empty_slides",
            len(slides) > 0,
            f"slideCount={len(slides)}",
        )

    if asset_validation is not None:
        missing = asset_validation.get("missingAssets", [])
        unsupported = asset_validation.get("unsupportedAssets", [])
        assets_ok = len(missing) == 0 and len(unsupported) == 0
        record_tech(
            "scene_assets_valid",
            assets_ok,
            "All scene assets valid"
            if assets_ok
            else f"missing={len(missing)}, unsupported={len(unsupported)}",
        )

    if has_render_log:
        lower_log = render_log.lower()
        font_warning = "made " in lower_log and "network requests to load fonts" in lower_log
        font_error = "timed out loading google font" in lower_log or "missing font" in lower_log
        record_tech(
            "font_loading_clean",
            not font_warning and not font_error,
            "No font warnings or errors"
            if (not font_warning and not font_error)
            else "Font warning/error detected in render log",
        )

    ffprobe = find_ffprobe()
    probe: dict[str, Any] = {}
    if not ffprobe:
        record_tech("ffprobe_available", False, "ffprobe binary not found")
    elif exists and size_bytes > 0:
        try:
            probe = probe_media(mp4_path)
            record_tech(
                "resolution_1080x1920",
                probe.get("width") == 1080 and probe.get("height") == 1920,
                f"{probe.get('width')}x{probe.get('height')}",
            )
            fps = float(probe.get("fps") or 0.0)
            record_tech("fps_30", abs(fps - 30.0) <= 0.1, f"fps={fps}")
            record_tech(
                "video_codec_h264",
                probe.get("videoCodec") == "h264",
                f"videoCodec={probe.get('videoCodec')}",
            )
            if has_narration:
                record_tech(
                    "audio_stream_valid",
                    bool(probe.get("hasAudio")) and bool(probe.get("audioCodec")),
                    f"hasAudio={probe.get('hasAudio')}, audioCodec={probe.get('audioCodec')}",
                )

            if scenes and scenes[-1].get("endFrame") is not None:
                expected_frames = int(scenes[-1]["endFrame"]) + 1
            elif slides and slides[-1].get("endFrame") is not None:
                expected_frames = int(slides[-1]["endFrame"]) + 1
            else:
                expected_frames = 0

            expected_sec = expected_frames / 30.0 if expected_frames > 0 else 0.0
            actual_sec = float(probe.get("duration") or 0.0)
            dur_ok = actual_sec > 0.5 and (
                expected_sec == 0.0 or abs(actual_sec - expected_sec) <= 1.5
            )
            record_tech(
                "duration_valid",
                dur_ok,
                f"actual={actual_sec:.2f}s, expected={expected_sec:.2f}s",
            )

            # Configured flexible duration range validation (legacy scripts without duration config remain unaffected)
            dur_cfg = props.get("duration") if isinstance(props.get("duration"), dict) else None
            if dur_cfg is not None:
                min_s = float(dur_cfg.get("minimumDurationSeconds") or 0.0)
                target_s = float(dur_cfg.get("targetDurationSeconds") or 0.0)
                max_s = float(dur_cfg.get("maximumDurationSeconds") or 0.0)
                if actual_sec < min_s - 1.0:
                    record_tech(
                        "duration_within_bounds",
                        False,
                        f"actual={actual_sec:.2f}s is below minimum {min_s:.2f}s (target={target_s:.2f}s)",
                        severity="critical",
                    )
                elif max_s > 0 and actual_sec > max_s + 1.5:
                    record_tech(
                        "duration_within_bounds",
                        False,
                        f"actual={actual_sec:.2f}s exceeds maximum {max_s:.2f}s (target={target_s:.2f}s)",
                        severity="critical",
                    )
                elif target_s > 0 and abs(actual_sec - target_s) > max(5.0, target_s * 0.15):
                    record_tech(
                        "duration_within_bounds",
                        False,
                        f"actual={actual_sec:.2f}s within [{min_s:.0f}s, {max_s:.0f}s] but varies from target {target_s:.2f}s",
                        severity="warning",
                    )
                else:
                    record_tech(
                        "duration_within_bounds",
                        True,
                        f"actual={actual_sec:.2f}s within [{min_s:.0f}s, {max_s:.0f}s] (target={target_s:.0f}s, mode={dur_cfg.get('mode')})",
                    )

            # Audio truncation check
            if has_narration and audio_duration_seconds is not None and audio_duration_seconds > 0:
                not_truncated = actual_sec >= (audio_duration_seconds - 0.5)
                record_tech(
                    "audio_not_truncated",
                    not_truncated,
                    f"video={actual_sec:.2f}s, narrationAudio={audio_duration_seconds:.2f}s",
                    severity="critical",
                )

            v_dur, a_dur = _probe_stream_durations(mp4_path)
            if has_narration and v_dur is not None and a_dur is not None:
                drift = abs(v_dur - a_dur)
                if drift > 2.0:
                    record_tech(
                        "av_sync_within_bounds",
                        False,
                        f"video={v_dur:.2f}s, audio={a_dur:.2f}s, drift={drift:.2f}s (>2.0s)",
                        severity="critical",
                    )
                elif drift > 0.75:
                    record_tech(
                        "av_sync_within_bounds",
                        False,
                        f"video={v_dur:.2f}s, audio={a_dur:.2f}s, drift={drift:.2f}s (>0.75s)",
                        severity="warning",
                    )
                else:
                    record_tech(
                        "av_sync_within_bounds",
                        True,
                        f"video={v_dur:.2f}s, audio={a_dur:.2f}s, drift={drift:.2f}s",
                    )
        except Exception as exc:
            record_tech("ffprobe_probe", False, str(exc))

    # --- SECTION 2: PRODUCTION METADATA COMPLETENESS ---
    if not has_props_json:
        missing_artifacts.append("props.json")
    if not has_render_log:
        missing_artifacts.append("render.log")

    record_meta(
        "historical_props_present",
        has_props_json,
        "props.json present" if has_props_json else "Legacy pre-job MP4 missing historical props.json",
    )
    record_meta(
        "render_log_present",
        has_render_log,
        "render.log present" if has_render_log else "Legacy pre-job MP4 missing historical render.log",
    )

    # --- SCENE CONTINUITY & CAPTION TIMING CHECKS ---
    if scenes and has_props_json:
        continuity_errors: list[str] = []
        for idx, sc in enumerate(scenes):
            sf = int(sc.get("startFrame", 0))
            ef = int(sc.get("endFrame", 0))
            if ef < sf or (ef - sf + 1) < 15:
                continuity_errors.append(f"scene '{sc.get('id')}' too short/invalid ({sf}..{ef})")
            if idx > 0:
                prev_ef = int(scenes[idx - 1].get("endFrame", 0))
                if sf > prev_ef + 1:
                    continuity_errors.append(f"gap between scene[{idx - 1}] and scene[{idx}] ({prev_ef}..{sf})")
        record_tech(
            "scene_timeline_continuous",
            len(continuity_errors) == 0,
            "All scenes sequential without gaps" if not continuity_errors else "; ".join(continuity_errors),
        )

    captions = props.get("captions") or []
    sentence_captions = props.get("sentenceCaptions") or []
    has_caps = len(captions) > 0 or len(sentence_captions) > 0
    if has_narration and has_props_json:
        # Missing captions on an active job render is a technical defect
        record_tech(
            "captions_present",
            has_caps,
            f"wordCaptions={len(captions)}, sentenceCaptions={len(sentence_captions)}",
            severity="critical",
        )
        if captions:
            max_frame_bound = (
                int(scenes[-1]["endFrame"]) + 10
                if scenes and scenes[-1].get("endFrame") is not None
                else (int(slides[-1]["endFrame"]) + 10 if slides and slides[-1].get("endFrame") is not None else 999999)
            )
            cap_bad = [
                c.get("word")
                for c in captions
                if int(c.get("startFrame", 0)) < 0
                or int(c.get("endFrame", 0)) < int(c.get("startFrame", 0))
                or int(c.get("endFrame", 0)) > max_frame_bound
            ]
            long_silences = [
                int(captions[i + 1]["startFrame"]) - int(captions[i]["endFrame"])
                for i in range(len(captions) - 1)
                if int(captions[i + 1]["startFrame"]) - int(captions[i]["endFrame"]) > 240
            ]
            record_tech(
                "caption_timing_valid",
                len(cap_bad) == 0 and len(long_silences) == 0,
                "Caption frame timings valid"
                if (len(cap_bad) == 0 and len(long_silences) == 0)
                else f"out_of_bounds={len(cap_bad)}, gaps_gt_8s={len(long_silences)}",
                severity="critical" if cap_bad else "warning",
            )
    else:
        record_meta(
            "captions_metadata_present",
            has_caps or not has_narration,
            "Caption timing metadata unavailable for pre-job legacy MP4"
            if not has_props_json
            else f"wordCaptions={len(captions)}, sentenceCaptions={len(sentence_captions)}",
        )

    if pacing_info and pacing_info.get("status") in {"rushed", "sparse"}:
        record_tech(
            "narration_pacing_readable",
            False,
            f"status={pacing_info.get('status')}, wpm={pacing_info.get('wordsPerMinute')}",
            severity="warning",
        )

    hook_title = str(props.get("hookTitle") or "").strip()
    channel_name = str(props.get("channelName") or "").strip()
    channel_handle = str(props.get("channelHandle") or "").strip()
    branding_ok = bool(hook_title) and bool(channel_name) and channel_handle.startswith("@")
    record_meta(
        "branding_configured",
        branding_ok,
        f"channelName='{channel_name}', channelHandle='{channel_handle}', hookTitle_len={len(hook_title)}",
    )
    if has_props_json and not hook_title:
        tech_errors.append("branding_configured: hookTitle is empty in props.json")

    if len(tech_errors) > 0:
        tech_status = "failed"
        tech_passed = False
    elif len(tech_warnings) > 0:
        tech_status = "warning"
        tech_passed = True
    else:
        tech_status = "passed"
        tech_passed = True

    metadata_complete = len(missing_artifacts) == 0 and branding_ok and (not has_narration or has_caps)
    metadata_status = "complete" if metadata_complete else "partial_legacy"

    readiness_checklist = build_production_readiness_checklist(
        props=props,
        probe=probe,
        tech_status=tech_status,
        tech_passed=tech_passed,
        tech_errors=tech_errors,
        tech_warnings=tech_warnings,
        has_narration=has_narration,
        audio_duration_seconds=audio_duration_seconds,
        pacing_info=pacing_info,
        asset_validation=asset_validation,
        approval_status=approval_status,
    )

    return {
        "checkedAt": datetime.now(timezone.utc).isoformat(),
        "status": tech_status,
        "passed": tech_passed,
        "errors": tech_errors,
        "warnings": tech_warnings + meta_warnings,
        "checks": tech_checks + meta_checks,
        "technicalQc": {
            "status": tech_status,
            "passed": tech_passed,
            "errors": tech_errors,
            "warnings": tech_warnings,
            "checks": tech_checks,
        },
        "metadataCompleteness": {
            "status": metadata_status,
            "hasPropsJson": has_props_json,
            "hasRenderLog": has_render_log,
            "hasCaptions": has_caps,
            "hasBranding": branding_ok,
            "missingArtifacts": missing_artifacts,
            "warnings": meta_warnings,
            "checks": meta_checks,
        },
        "productionReadinessChecklist": readiness_checklist,
        "approvalStatus": approval_status,
        "probe": probe,
    }


def _estimate_caption_chunk_stats(captions: list[dict[str, Any]]) -> dict[str, Any]:
    """Simulate visual caption line chunking (max 3 words, 18 chars) to report readability."""
    if not captions:
        return {"lineCount": 0, "maxLineChars": 0, "longIdentifierLines": 0}
    lines: list[list[str]] = []
    cur: list[str] = []
    cur_chars = 0
    for cap in captions:
        w = str(cap.get("word") or "").strip()
        if not w:
            continue
        is_long = len(w) >= 16
        if cur:
            prev_long = len(cur[-1]) >= 16
            if len(cur) >= 3 or (cur_chars + 1 + len(w)) > 18 or is_long or prev_long:
                lines.append(cur)
                cur = []
                cur_chars = 0
        cur.append(w)
        cur_chars += (1 if len(cur) > 1 else 0) + len(w)
    if cur:
        lines.append(cur)
    line_lengths = [len(" ".join(ln)) for ln in lines]
    return {
        "lineCount": len(lines),
        "maxLineChars": max(line_lengths) if line_lengths else 0,
        "longIdentifierLines": sum(1 for ln in line_lengths if ln > 20),
    }


def build_production_readiness_checklist(
    props: dict[str, Any],
    probe: dict[str, Any] | None,
    tech_status: str,
    tech_passed: bool,
    tech_errors: list[str],
    tech_warnings: list[str],
    has_narration: bool,
    audio_duration_seconds: float | None,
    pacing_info: dict[str, Any] | None,
    asset_validation: dict[str, Any] | None,
    approval_status: str,
) -> dict[str, Any]:
    """Assemble technical + editorial readiness checklist without auto-approving."""
    scenes = props.get("scenes") or []
    slides = props.get("slides") or []
    captions = props.get("captions") or []
    sentence_captions = props.get("sentenceCaptions") or []
    caption_cfg = props.get("captionConfig") or {}
    dur_cfg = props.get("duration") if isinstance(props.get("duration"), dict) else None

    actual_sec = float((probe or {}).get("duration") or props.get("actualDurationSeconds") or 0.0)
    target_sec = float(dur_cfg["targetDurationSeconds"]) if dur_cfg and dur_cfg.get("targetDurationSeconds") else None

    # 1. Screen recording & visual asset authenticity + replacement checklist
    screen_scenes = [s for s in scenes if s.get("type") in {"screen_recording", "video"}]
    image_scenes = [s for s in scenes if s.get("type") in {"ai_image", "image"}]
    replacement_checklist: list[dict[str, Any]] = []
    verified_media_count = 0
    illustrative_media_count = 0

    for sc in screen_scenes + image_scenes:
        raw_src = str(sc.get("sourceAsset") or sc.get("src") or "")
        is_ill = bool(sc.get("illustrative") or is_synthetic_fixture_asset(raw_src))
        if is_ill:
            illustrative_media_count += 1
            rec = (
                "Replace with genuine 1080p/16:9 workflow or terminal capture"
                if sc.get("type") in {"screen_recording", "video"}
                else "Replace with crisp diagram export or custom editorial visual"
            )
            replacement_checklist.append(
                {
                    "sceneId": sc.get("id"),
                    "sceneType": sc.get("type"),
                    "currentAsset": raw_src,
                    "status": "illustrative_placeholder",
                    "actionRequired": rec,
                }
            )
        else:
            verified_media_count += 1

    if screen_scenes and illustrative_media_count == 0:
        sr_auth_status = "verified_screen_recordings"
    elif illustrative_media_count > 0 and verified_media_count == 0:
        sr_auth_status = "illustrative_placeholders_only"
    elif illustrative_media_count > 0 and verified_media_count > 0:
        sr_auth_status = "mixed_verified_and_illustrative"
    elif image_scenes:
        sr_auth_status = "verified_images_no_screen_recording"
    else:
        sr_auth_status = "no_external_media_code_or_diagram_only"

    # 2. Narration completeness
    word_count = len(captions) if captions else sum(
        len(str(sc.get("text") or "").split()) for sc in sentence_captions
    )
    narration_complete = (
        not has_narration
        or (
            bool((probe or {}).get("hasAudio", True))
            and (audio_duration_seconds is None or actual_sec >= audio_duration_seconds - 0.5)
            and word_count > 0
        )
    )

    # 3. Caption readability
    cap_mode = caption_cfg.get("mode", "word")
    chunk_stats = _estimate_caption_chunk_stats(captions)
    caption_status = (
        "readable"
        if (len(captions) > 0 or len(sentence_captions) > 0 or not has_narration)
        and chunk_stats["longIdentifierLines"] <= 2
        else "review_long_caption_lines"
    )

    # 4. Visual relevance & story structure coverage
    story_roles = [str(s.get("role")) for s in scenes if s.get("role")]
    visual_status = (
        "structured_scenes"
        if (scenes and ("hook" in story_roles or len(scenes) >= 3))
        else ("legacy_slides" if slides else "minimal")
    )

    # 5. CTA alignment
    cta_scene = next((s for s in reversed(scenes) if s.get("role") == "cta"), None) or (
        scenes[-1] if scenes else None
    )
    if cta_scene is None:
        cta_status = "legacy_slide_manual_check"
        cta_detail = "Legacy slide script; confirm final slide aligns with spoken CTA."
    else:
        cta_type = cta_scene.get("type")
        cta_speech = str(cta_scene.get("narrationSegment") or "").lower()
        speaks_follow = any(k in cta_speech for k in ("follow", "subscribe", "weekly", "week", "taskeen"))
        if cta_type == "code" and speaks_follow:
            cta_status = "mismatch_code_visual_on_cta"
            cta_detail = (
                f"Scene '{cta_scene.get('id')}' uses code snippet during a follow/channel CTA narration."
            )
        elif cta_scene.get("role") == "cta" and cta_type == "text":
            cta_status = "aligned"
            cta_detail = f"Dedicated text CTA scene '{cta_scene.get('id')}' matches closing narration."
        else:
            cta_status = "needs_manual_review"
            cta_detail = f"Closing scene '{cta_scene.get('id')}' ({cta_type}) should be verified visually."

    manual_state = (
        approval_status
        if approval_status in {"approved", "rejected", "revision_requested"}
        else "pending_manual_review"
    )

    return {
        "technicalQcStatus": {
            "status": tech_status,
            "passed": tech_passed,
            "errorCount": len(tech_errors),
            "warningCount": len(tech_warnings),
        },
        "actualDuration": {
            "seconds": round(actual_sec, 2),
            "targetSeconds": target_sec,
            "mode": dur_cfg.get("mode") if dur_cfg else "legacy",
            "varianceSeconds": round(actual_sec - target_sec, 2) if target_sec else None,
        },
        "narrationCompleteness": {
            "complete": narration_complete,
            "hasNarration": has_narration,
            "wordCount": word_count,
            "audioDurationSeconds": round(audio_duration_seconds, 2) if audio_duration_seconds else None,
            "pacing": pacing_info or {},
        },
        "captionReadability": {
            "status": caption_status,
            "mode": cap_mode,
            "wordCaptions": len(captions),
            "sentenceCaptions": len(sentence_captions),
            "estimatedLineCount": chunk_stats["lineCount"],
            "maxLineChars": chunk_stats["maxLineChars"],
            "longIdentifierLines": chunk_stats["longIdentifierLines"],
        },
        "visualRelevance": {
            "status": visual_status,
            "sceneCount": len(scenes),
            "slideCount": len(slides),
            "storyRoles": story_roles,
            "missingAssets": len((asset_validation or {}).get("missingAssets") or []),
        },
        "screenRecordingAuthenticity": {
            "status": sr_auth_status,
            "verifiedMediaCount": verified_media_count,
            "illustrativePlaceholderCount": illustrative_media_count,
            "replacementChecklist": replacement_checklist,
        },
        "ctaAlignment": {
            "status": cta_status,
            "detail": cta_detail,
        },
        "manualReviewStatus": {
            "status": manual_state,
            "requiresManualApproval": True,
            "autoApproved": False,
        },
    }


def write_qc_report(qc_report_path: str, qc_result: dict[str, Any]) -> None:
    """Persist machine-readable QC report atomically."""
    os.makedirs(os.path.dirname(qc_report_path) or ".", exist_ok=True)
    tmp = f"{qc_report_path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(qc_result, f, indent=2, ensure_ascii=False)
    os.replace(tmp, qc_report_path)
