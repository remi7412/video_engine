"""TDD tests for reelShowcase style mode, captionStyle, slide media/gradients, and BGM resolution."""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

import build_short
from engine.schema import validate_script_data
from engine.templates import apply_template_defaults


class TestReelShowcase(unittest.TestCase):
    def test_validate_accepts_reel_showcase_fields(self) -> None:
        data = {
            "hookTitle": "3 Free AI Tools You Need",
            "channelHandle": "@taskeen_aiops",
            "styleMode": "reelShowcase",
            "captionStyle": "pill",
            "bgMusic": "bg_music.mp3",
            "narration": "Aaj dekhte hain teen kamaal ke AI tools.",
            "slides": [
                {
                    "badge": "Hook",
                    "title": "3 Free AI Tools",
                    "bgGradient": "linear-gradient(135deg, #0F172A 0%, #312E81 100%)",
                },
                {
                    "badge": "Tool 01",
                    "mediaSrc": "demos/tool1.mp4",
                },
                {
                    "badge": "Tool 02",
                    "mediaSrc": "demos/tool2.png",
                },
                {
                    "badge": "Tool 03",
                    "bgGradient": "linear-gradient(135deg, #022C22 0%, #065F46 100%)",
                },
            ],
        }
        validated = validate_script_data(data, "inline_test.json")
        self.assertEqual(validated["styleMode"], "reelShowcase")
        self.assertEqual(validated["captionStyle"], "pill")

    def test_validate_rejects_invalid_style_mode_and_caption_style(self) -> None:
        base = {
            "hookTitle": "Test Hook",
            "narration": "Hello world",
            "slides": [{"badge": "Step 1", "codeTitle": "a.py", "codeSnippet": "x = 1"}],
        }
        with self.assertRaises(ValueError):
            validate_script_data({**base, "styleMode": "unknownMode"}, "bad_style.json")
        with self.assertRaises(ValueError):
            validate_script_data({**base, "captionStyle": "karaoke"}, "bad_caption.json")

    def test_build_timed_slides_preserves_bg_gradient_and_media_src(self) -> None:
        raw_slides = [
            {
                "badge": "Hook",
                "title": "3 AI Tools",
                "subtitle": "Save hours every week",
                "bgGradient": "linear-gradient(135deg, #0F172A 0%, #1E1B4B 100%)",
            },
            {
                "badge": "01 • Tool One",
                "mediaSrc": "/demos/tool1.mp4",
            },
            {
                "badge": "02 • Tool Two",
                "mediaSrc": "demos\\tool2.png",
            },
            {
                "badge": "03 • Tool Three",
                "bgGradient": "linear-gradient(135deg, #111827 0%, #0F766E 100%)",
            },
        ]
        timed = build_short.build_timed_slides(raw_slides, 900)
        self.assertEqual(len(timed), 4)
        self.assertEqual(timed[0]["startFrame"], 0)
        self.assertEqual(timed[-1]["endFrame"], 900)
        self.assertEqual(
            timed[0]["bgGradient"],
            "linear-gradient(135deg, #0F172A 0%, #1E1B4B 100%)",
        )
        self.assertEqual(timed[0]["title"], "3 AI Tools")
        self.assertEqual(timed[0]["subtitle"], "Save hours every week")
        self.assertEqual(timed[1]["mediaSrc"], "demos/tool1.mp4")
        self.assertEqual(timed[2]["mediaSrc"], "demos/tool2.png")

    def test_build_timed_slides_weighted_duration_seconds(self) -> None:
        raw_slides = [
            {"badge": "Hook", "durationSeconds": 3.0},
            {"badge": "Tool 1", "durationSeconds": 9.0},
            {"badge": "Tool 2", "durationSeconds": 9.0},
            {"badge": "Tool 3", "durationSeconds": 9.0},
        ]
        timed = build_short.build_timed_slides(raw_slides, 900)
        self.assertEqual(timed[0]["startFrame"], 0)
        self.assertLess(timed[0]["endFrame"], 150)
        self.assertEqual(timed[-1]["endFrame"], 900)
        for i in range(1, len(timed)):
            self.assertEqual(timed[i]["startFrame"], timed[i - 1]["endFrame"] + 1)

    def test_resolve_bg_music_supports_alias_and_missing_file_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            existing_bgm = os.path.join(td, "bg_music.mp3")
            with open(existing_bgm, "wb") as f:
                f.write(b"ID3test")

            with patch.object(build_short, "PUBLIC_DIR", td):
                enabled, rel, vol = build_short.resolve_bg_music(
                    {"styleMode": "reelShowcase"}, disable_music_cli=False
                )
                self.assertTrue(enabled)
                self.assertEqual(rel, "bg_music.mp3")
                self.assertAlmostEqual(vol, 0.12)

                enabled_def, _, vol_def = build_short.resolve_bg_music(
                    {}, disable_music_cli=False
                )
                self.assertTrue(enabled_def)
                self.assertAlmostEqual(vol_def, 0.08)

                enabled_off, _, _ = build_short.resolve_bg_music(
                    {"styleMode": "reelShowcase", "bgMusic": ""},
                    disable_music_cli=False,
                )
                self.assertFalse(enabled_off)

                enabled_missing, _, _ = build_short.resolve_bg_music(
                    {"styleMode": "reelShowcase", "bgMusic": "does_not_exist.mp3"},
                    disable_music_cli=False,
                )
                self.assertFalse(enabled_missing)

                templated = apply_template_defaults(
                    {"template": "ai_explainer", "styleMode": "reelShowcase"}
                )
                enabled_tpl, _, vol_tpl = build_short.resolve_bg_music(
                    templated, disable_music_cli=False
                )
                self.assertTrue(enabled_tpl)
                self.assertAlmostEqual(vol_tpl, 0.12)

    def test_legacy_script_01_still_valid_and_defaults_preserved(self) -> None:
        script_path = os.path.join("scripts", "01_llm_fallback.json")
        with open(script_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        validated = validate_script_data(data, script_path)
        self.assertNotIn("styleMode", validated)
        self.assertNotIn("captionStyle", validated)

    def test_reel_3_ai_tools_sample_script_schema(self) -> None:
        script_path = os.path.join("scripts", "reel_3_ai_tools.json")
        self.assertTrue(os.path.isfile(script_path), "scripts/reel_3_ai_tools.json must exist")
        with open(script_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        validate_script_data(data, script_path)
        self.assertEqual(data.get("styleMode"), "reelShowcase")
        self.assertEqual(data.get("captionStyle"), "pill")
        self.assertEqual(data.get("channelHandle"), "@taskeen_aiops")
        self.assertEqual(len(data.get("slides", [])), 4)


if __name__ == "__main__":
    unittest.main()
