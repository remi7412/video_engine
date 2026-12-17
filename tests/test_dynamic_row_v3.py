"""TDD tests for captionPositionMode and updated client_teacher_reel.json."""

import json
import os
import unittest

from engine.schema import validate_script_data


class TestDynamicRowV3(unittest.TestCase):
    def test_validate_accepts_and_validates_caption_position_mode(self) -> None:
        base = {
            "hookTitle": "Test",
            "narration": "Hello world",
            "slides": [{"badge": "S1"}],
        }
        for mode in ("dynamic", "fixed"):
            res = validate_script_data({**base, "captionPositionMode": mode}, "ok.json")
            self.assertEqual(res["captionPositionMode"], mode)

        with self.assertRaises(ValueError):
            validate_script_data({**base, "captionPositionMode": "bouncy"}, "bad.json")

    def test_client_teacher_reel_has_dynamic_position_and_backdrop(self) -> None:
        path = os.path.join("scripts", "client_teacher_reel.json")
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        validate_script_data(data, path)
        self.assertEqual(data.get("captionPositionMode"), "dynamic")
        self.assertTrue(data.get("captionBackdrop"))


if __name__ == "__main__":
    unittest.main()
