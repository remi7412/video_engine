"""Phase A tests: prepare_job_props extraction and isolated storyboard state foundation."""

import json
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_short
from engine.approval import APPROVAL_STATUSES, approve_job, load_metadata, package_approved_job, reject_job
from engine.backlog import BACKLOG_STATUSES
from engine.storyboard import (
    STORYBOARD_STATUSES,
    STORYBOARD_STATUS_SET,
    apply_storyboard_transition,
    get_storyboard_state,
    transition_storyboard_state,
    validate_storyboard_transition,
)


def _write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


class TestPhaseAPreparationAndStoryboard(unittest.TestCase):
    def _create_isolated_scene_script(self, root: str, video_id: str = "iso_job") -> str:
        audio_src = os.path.abspath(os.path.join("fixtures", "assets", "human_voice.wav"))
        img_src = os.path.abspath(os.path.join("fixtures", "assets", "ai_arch_diagram.png"))
        script_path = os.path.join(root, "scripts", f"{video_id}.json")
        _write_json(
            script_path,
            {
                "hookTitle": "Isolated Phase A Test Short",
                "template": "ai_explainer",
                "narration": {
                    "mode": "human",
                    "audioFile": audio_src,
                    "transcript": "Hello isolated preparation test.",
                },
                "scenes": [
                    {
                        "id": "scene-1",
                        "type": "image",
                        "role": "hook",
                        "badge": "Hook",
                        "asset": img_src,
                        "narrationSegment": "Hello isolated",
                    },
                    {
                        "id": "scene-2",
                        "type": "code",
                        "role": "demonstration",
                        "badge": "Demo",
                        "codeTitle": "demo.py",
                        "codeSnippet": "print('phase a')",
                        "narrationSegment": "preparation test.",
                    },
                ],
            },
        )
        return script_path

    def test_storyboard_statuses_strictly_separate_from_approval_and_backlog(self) -> None:
        self.assertTrue(STORYBOARD_STATUS_SET.isdisjoint(APPROVAL_STATUSES))
        self.assertTrue(STORYBOARD_STATUS_SET.isdisjoint(BACKLOG_STATUSES))
        self.assertEqual(STORYBOARD_STATUSES[0], "not_started")

    def test_storyboard_transitions_and_conflict_guards(self) -> None:
        meta: dict = {"videoId": "sb_01", "status": "draft"}
        initial = get_storyboard_state(meta)
        self.assertEqual(initial["status"], "not_started")
        self.assertEqual(initial["revision"], 0)

        with self.assertRaises(ValueError):
            validate_storyboard_transition("not_started", "storyboard_approved")
        with self.assertRaises(ValueError):
            validate_storyboard_transition("not_started", "approved")
        with self.assertRaises(ValueError):
            get_storyboard_state({"storyboard": "corrupt"})

        m1 = apply_storyboard_transition(meta, "storyboard_preparing")
        m2 = apply_storyboard_transition(
            m1, "storyboard_ready", props_path="jobs/sb_01/props.json"
        )
        self.assertEqual(m2["storyboard"]["status"], "storyboard_ready")
        self.assertEqual(m2["storyboard"]["revision"], 1)
        self.assertIsNotNone(m2["storyboard"]["preparedAt"])
        self.assertEqual(m2["status"], "draft")

        m3 = apply_storyboard_transition(m2, "changes_requested", notes="Tighten hook")
        self.assertEqual(m3["storyboard"]["status"], "changes_requested")
        self.assertEqual(m3["storyboard"]["notes"], "Tighten hook")
        self.assertIsNotNone(m3["storyboard"]["reviewedAt"])

        m4 = apply_storyboard_transition(m3, "storyboard_ready", props_path="jobs/sb_01/props.json")
        self.assertEqual(m4["storyboard"]["revision"], 2)

        m5 = apply_storyboard_transition(m4, "storyboard_approved", notes="Ready to render")
        self.assertEqual(m5["storyboard"]["status"], "storyboard_approved")
        self.assertEqual(m5["status"], "draft")
        self.assertNotIn("approval", m5)

    def test_transition_storyboard_state_persists_without_clobbering_approval(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            meta_path = os.path.join(td, "metadata.json")
            original_approval = {
                "decision": "approved",
                "reviewedAt": "2026-12-10T00:00:00+00:00",
                "notes": "Ship it",
                "scheduledSlot": None,
                "autoPublish": False,
            }
            _write_json(
                meta_path,
                {
                    "videoId": "keep_approval",
                    "status": "approved",
                    "approval": original_approval,
                    "publishReadyPath": os.path.join(td, "publish_ready.json"),
                },
            )

            transition_storyboard_state(meta_path, "storyboard_ready", props_path="p.json")
            updated = transition_storyboard_state(
                meta_path, "storyboard_approved", notes="Storyboard ok"
            )
            self.assertEqual(updated["status"], "approved")
            self.assertEqual(updated["approval"], original_approval)
            self.assertEqual(updated["storyboard"]["status"], "storyboard_approved")

    def test_prepare_job_props_isolated_no_mp4_render(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = os.path.join(td, "jobs")
            public_dir = os.path.join(td, "public")
            out_dir = os.path.join(td, "out")
            script_path = self._create_isolated_scene_script(td, "iso_prep_01")

            real_subprocess_run = subprocess.run
            remotion_calls: list[list[str]] = []

            def guard_no_remotion_render(cmd, *args, **kwargs):
                if any("remotion" in str(part).lower() for part in cmd):
                    remotion_calls.append(list(cmd))
                    raise AssertionError(f"Must not render MP4: {cmd}")
                return real_subprocess_run(cmd, *args, **kwargs)

            with patch.object(build_short, "JOBS_DIR", jobs_dir), \
                 patch.object(build_short, "PUBLIC_DIR", public_dir), \
                 patch.object(build_short, "OUT_DIR", out_dir), \
                 patch("build_short.subprocess.run", side_effect=guard_no_remotion_render):
                result = build_short.prepare_job_props(
                    script_path=script_path,
                    storyboard=False,
                )
            self.assertEqual(remotion_calls, [])

            paths = result["paths"]
            self.assertTrue(os.path.isfile(paths["props"]))
            self.assertTrue(os.path.isfile(paths["metadata"]))
            self.assertFalse(os.path.exists(paths["output"]))
            self.assertFalse(os.path.exists(paths["out_mp4"]))

            meta = load_metadata(paths["metadata"])
            self.assertEqual(meta["status"], "assets_ready")
            self.assertNotIn("storyboard", meta)
            self.assertEqual(meta["schemaMode"], "scenes")
            self.assertEqual(meta["sceneCount"], 2)

            with open(paths["props"], "r", encoding="utf-8-sig") as pf:
                props = json.load(pf)
            self.assertEqual(props["hookTitle"], "Isolated Phase A Test Short")
            self.assertEqual(len(props["scenes"]), 2)
            self.assertEqual(props["scenes"][0]["startFrame"], 0)
            self.assertEqual(props["scenes"][-1]["endFrame"] + 1, result["totalFrames"])

    def test_prepare_job_props_storyboard_mode_preserves_existing_approval(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = os.path.join(td, "jobs")
            public_dir = os.path.join(td, "public")
            out_dir = os.path.join(td, "out")
            script_path = self._create_isolated_scene_script(td, "approved_job")

            job_dir = os.path.join(jobs_dir, "approved_job")
            os.makedirs(job_dir, exist_ok=True)
            os.makedirs(out_dir, exist_ok=True)
            out_mp4 = os.path.join(out_dir, "approved_job.mp4")
            job_mp4 = os.path.join(job_dir, "output.mp4")
            pub_ready_path = os.path.join(job_dir, "publish_ready.json")
            with open(out_mp4, "wb") as f:
                f.write(b"approved-mp4-bytes")
            with open(job_mp4, "wb") as f:
                f.write(b"approved-mp4-bytes")
            _write_json(pub_ready_path, {"videoId": "approved_job", "readyForUpload": True})

            existing_approval = {
                "decision": "approved",
                "reviewedAt": "2026-12-11T10:00:00+00:00",
                "notes": "Verified",
                "scheduledSlot": None,
                "autoPublish": False,
            }
            existing_qc = {
                "status": "passed",
                "passed": True,
                "technicalQc": {"status": "passed", "passed": True, "errors": []},
            }
            _write_json(
                os.path.join(job_dir, "metadata.json"),
                {
                    "videoId": "approved_job",
                    "status": "approved",
                    "approval": existing_approval,
                    "qualityControl": existing_qc,
                    "publishReadyPath": pub_ready_path,
                },
            )

            real_subprocess_run = subprocess.run
            remotion_calls: list[list[str]] = []

            def guard_no_remotion_render(cmd, *args, **kwargs):
                if any("remotion" in str(part).lower() for part in cmd):
                    remotion_calls.append(list(cmd))
                    raise AssertionError(f"Must not render MP4: {cmd}")
                return real_subprocess_run(cmd, *args, **kwargs)

            with patch.object(build_short, "JOBS_DIR", jobs_dir), \
                 patch.object(build_short, "PUBLIC_DIR", public_dir), \
                 patch.object(build_short, "OUT_DIR", out_dir), \
                 patch("build_short.subprocess.run", side_effect=guard_no_remotion_render):
                build_short.prepare_job_props(
                    script_path=script_path,
                    storyboard=True,
                )
            self.assertEqual(remotion_calls, [])

            meta = load_metadata(os.path.join(job_dir, "metadata.json"))
            self.assertEqual(meta["status"], "approved")
            self.assertEqual(meta["approval"], existing_approval)
            self.assertEqual(meta["qualityControl"], existing_qc)
            self.assertEqual(meta["publishReadyPath"], pub_ready_path)
            self.assertEqual(meta["storyboard"]["status"], "storyboard_ready")
            self.assertEqual(meta["storyboard"]["revision"], 1)
            with open(out_mp4, "rb") as f:
                self.assertEqual(f.read(), b"approved-mp4-bytes")
            with open(pub_ready_path, "r", encoding="utf-8") as f:
                self.assertTrue(json.load(f)["readyForUpload"])

    def test_legacy_render_single_script_unchanged_with_mocked_remotion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = os.path.join(td, "jobs")
            public_dir = os.path.join(td, "public")
            out_dir = os.path.join(td, "out")
            pub_ready_dir = os.path.join(td, "publishing", "ready")
            script_path = self._create_isolated_scene_script(td, "legacy_render_01")
            tmp_mp4 = os.path.join(jobs_dir, "legacy_render_01", "output.tmp.mp4")

            real_subprocess_run = subprocess.run
            remotion_calls: list[list[str]] = []

            def fake_subprocess_run(cmd, *args, **kwargs):
                if any("remotion" in str(part).lower() for part in cmd):
                    remotion_calls.append(list(cmd))
                    os.makedirs(os.path.dirname(tmp_mp4), exist_ok=True)
                    with open(tmp_mp4, "wb") as mf:
                        mf.write(b"fake-rendered-mp4")

                    class _Proc:
                        returncode = 0
                        stdout = "Remotion rendered ok"
                        stderr = ""

                    return _Proc()
                return real_subprocess_run(cmd, *args, **kwargs)

            fake_qc = {
                "checkedAt": "2026-12-14T00:00:00+00:00",
                "status": "passed",
                "passed": True,
                "errors": [],
                "warnings": [],
                "technicalQc": {"status": "passed", "passed": True, "errors": []},
                "metadataCompleteness": {"status": "complete"},
                "productionReadinessChecklist": {"passed": True},
            }

            with patch.object(build_short, "JOBS_DIR", jobs_dir), \
                 patch.object(build_short, "PUBLIC_DIR", public_dir), \
                 patch.object(build_short, "OUT_DIR", out_dir), \
                 patch("build_short.subprocess.run", side_effect=fake_subprocess_run), \
                 patch("build_short.run_quality_checks", return_value=fake_qc):
                ok, skipped = build_short.render_single_script(
                    script_path=script_path,
                    idx=1,
                    total=1,
                )

            self.assertTrue(ok)
            self.assertFalse(skipped)
            self.assertEqual(len(remotion_calls), 1)
            meta_path = os.path.join(jobs_dir, "legacy_render_01", "metadata.json")
            meta = load_metadata(meta_path)
            self.assertEqual(meta["status"], "awaiting_approval")
            self.assertEqual(meta["approval"]["decision"], "pending")
            self.assertNotIn("storyboard", meta)
            self.assertTrue(os.path.isfile(os.path.join(out_dir, "legacy_render_01.mp4")))

            # Verify existing approval + packaging functions remain unchanged
            approved = approve_job("legacy_render_01", jobs_dir=jobs_dir, notes="Looks good")
            self.assertEqual(approved["status"], "approved")
            pkg = package_approved_job(
                "legacy_render_01",
                jobs_dir=jobs_dir,
                publishing_dir=pub_ready_dir,
            )
            self.assertEqual(pkg["videoId"], "legacy_render_01")
            self.assertTrue(pkg["manualUploadOnly"])

            # Verify reject_job remains unchanged
            rejected = reject_job("legacy_render_01", jobs_dir=jobs_dir, notes="Test reject")
            self.assertEqual(rejected["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
