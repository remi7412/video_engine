"""Automated tests for Taskeen AIOps flexible duration support (20s-90s+ and legacy)."""

import glob
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from engine.backlog import add_backlog_item
from engine.duration import (
    FPS,
    analyze_narration_pacing,
    compute_intelligent_scene_timings,
    resolve_duration_config,
)
from engine.planner import generate_weekly_plan
from engine.qc import run_quality_checks
from engine.reporting import generate_weekly_report
from engine.schema import validate_script_data


def _make_captions(word_count: int, duration_sec: float) -> list[dict]:
    total_frames = max(FPS, int(round(duration_sec * FPS)))
    per_word = max(1.0, (total_frames - FPS) / max(1, word_count))
    caps = []
    for i in range(word_count):
        sf = int(round(i * per_word))
        ef = max(sf + 1, int(round((i + 1) * per_word)) - 1)
        caps.append({"word": f"word{i}", "startFrame": sf, "endFrame": ef})
    return caps


def _make_story_scenes(num_words_each: list[int]) -> list[dict]:
    roles = ["hook", "problem", "context", "demonstration", "explanation", "result", "cta"]
    scenes = []
    for idx, wc in enumerate(num_words_each):
        role = roles[idx % len(roles)]
        scenes.append(
            {
                "id": f"scene-{idx + 1}",
                "type": "code" if idx % 2 == 0 else "text",
                "role": role,
                "badge": f"Step {idx + 1}",
                "codeTitle": "agent.py",
                "codeSnippet": "print('ok')",
                "title": f"Section {idx + 1}",
                "bulletPoints": ["Point A", "Point B"],
                "narrationSegment": " ".join(f"w{j}" for j in range(wc)),
            }
        )
    return scenes


class TestFlexibleDuration(unittest.TestCase):
    def test_01_legacy_scripts_unchanged_without_duration(self) -> None:
        files = sorted(glob.glob(os.path.join("scripts", "*.json")))
        self.assertGreaterEqual(len(files), 13)
        for path in files:
            with open(path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
            validate_script_data(data, path)
            self.assertIsNone(resolve_duration_config(data))

    def _run_duration_qc_case(self, mode: str, target_s: float, min_s: float, max_s: float, actual_s: float) -> dict:
        cfg = resolve_duration_config(
            {
                "duration": {
                    "mode": mode,
                    "targetDurationSeconds": target_s,
                    "minimumDurationSeconds": min_s,
                    "maximumDurationSeconds": max_s,
                }
            }
        )
        assert cfg is not None
        word_count = max(20, int(round((actual_s / 60.0) * 145)))
        captions = _make_captions(word_count, actual_s)
        total_frames = int(round(actual_s * FPS))
        scenes_in = _make_story_scenes([max(5, word_count // 5)] * 5)
        timed_scenes, final_frames = compute_intelligent_scene_timings(
            scenes_in, total_frames, captions=captions, fps=FPS
        )
        self.assertEqual(timed_scenes[0]["startFrame"], 0)
        self.assertEqual(timed_scenes[-1]["endFrame"] + 1, final_frames)

        props = {
            "hookTitle": f"Test {actual_s}s Short",
            "channelName": "Taskeen AIOps",
            "channelHandle": "@taskeen_aiops",
            "duration": cfg,
            "actualDurationSeconds": round(final_frames / FPS, 2),
            "scenes": timed_scenes,
            "slides": [],
            "captions": captions,
        }
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
            tf.write(b"dummy-mp4-data")
            mp4_path = tf.name
        try:
            fake_probe = {
                "duration": final_frames / FPS,
                "sizeBytes": 100000,
                "hasVideo": True,
                "hasAudio": True,
                "videoCodec": "h264",
                "width": 1080,
                "height": 1920,
                "fps": 30.0,
                "audioCodec": "aac",
            }
            pacing = analyze_narration_pacing(word_count, actual_s - 0.8)
            with patch("engine.qc.find_ffprobe", return_value="ffprobe"), \
                 patch("engine.qc.probe_media", return_value=fake_probe), \
                 patch("engine.qc._probe_stream_durations", return_value=(final_frames / FPS, actual_s - 0.5)):
                return run_quality_checks(
                    mp4_path=mp4_path,
                    props=props,
                    has_narration=True,
                    has_props_json=True,
                    has_render_log=False,
                    audio_duration_seconds=actual_s - 0.5,
                    pacing_info=pacing,
                )
        finally:
            if os.path.exists(mp4_path):
                os.remove(mp4_path)

    def test_02_25_second_quick_video(self) -> None:
        qc = self._run_duration_qc_case("quick", 25, 20, 30, 25.0)
        self.assertTrue(qc["passed"], qc["errors"])
        self.assertEqual(qc["status"], "passed")

    def test_03_45_second_extended_video(self) -> None:
        qc = self._run_duration_qc_case("extended", 48, 45, 60, 45.0)
        self.assertTrue(qc["passed"], qc["errors"])

    def test_04_60_second_extended_video(self) -> None:
        qc = self._run_duration_qc_case("extended", 55, 45, 60, 60.0)
        self.assertTrue(qc["passed"], qc["errors"])

    def test_05_75_second_deep_dive_video(self) -> None:
        qc = self._run_duration_qc_case("deep_dive", 75, 60, 90, 75.0)
        self.assertTrue(qc["passed"], qc["errors"])

    def test_06_90_second_deep_dive_video(self) -> None:
        qc = self._run_duration_qc_case("deep_dive", 85, 60, 90, 90.0)
        self.assertTrue(qc["passed"], qc["errors"])

    def test_07_narration_longer_than_target_not_truncated(self) -> None:
        # 72s narration with 45-60s target: must preserve 72s scenes & fail duration_within_bounds (exceeds max)
        qc = self._run_duration_qc_case("extended", 55, 45, 60, 72.0)
        self.assertFalse(qc["passed"])
        self.assertTrue(any("exceeds maximum" in e for e in qc["errors"]), qc["errors"])
        audio_ok = next(c for c in qc["checks"] if c["name"] == "audio_not_truncated")
        self.assertTrue(audio_ok["passed"])

    def test_08_narration_shorter_than_minimum_not_stretched(self) -> None:
        # 18s narration with 45-60s configured minimum: must NOT fake-stretch to 45s; QC catches below minimum
        qc = self._run_duration_qc_case("extended", 55, 45, 60, 18.0)
        self.assertFalse(qc["passed"])
        self.assertTrue(any("below minimum" in e for e in qc["errors"]), qc["errors"])

    def test_09_caption_synchronization_and_gap_detection(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
            tf.write(b"dummy")
            mp4_path = tf.name
        try:
            props = {
                "hookTitle": "Caption Timing Test",
                "channelName": "Taskeen AIOps",
                "channelHandle": "@taskeen_aiops",
                "scenes": [
                    {"id": "s1", "type": "code", "codeSnippet": "x=1", "startFrame": 0, "endFrame": 449},
                    {"id": "s2", "type": "code", "codeSnippet": "y=2", "startFrame": 450, "endFrame": 899},
                ],
                "slides": [],
                "captions": [
                    {"word": "First", "startFrame": 0, "endFrame": 20},
                    {"word": "Second", "startFrame": 320, "endFrame": 340},  # 10s silent gap > 8s
                ],
            }
            fake_probe = {
                "duration": 30.0, "sizeBytes": 1000, "hasVideo": True, "hasAudio": True,
                "videoCodec": "h264", "width": 1080, "height": 1920, "fps": 30.0, "audioCodec": "aac",
            }
            with patch("engine.qc.find_ffprobe", return_value="ffprobe"), \
                 patch("engine.qc.probe_media", return_value=fake_probe), \
                 patch("engine.qc._probe_stream_durations", return_value=(30.0, 29.8)):
                qc = run_quality_checks(mp4_path, props, has_narration=True, has_props_json=True, has_render_log=False)
            self.assertTrue(any("gaps_gt_8s=1" in w for w in qc["warnings"]), qc["warnings"])
        finally:
            if os.path.exists(mp4_path):
                os.remove(mp4_path)

    def test_10_qc_detects_abrupt_audio_truncation_and_scene_gaps(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
            tf.write(b"dummy")
            mp4_path = tf.name
        try:
            props = {
                "hookTitle": "Scene Gap & Truncation Test",
                "channelName": "Taskeen AIOps",
                "channelHandle": "@taskeen_aiops",
                "scenes": [
                    {"id": "s1", "type": "code", "codeSnippet": "x=1", "startFrame": 0, "endFrame": 299},
                    {"id": "s2", "type": "code", "codeSnippet": "y=2", "startFrame": 330, "endFrame": 599},  # gap frames 300..329
                ],
                "slides": [],
                "captions": _make_captions(20, 20.0),
            }
            fake_probe = {
                "duration": 20.0, "sizeBytes": 1000, "hasVideo": True, "hasAudio": True,
                "videoCodec": "h264", "width": 1080, "height": 1920, "fps": 30.0, "audioCodec": "aac",
            }
            with patch("engine.qc.find_ffprobe", return_value="ffprobe"), \
                 patch("engine.qc.probe_media", return_value=fake_probe), \
                 patch("engine.qc._probe_stream_durations", return_value=(20.0, 20.0)):
                qc = run_quality_checks(
                    mp4_path, props, has_narration=True, has_props_json=True,
                    has_render_log=False, audio_duration_seconds=28.0,
                )
            self.assertFalse(qc["passed"])
            self.assertTrue(any("scene_timeline_continuous" in e for e in qc["errors"]), qc["errors"])
            self.assertTrue(any("audio_not_truncated" in e for e in qc["errors"]), qc["errors"])
        finally:
            if os.path.exists(mp4_path):
                os.remove(mp4_path)

    def test_11_mixed_durations_planner_and_reporting(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bp = os.path.join(td, "backlog.json")
            cp = os.path.join(td, "cfg.json")
            pd = os.path.join(td, "plans")
            jd = os.path.join(td, "jobs")
            rd = os.path.join(td, "reports")

            items = [
                ("vid_25s", "AI Systems and Agents", "quick", 25.0, 26.5, 40.0),
                ("vid_55s", "n8n and Workflow Automation", "extended", 55.0, 54.0, 62.0),
                ("vid_75s", "Python and Technical Tutorials", "deep_dive", 75.0, 76.5, 81.0),
            ]
            for vid, cat, mode, tgt, act, ren in items:
                add_backlog_item(
                    {"id": vid, "topic": vid, "category": cat, "status": "approved", "targetWeek": "2026-W50"},
                    bp,
                )
                os.makedirs(os.path.join(jd, vid), exist_ok=True)
                with open(os.path.join(jd, vid, "metadata.json"), "w", encoding="utf-8") as mf:
                    json.dump(
                        {
                            "videoId": vid,
                            "status": "approved",
                            "durationMode": mode,
                            "targetDurationSeconds": tgt,
                            "actualDurationSeconds": act,
                            "durationVarianceSeconds": round(act - tgt, 2),
                            "renderDurationSeconds": ren,
                            "qualityControl": {
                                "checkedAt": "2026-12-09T03:00:00+00:00",
                                "status": "passed",
                                "passed": True,
                                "technicalQc": {"status": "passed", "passed": True, "errors": []},
                            },
                        },
                        mf,
                    )

            plan = generate_weekly_plan("2026-W50", bp, cp, pd)
            self.assertEqual(len(plan["slots"]), 3)
            self.assertIn("recommendedDuration", plan["slots"][0])
            self.assertEqual(plan["slots"][0]["recommendedDuration"]["minimumDurationSeconds"], 45)
            self.assertEqual(plan["slots"][2]["recommendedDuration"]["minimumDurationSeconds"], 30)

            rep = generate_weekly_report("2026-W50", bp, cp, pd, jobs_dir=jd, reports_dir=rd)
            m = rep["metrics"]
            # Average video duration: (26.5 + 54.0 + 76.5) / 3 = 52.33s (distinct from render duration 61.0s)
            self.assertAlmostEqual(m["avgActualDurationSeconds"], 52.33, places=2)
            self.assertAlmostEqual(m["avgRenderDurationSeconds"], 61.0, places=2)
            self.assertEqual(m["durationModeBreakdown"], {"quick": 1, "extended": 1, "deep_dive": 1})

    def test_12_production_readiness_and_token_alignment(self) -> None:
        raw_scenes = [
            {
                "id": "01-hook",
                "type": "text",
                "role": "hook",
                "title": "Hook",
                "narrationSegment": "Single-API agents fail on 429 timeouts.",
            },
            {
                "id": "02-demo",
                "type": "screen_recording",
                "role": "demonstration",
                "src": "jobs/demo/assets/recordings/01_screen_demo_16x9.mp4",
                "sourceAsset": "fixtures/assets/screen_demo_16x9.mp4",
                "illustrative": True,
                "narrationSegment": "Fallback branches keep requests running.",
            },
            {
                "id": "03-cta",
                "type": "code",
                "role": "cta",
                "codeTitle": "agent.py",
                "codeSnippet": "pass",
                "narrationSegment": "Follow Taskeen AIOps weekly.",
            },
        ]
        # Notice TTS WordBoundary splits "Single-API" -> "Single", "API"
        caps = [
            {"word": "Single", "startFrame": 3, "endFrame": 12},
            {"word": "API", "startFrame": 13, "endFrame": 22},
            {"word": "agents", "startFrame": 23, "endFrame": 34},
            {"word": "fail", "startFrame": 35, "endFrame": 44},
            {"word": "on", "startFrame": 45, "endFrame": 50},
            {"word": "429", "startFrame": 51, "endFrame": 65},
            {"word": "timeouts", "startFrame": 66, "endFrame": 80},
            {"word": "Fallback", "startFrame": 96, "endFrame": 108},
            {"word": "branches", "startFrame": 109, "endFrame": 122},
            {"word": "keep", "startFrame": 123, "endFrame": 132},
            {"word": "requests", "startFrame": 133, "endFrame": 148},
            {"word": "running", "startFrame": 149, "endFrame": 162},
            {"word": "Follow", "startFrame": 178, "endFrame": 190},
            {"word": "Taskeen", "startFrame": 191, "endFrame": 205},
            {"word": "AIOps", "startFrame": 206, "endFrame": 220},
            {"word": "weekly", "startFrame": 221, "endFrame": 240},
        ]
        timed, final_frames = compute_intelligent_scene_timings(raw_scenes, 270, captions=caps, fps=FPS)
        # Scene 1 must finish inside the 80..96 pause between "timeouts" and "Fallback"
        self.assertEqual(final_frames, 270)
        self.assertGreaterEqual(timed[0]["endFrame"], 80)
        self.assertLess(timed[0]["endFrame"], 96)
        # Scene 2 must finish inside the 162..178 pause between "running" and "Follow"
        self.assertGreaterEqual(timed[1]["endFrame"], 162)
        self.assertLess(timed[1]["endFrame"], 178)

        props = {
            "hookTitle": "Alignment & Readiness Test",
            "channelName": "Taskeen AIOps",
            "channelHandle": "@taskeen_aiops",
            "duration": resolve_duration_config(
                {"duration": {"mode": "quick", "targetDurationSeconds": 10, "minimumDurationSeconds": 8, "maximumDurationSeconds": 15}}
            ),
            "scenes": timed,
            "slides": [],
            "captions": caps,
        }
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
            tf.write(b"dummy-mp4")
            mp4_path = tf.name
        try:
            with patch("engine.qc.probe_media", return_value={
                "hasVideo": True, "hasAudio": True, "videoCodec": "h264", "audioCodec": "aac",
                "width": 1080, "height": 1920, "fps": 30.0, "duration": 9.0, "sizeBytes": 12000,
            }), patch("engine.qc._probe_stream_durations", return_value=(9.0, 9.0)):
                qc = run_quality_checks(mp4_path, props, has_narration=True, audio_duration_seconds=8.5)
            chk = qc.get("productionReadinessChecklist")
            self.assertIsNotNone(chk)
            self.assertEqual(chk["technicalQcStatus"]["status"], "passed")
            self.assertEqual(chk["manualReviewStatus"]["status"], "pending_manual_review")
            self.assertFalse(chk["manualReviewStatus"]["autoApproved"])
            self.assertEqual(chk["screenRecordingAuthenticity"]["status"], "illustrative_placeholders_only")
            self.assertEqual(len(chk["screenRecordingAuthenticity"]["replacementChecklist"]), 1)
            self.assertEqual(chk["ctaAlignment"]["status"], "mismatch_code_visual_on_cta")
        finally:
            if os.path.exists(mp4_path):
                os.remove(mp4_path)


if __name__ == "__main__":
    unittest.main()
