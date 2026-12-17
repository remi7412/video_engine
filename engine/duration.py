"""Flexible duration presets, validation, and narration-aligned scene pacing for Taskeen AIOps."""

import re
from typing import Any

FPS = 30

DURATION_MODES: dict[str, dict[str, float]] = {
    "quick": {
        "minimumDurationSeconds": 20.0,
        "targetDurationSeconds": 25.0,
        "maximumDurationSeconds": 30.0,
    },
    "standard": {
        "minimumDurationSeconds": 30.0,
        "targetDurationSeconds": 38.0,
        "maximumDurationSeconds": 45.0,
    },
    "extended": {
        "minimumDurationSeconds": 45.0,
        "targetDurationSeconds": 55.0,
        "maximumDurationSeconds": 60.0,
    },
    "deep_dive": {
        "minimumDurationSeconds": 60.0,
        "targetDurationSeconds": 75.0,
        "maximumDurationSeconds": 90.0,
    },
}

ALL_DURATION_MODES = set(DURATION_MODES.keys()) | {"custom"}

STORY_ROLES = {
    "hook",
    "problem",
    "context",
    "demonstration",
    "explanation",
    "result",
    "cta",
}


def resolve_duration_config(data: dict[str, Any]) -> dict[str, Any] | None:
    """Resolve and validate optional duration settings without altering legacy scripts.

    Returns None when no duration configuration is present so legacy scripts retain
    exact Milestone 1/2 behavior.
    """
    raw = data.get("duration")
    has_top_aliases = any(
        k in data
        for k in (
            "durationMode",
            "targetDurationSeconds",
            "minimumDurationSeconds",
            "maximumDurationSeconds",
        )
    )
    if raw is None and not has_top_aliases:
        return None

    if raw is not None and not isinstance(raw, dict):
        raise ValueError("'duration' must be an object when provided")

    cfg: dict[str, Any] = dict(raw) if isinstance(raw, dict) else {}
    if "durationMode" in data and "mode" not in cfg:
        cfg["mode"] = data["durationMode"]
    for key in ("targetDurationSeconds", "minimumDurationSeconds", "maximumDurationSeconds"):
        if key in data and key not in cfg:
            cfg[key] = data[key]

    mode = str(cfg.get("mode") or "extended").strip().lower()
    if mode not in ALL_DURATION_MODES:
        raise ValueError(
            f"Unsupported duration mode '{mode}'. Allowed: {sorted(ALL_DURATION_MODES)}"
        )

    if mode in DURATION_MODES:
        preset = DURATION_MODES[mode]
        min_s = float(cfg.get("minimumDurationSeconds", preset["minimumDurationSeconds"]))
        target_s = float(cfg.get("targetDurationSeconds", preset["targetDurationSeconds"]))
        max_s = float(cfg.get("maximumDurationSeconds", preset["maximumDurationSeconds"]))
    else:
        # Custom mode supports flexible or >90s longer Shorts when explicitly requested
        if "targetDurationSeconds" not in cfg and (
            "minimumDurationSeconds" not in cfg or "maximumDurationSeconds" not in cfg
        ):
            raise ValueError(
                "Custom duration mode requires 'targetDurationSeconds' or both 'minimumDurationSeconds' and 'maximumDurationSeconds'"
            )
        target_s = float(
            cfg.get(
                "targetDurationSeconds",
                (float(cfg.get("minimumDurationSeconds", 45.0)) + float(cfg.get("maximumDurationSeconds", 60.0))) / 2.0,
            )
        )
        min_s = float(cfg.get("minimumDurationSeconds", max(5.0, target_s * 0.85)))
        max_s = float(cfg.get("maximumDurationSeconds", max(min_s, target_s * 1.15)))

    if min_s <= 0 or target_s <= 0 or max_s <= 0:
        raise ValueError("Duration bounds must all be > 0 seconds")
    if min_s > target_s or target_s > max_s:
        raise ValueError(
            f"Invalid duration bounds: minimum ({min_s}s) <= target ({target_s}s) <= maximum ({max_s}s) must hold"
        )

    return {
        "mode": mode,
        "minimumDurationSeconds": round(min_s, 2),
        "targetDurationSeconds": round(target_s, 2),
        "maximumDurationSeconds": round(max_s, 2),
    }


def _tokenize_norm(text: str) -> list[str]:
    """Normalize punctuation/hyphens identically for script segments and TTS WordBoundaries."""
    return [tok for tok in re.sub(r"[^a-z0-9]+", " ", text.lower()).split() if tok]


def _match_scenes_to_word_captions(
    raw_scenes: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    total_frames: int,
) -> list[int] | None:
    """Allocate scene frame counts from actual WordBoundary timestamps via token alignment."""
    if not captions or not raw_scenes:
        return None

    seg_norm_lists = [
        _tokenize_norm(str(s.get("narrationSegment") or "")) for s in raw_scenes
    ]
    seg_word_counts = [len(toks) for toks in seg_norm_lists]
    if not all(c > 0 for c in seg_word_counts):
        return None

    # Build flat normalized token stream mapping back to original caption word indices
    cap_norm_tokens: list[tuple[str, int]] = []
    for idx, cap in enumerate(captions):
        toks = _tokenize_norm(str(cap.get("word") or ""))
        if toks:
            for t in toks:
                cap_norm_tokens.append((t, idx))
        else:
            cap_norm_tokens.append(("", idx))

    total_seg_words = sum(seg_word_counts)
    total_cap_words = len(captions)
    if total_seg_words == 0 or total_cap_words == 0 or not cap_norm_tokens:
        return None

    # Attempt exact sequential token alignment across scenes so hyphenated/numeric words never drift
    aligned_cap_end_indices: list[int] | None = []
    tok_cursor = 0
    matched_tokens = 0
    total_norm = len(cap_norm_tokens)

    for s_idx, s_toks in enumerate(seg_norm_lists):
        if s_idx == len(seg_norm_lists) - 1:
            aligned_cap_end_indices.append(total_cap_words - 1)
            matched_tokens += len(s_toks)
            break

        for word in s_toks:
            # Look ahead slightly in case TTS split/merged a token
            best_pos: int | None = None
            for look in range(tok_cursor, min(total_norm, tok_cursor + 5)):
                if cap_norm_tokens[look][0] == word:
                    best_pos = look
                    break
            if best_pos is not None:
                matched_tokens += 1
                tok_cursor = best_pos + 1
            elif tok_cursor < total_norm:
                tok_cursor += 1

        last_tok_idx = max(0, min(total_norm - 1, tok_cursor - 1))
        aligned_cap_end_indices.append(cap_norm_tokens[last_tok_idx][1])

    # Fall back to proportional ratio mapping when mock/test tokens don't match literal caption text
    use_token_alignment = matched_tokens >= max(2, int(total_seg_words * 0.5))

    durations: list[int] = []
    prev_frame = 0
    cum_seg_words = 0

    for idx, seg_words in enumerate(seg_word_counts):
        cum_seg_words += seg_words
        if idx == len(raw_scenes) - 1:
            dur = max(FPS, total_frames - prev_frame)
            durations.append(dur)
            break

        if use_token_alignment and aligned_cap_end_indices is not None:
            cap_idx = aligned_cap_end_indices[idx]
        else:
            cap_idx = min(
                total_cap_words - 1,
                max(0, int(round((cum_seg_words / total_seg_words) * total_cap_words)) - 1),
            )

        next_cap_start = (
            int(captions[cap_idx + 1]["startFrame"])
            if cap_idx + 1 < total_cap_words
            else int(captions[cap_idx]["endFrame"]) + 1
        )
        # Split cleanly inside any pause between segments
        cur_cap_end = int(captions[cap_idx]["endFrame"])
        boundary = cur_cap_end + max(1, (next_cap_start - cur_cap_end) // 2)
        min_end = prev_frame + FPS
        max_remaining = (len(raw_scenes) - 1 - idx) * FPS
        boundary = max(min_end, min(boundary, total_frames - max_remaining))
        dur = max(FPS, boundary - prev_frame)
        durations.append(dur)
        prev_frame += dur

    return durations


def _minimum_readable_frames(scene: dict[str, Any], fps: int = FPS) -> int:
    """Estimate minimum readable frames so dense code/text/diagram scenes don't flash too briefly."""
    s_type = scene.get("type", "code")
    if s_type == "code":
        lines = len((scene.get("codeSnippet") or "").splitlines())
        return max(fps, min(90, 36 + lines * 8))
    if s_type == "text":
        bullets = len(scene.get("bulletPoints") or [])
        return max(fps, min(90, 36 + bullets * 12))
    if s_type == "diagram":
        nodes = len(scene.get("nodes") or [])
        return max(fps, min(90, 36 + nodes * 12))
    return fps


def compute_intelligent_scene_timings(
    raw_scenes: list[dict[str, Any]],
    total_frames: int,
    captions: list[dict[str, Any]] | None = None,
    fps: int = FPS,
) -> tuple[list[dict[str, Any]], int]:
    """Compute sequential startFrame/endFrame timings matched to narration & readability.

    Never stretches a short narration artificially to fill an unrelated duration, and
    distributes extra narration frames proportionally across content scenes rather than
    dumping all overflow onto the final scene.
    """
    count = len(raw_scenes)
    if count == 0:
        return [], max(fps, total_frames)

    explicit_frames = [
        int(round(float(s["durationSeconds"]) * fps)) if s.get("durationSeconds") else None
        for s in raw_scenes
    ]

    if all(f is not None for f in explicit_frames):
        durations = [max(1, int(f)) for f in explicit_frames]  # type: ignore[arg-type]
        sum_frames = sum(durations)
        if sum_frames < total_frames:
            # Distribute extra narration frames proportionally across content scenes (prefer non-CTA)
            extra = total_frames - sum_frames
            eligible = [
                i for i, s in enumerate(raw_scenes) if s.get("role") != "cta"
            ] or list(range(count))
            eligible_sum = sum(durations[i] for i in eligible)
            allocated = 0
            for pos, i in enumerate(eligible):
                if pos == len(eligible) - 1:
                    add = extra - allocated
                else:
                    add = int(round(extra * (durations[i] / max(1, eligible_sum))))
                    allocated += add
                durations[i] += max(0, add)
        final_total = max(total_frames, sum(durations))
    else:
        matched = (
            _match_scenes_to_word_captions(raw_scenes, captions or [], total_frames)
            if all(f is None for f in explicit_frames)
            else None
        )
        if matched is not None:
            durations = matched
            final_total = max(total_frames, sum(durations))
        else:
            weights: list[int] = []
            for s, exp in zip(raw_scenes, explicit_frames):
                if exp is not None:
                    weights.append(max(1, exp))
                else:
                    txt = (s.get("narrationSegment") or s.get("caption") or "").strip()
                    word_weight = max(12, len(txt.split()) * 14)
                    read_floor = _minimum_readable_frames(s, fps)
                    weights.append(max(word_weight, read_floor))

            fixed_total = sum(f for f in explicit_frames if f is not None)
            remaining_frames = max(count * fps, total_frames - fixed_total)
            unfixed_indices = [i for i, exp in enumerate(explicit_frames) if exp is None]
            unfixed_weight = sum(weights[i] for i in unfixed_indices)

            durations = []
            for i, (w, exp) in enumerate(zip(weights, explicit_frames)):
                if exp is not None:
                    durations.append(max(1, exp))
                elif unfixed_weight > 0:
                    alloc = int(round(remaining_frames * (w / unfixed_weight)))
                    durations.append(max(fps, alloc))
                else:
                    durations.append(max(fps, remaining_frames // count))

            # Fix rounding drift on the last unfixed scene so total matches total_frames cleanly
            drift = total_frames - sum(durations)
            if drift > 0 and unfixed_indices:
                durations[unfixed_indices[-1]] += drift
            elif drift < 0 and unfixed_indices:
                last_idx = unfixed_indices[-1]
                if durations[last_idx] + drift >= fps:
                    durations[last_idx] += drift

            final_total = max(total_frames, sum(durations))

    timed_scenes: list[dict[str, Any]] = []
    cursor = 0
    for idx, (scene, dur) in enumerate(zip(raw_scenes, durations)):
        start_frame = cursor
        end_frame = (
            final_total - 1 if idx == count - 1 else cursor + dur - 1
        )
        scene_out = dict(scene)
        scene_out["startFrame"] = start_frame
        scene_out["endFrame"] = max(start_frame, end_frame)
        timed_scenes.append(scene_out)
        cursor = scene_out["endFrame"] + 1

    return timed_scenes, final_total


def analyze_narration_pacing(
    word_count: int,
    audio_duration_seconds: float,
) -> dict[str, Any]:
    """Compute speaking pace (words per minute) and detect rushed or overly sparse narration."""
    if word_count <= 0 or audio_duration_seconds <= 0.5:
        return {
            "wordCount": word_count,
            "audioDurationSeconds": round(audio_duration_seconds, 2),
            "wordsPerMinute": None,
            "status": "unknown",
        }

    wpm = round(word_count / (audio_duration_seconds / 60.0), 1)
    if wpm > 205.0:
        status = "rushed"
    elif wpm < 75.0 and audio_duration_seconds > 5.0:
        status = "sparse"
    else:
        status = "optimal"

    return {
        "wordCount": word_count,
        "audioDurationSeconds": round(audio_duration_seconds, 2),
        "wordsPerMinute": wpm,
        "status": status,
    }
