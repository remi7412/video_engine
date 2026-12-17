"""TDD tests for client baseVideo edit mode: word timestamps, crop/offset, and unbranded output."""

import json
import os
import unittest
from unittest.mock import patch

import build_short
from engine.schema import validate_script_data


class TestClientBaseVideoEdit(unittest.TestCase):
    def test_validate_accepts_base_video_scale_and_offset_y(self) -> None:
        data = {
            "hookTitle": "December Classroom Chaos? 3 Free Fixes",
            "channelHandle": "",
            "styleMode": "reelShowcase",
            "captionStyle": "dynamic-row",
            "captionY": "62%",
            "captionBackdrop": True,
            "baseVideo": "input_reel.mp4",
            "baseVideoScale": 1.12,
            "baseVideoOffsetY": 35,
            "keepBaseAudio": True,
            "narration": "Kindergarten, first grade teachers, here are three websites.",
            "slides": [{"badge": "PROBLEM • DECEMBER CHAOS", "motion": "zoom-in"}],
        }
        validated = validate_script_data(data, "client_test.json")
        self.assertEqual(validated["baseVideoScale"], 1.12)
        self.assertEqual(validated["baseVideoOffsetY"], 35)

    def test_validate_rejects_invalid_base_video_scale_and_offset_y(self) -> None:
        base = {
            "hookTitle": "Test",
            "baseVideo": "input_reel.mp4",
            "slides": [{"badge": "S1"}],
        }
        with self.assertRaises(ValueError):
            validate_script_data({**base, "baseVideoScale": 0}, "bad_scale.json")
        with self.assertRaises(ValueError):
            validate_script_data({**base, "baseVideoOffsetY": "35px"}, "bad_offset.json")

    def test_resolve_channel_branding_clears_defaults_when_handle_empty(self) -> None:
        unbranded = build_short.resolve_channel_branding({"channelHandle": ""})
        self.assertEqual(unbranded["channelHandle"], "")
        self.assertEqual(unbranded["channelName"], "")
        self.assertEqual(unbranded["channelTagline"], "")

        branded = build_short.resolve_channel_branding({})
        self.assertEqual(branded["channelHandle"], "@taskeen_aiops")
        self.assertEqual(branded["channelName"], "Taskeen AIOps")

    def test_transcribe_or_align_base_video_uses_proportional_fallback(self) -> None:
        with patch("build_short._try_whisper_word_timestamps", return_value=[]):
            captions = build_short.transcribe_or_align_base_video(
                base_video_fs="public/input_reel.mp4",
                narration_text="One two three four",
                base_dur_sec=4.0,
                explicit_captions=None,
            )
        self.assertEqual(len(captions), 4)
        self.assertEqual(captions[0]["word"], "One")
        self.assertEqual(captions[0]["startFrame"], 0)
        self.assertEqual(captions[-1]["word"], "four")
        self.assertEqual(captions[-1]["endFrame"], 120)

    def test_client_teacher_reel_json_exists_and_validates(self) -> None:
        path = os.path.join("scripts", "client_teacher_reel.json")
        with open(path, "r", encoding="utf-8-sig") as f:
            raw = f.read().strip()
        self.assertTrue(len(raw) > 0, "scripts/client_teacher_reel.json must not be empty")
        data = json.loads(raw)
        validate_script_data(data, path)
        self.assertEqual(data.get("channelHandle"), "")
        self.assertTrue(data.get("keepBaseAudio"))
        self.assertEqual(data.get("baseVideoScale"), 1.12)
        self.assertEqual(data.get("baseVideoOffsetY"), 35)
        self.assertEqual(len(data.get("slides", [])), 4)


if __name__ == "__main__":
    unittest.main()
