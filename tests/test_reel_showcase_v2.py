"""TDD tests for reelShowcase v2: dynamic-row captions, motion, sfxEvents, and baseVideo edit mode."""

import os
import tempfile
import unittest
from unittest.mock import patch

import build_short
from engine.schema import validate_script_data


class TestReelShowcaseV2(unittest.TestCase):
    def test_validate_accepts_dynamic_row_motion_sfx_and_base_video(self) -> None:
        data = {
            "hookTitle": "Edit Existing Reel",
            "channelHandle": "@taskeen_aiops",
            "styleMode": "reelShowcase",
            "captionStyle": "dynamic-row",
            "captionY": "62%",
            "captionBackdrop": True,
            "baseVideo": "input_reel.mp4",
            "keepBaseAudio": True,
            "bgMusic": "bg_music.mp3",
            "sfxEvents": [
                {"atSecond": 0.2, "file": "sfx/whoosh.mp3", "volume": 0.35},
                {"atSecond": 4.5, "file": "sfx/pop.mp3"},
            ],
            "slides": [
                {"badge": "Hook", "motion": "zoom-in"},
                {"badge": "Beat 2", "motion": "punch"},
                {"badge": "Beat 3", "motion": "zoom-out"},
                {"badge": "Beat 4", "motion": "none"},
            ],
        }
        validated = validate_script_data(data, "base_edit.json")
        self.assertEqual(validated["captionStyle"], "dynamic-row")
        self.assertTrue(validated["captionBackdrop"])
        self.assertEqual(validated["baseVideo"], "input_reel.mp4")

    def test_validate_allows_base_video_without_slides_or_narration(self) -> None:
        data = {
            "hookTitle": "Quick Reel Polish",
            "styleMode": "reelShowcase",
            "captionStyle": "dynamic-row",
            "baseVideo": "input_reel.mp4",
            "keepBaseAudio": True,
        }
        validated = validate_script_data(data, "minimal_base.json")
        self.assertEqual(validated["baseVideo"], "input_reel.mp4")

    def test_validate_rejects_invalid_motion_sfx_and_caption_props(self) -> None:
        base = {
            "hookTitle": "Test",
            "narration": "Hello world",
            "slides": [{"badge": "S1"}],
        }
        with self.assertRaises(ValueError):
            validate_script_data(
                {**base, "slides": [{"badge": "S1", "motion": "spin"}]},
                "bad_motion.json",
            )
        with self.assertRaises(ValueError):
            validate_script_data(
                {**base, "sfxEvents": [{"atSecond": -1, "file": "sfx/a.mp3"}]},
                "bad_sfx_time.json",
            )
        with self.assertRaises(ValueError):
            validate_script_data(
                {**base, "sfxEvents": [{"atSecond": 1.0, "file": "sfx/a.mp3", "volume": 1.5}]},
                "bad_sfx_vol.json",
            )
        with self.assertRaises(ValueError):
            validate_script_data(
                {**base, "captionBackdrop": "yes"},
                "bad_backdrop.json",
            )

    def test_build_timed_slides_preserves_motion(self) -> None:
        raw_slides = [
            {"badge": "1", "motion": "zoom-in"},
            {"badge": "2", "motion": "zoom-out"},
            {"badge": "3", "motion": "punch"},
            {"badge": "4", "motion": "none"},
        ]
        timed = build_short.build_timed_slides(raw_slides, 600)
        self.assertEqual([s.get("motion") for s in timed], ["zoom-in", "zoom-out", "punch", "none"])

    def test_resolve_base_video_matches_exact_duration(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            video_path = os.path.join(td, "input_reel.mp4")
            with open(video_path, "wb") as f:
                f.write(b"fake-mp4")

            with patch.object(build_short, "PUBLIC_DIR", td), patch(
                "build_short.probe_media",
                return_value={"duration": 18.5, "hasVideo": True, "hasAudio": True},
            ):
                rel_path, duration_sec, total_frames = build_short.resolve_base_video(
                    raw_base_video="input_reel.mp4",
                    script_path="scripts/edit.json",
                    video_id="edit",
                )
                self.assertEqual(rel_path, "input_reel.mp4")
                self.assertAlmostEqual(duration_sec, 18.5)
                self.assertEqual(total_frames, 555)

    def test_normalize_sfx_events(self) -> None:
        events = build_short.normalize_sfx_events(
            [
                {"atSecond": 0.2, "file": "/sfx\\whoosh.mp3", "volume": 0.35},
                {"atSecond": 3, "file": "sfx/pop.mp3"},
            ]
        )
        self.assertEqual(
            events,
            [
                {"atSecond": 0.2, "file": "sfx/whoosh.mp3", "volume": 0.35},
                {"atSecond": 3.0, "file": "sfx/pop.mp3", "volume": 0.35},
            ],
        )


if __name__ == "__main__":
    unittest.main()
