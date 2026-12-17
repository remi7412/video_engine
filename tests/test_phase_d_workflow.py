"""Phase D tests: optional storyboard workflow integration, pre-render integrity gate, TTS preservation, and legacy parity."""

from contextlib import contextmanager
import json
import logging
import os
import re
import struct
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

import build_short
import production_manager
from engine.approval import approve_job, load_metadata, package_approved_job
from engine.storyboard import get_storyboard_state


def _write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def _read_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _make_valid_png_bytes(width: int = 540, height: int = 960) -> bytes:
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + struct.pack(">I", 0)


def _make_valid_mp3_bytes() -> bytes:
    return b"ID3\x03\x00\x00\x00\x00\x00\x00" + b"\xff\xfb\x90\x00" * 16


def _no_proxy_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _http_get_text(url: str, *, host_header: str | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET")
    if host_header:
        req.add_header("Host", host_header)
    with _no_proxy_opener().open(req, timeout=5) as resp:
        return resp.status, resp.read().decode("utf-8")


def _http_post_json(
    url: str,
    payload: dict,
    *,
    origin: str,
    csrf_token: str,
) -> tuple[int, dict]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
    )
    req.add_header("Origin", origin)
    req.add_header("X-Storyboard-CSRF", csrf_token)
    req.add_header("Content-Type", "application/json")
    with _no_proxy_opener().open(req, timeout=5) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def _extract_csrf_token(html: str) -> str:
    m = re.search(r'"csrfToken"\s*:\s*"([^"]+)"', html)
    if not m:
        raise AssertionError("Unable to extract csrfToken from storyboard UI HTML")
    return m.group(1)


@contextmanager
def _isolated_workspace():
    orig_cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "jobs"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "out"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "public"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "src"), exist_ok=True)
        with open(os.path.join(tmp, "remotion.config.ts"), "w", encoding="utf-8") as f:
            f.write('import { Config } from "@remotion/cli/config";\n')
        with open(os.path.join(tmp, "package.json"), "w", encoding="utf-8") as f:
            f.write('{"name": "phase-d-test"}\n')
        with open(os.path.join(tmp, "src", "Root.tsx"), "w", encoding="utf-8") as f:
            f.write("export const RemotionRoot = () => null;\n")
        os.chdir(tmp)
        try:
            yield tmp
        finally:
            pm_logger = logging.getLogger("owufy.production_manager")
            for h in list(pm_logger.handlers):
                pm_logger.removeHandler(h)
                h.close()
            os.chdir(orig_cwd)


def _seed_scene_script(root: str, video_id: str = "pd_test_short", hook: str = "Phase D Hook") -> str:
    asset_dir = os.path.join(root, "assets", video_id)
    os.makedirs(asset_dir, exist_ok=True)
    img1 = os.path.join(asset_dir, "scene1.png")
    img2 = os.path.join(asset_dir, "scene2.png")
    audio_file = os.path.join(asset_dir, "narration.mp3")
    with open(img1, "wb") as f:
        f.write(_make_valid_png_bytes(1080, 1080))
    with open(img2, "wb") as f:
        f.write(_make_valid_png_bytes(1080, 1080))
    with open(audio_file, "wb") as f:
        f.write(_make_valid_mp3_bytes())

    script_path = os.path.join(root, "scripts", f"{video_id}.json")
    _write_json(
        script_path,
        {
            "title": "Phase D Test Title",
            "hookTitle": hook,
            "narration": {
                "mode": "human",
                "audioFile": f"assets/{video_id}/narration.mp3",
                "text": "Phase D human narration sample for deterministic tests.",
            },
            "durationConfig": {"mode": "fixed", "targetDurationSeconds": 10},
            "scenes": [
                {
                    "id": "01-hook",
                    "type": "image",
                    "title": "Opening Hook",
                    "src": f"assets/{video_id}/scene1.png",
                    "narration": "First scene narration.",
                    "durationSeconds": 5,
                    "transition": {"type": "cut", "durationFrames": 0},
                },
                {
                    "id": "02-cta",
                    "type": "image",
                    "title": "Closing CTA",
                    "src": f"assets/{video_id}/scene2.png",
                    "narration": "Second scene narration.",
                    "durationSeconds": 5,
                    "transition": {"type": "fade", "durationFrames": 10},
                },
            ],
        },
    )
    return script_path


class _RemotionSubprocessSpy:
    def __init__(self) -> None:
        self.still_calls: list[list[str]] = []
        self.render_calls: list[list[str]] = []

    def __call__(self, cmd, capture_output=True, text=True, cwd=None, **kwargs):
        cmd_list = [str(x) for x in cmd]
        if "still" in cmd_list:
            self.still_calls.append(cmd_list)
            out_path = cmd_list[cmd_list.index("TechShort") + 1]
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(_make_valid_png_bytes(540, 960))
            return SimpleNamespace(returncode=0, stdout="still ok\n", stderr="")

        if "render" in cmd_list:
            self.render_calls.append(cmd_list)
            out_path = cmd_list[cmd_list.index("TechShort") + 1]
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 512)
            return SimpleNamespace(returncode=0, stdout="render ok\n", stderr="")

        return SimpleNamespace(returncode=0, stdout="", stderr="")


def _fake_passing_qc(**kwargs) -> dict:
    return {
        "status": "passed",
        "passed": True,
        "errors": [],
        "warnings": [],
        "checks": {"mp4Exists": True, "narration": True},
        "productionReadinessChecklist": {"readyForHumanApproval": True},
    }


def _fake_probe_media(path: str) -> dict:
    return {"duration": 10.0, "hasAudio": True, "width": 1080, "height": 1920}


class TestPhaseDWorkflow(unittest.TestCase):
    def test_legacy_cli_parity_and_no_storyboard_metadata(self) -> None:
        args = build_short.parse_args(["--script", "01.json"])
        self.assertFalse(args.storyboard)
        self.assertFalse(args.storyboard_prepare_only)
        self.assertEqual(args.storyboard_port, build_short.DEFAULT_STORYBOARD_PORT)

        with _isolated_workspace() as root:
            script_path = _seed_scene_script(root, "legacy_01")
            spy = _RemotionSubprocessSpy()
            with (
                patch("build_short.subprocess.run", side_effect=spy),
                patch("build_short.probe_media", side_effect=_fake_probe_media),
                patch("engine.narration.probe_media", side_effect=_fake_probe_media),
                patch("build_short.run_quality_checks", side_effect=_fake_passing_qc),
                patch("build_short.generate_storyboard_previews") as preview_mock,
            ):
                ok, skipped = build_short.render_single_script(
                    script_path=script_path,
                    idx=1,
                    total=1,
                    force=False,
                    disable_music=True,
                )

            self.assertTrue(ok)
            self.assertFalse(skipped)
            self.assertEqual(len(spy.still_calls), 0)
            self.assertEqual(len(spy.render_calls), 1)
            preview_mock.assert_not_called()
            meta = load_metadata(os.path.join(root, "jobs", "legacy_01", "metadata.json"))
            self.assertEqual(meta["status"], "awaiting_approval")
            self.assertNotIn("storyboard", meta)
            self.assertFalse(os.path.exists(os.path.join(root, "jobs", "legacy_01", "storyboard_review.json")))

    def test_cli_rejects_storyboard_without_script_or_invalid_port(self) -> None:
        with patch("sys.argv", ["build_short.py", "--storyboard"]):
            self.assertEqual(build_short.main(), 1)
        with patch("sys.argv", ["build_short.py", "--script", "01.json", "--storyboard", "--storyboard-port", "70000"]):
            self.assertEqual(build_short.main(), 1)
        self.assertEqual(build_short.batch_render(script_arg=None, storyboard=True), 1)

    def test_storyboard_happy_path_then_post_render_approval_and_package(self) -> None:
        with _isolated_workspace() as root:
            video_id = "happy_01"
            script_path = _seed_scene_script(root, video_id)
            spy = _RemotionSubprocessSpy()
            server_urls: list[str] = []
            orig_create = build_short.create_storyboard_server

            def _capture_server(**kwargs):
                srv = orig_create(**kwargs)
                server_urls.append(f"http://127.0.0.1:{srv.server_port}")
                return srv

            approver_errors: list[Exception] = []

            def _approve_in_background():
                deadline = time.monotonic() + 10.0
                while not server_urls and time.monotonic() < deadline:
                    time.sleep(0.05)
                if not server_urls:
                    approver_errors.append(RuntimeError("Server URL never became available"))
                    return
                base_url = server_urls[0]
                try:
                    _, html = _http_get_text(f"{base_url}/?job={video_id}")
                    token = _extract_csrf_token(html)
                    manifest = _read_json(os.path.join(root, "jobs", video_id, "preview_manifest.json"))
                    _, review_resp = _http_get_text(f"{base_url}/api/jobs/{video_id}")
                    review_data = json.loads(review_resp)
                    mhash = review_data["manifest"]["previewManifestHash"]
                    for scene in manifest["scenes"]:
                        _http_post_json(
                            f"{base_url}/api/jobs/{video_id}/scenes/{scene['sceneId']}/review",
                            {"verdict": "accepted", "comment": "Looks great"},
                            origin=base_url,
                            csrf_token=token,
                        )
                    _http_post_json(
                        f"{base_url}/api/jobs/{video_id}/approve",
                        {"approvedBy": "reviewer", "manifestHash": mhash},
                        origin=base_url,
                        csrf_token=token,
                    )
                except Exception as exc:
                    approver_errors.append(exc)

            worker = threading.Thread(target=_approve_in_background, daemon=True)
            worker.start()

            with (
                patch("build_short.subprocess.run", side_effect=spy),
                patch("build_short.probe_media", side_effect=_fake_probe_media),
                patch("engine.narration.probe_media", side_effect=_fake_probe_media),
                patch("build_short.run_quality_checks", side_effect=_fake_passing_qc),
                patch("build_short.create_storyboard_server", side_effect=_capture_server),
                patch("engine.storyboard_preview.subprocess.run", side_effect=spy),
            ):
                ok, skipped = build_short.render_single_script(
                    script_path=script_path,
                    idx=1,
                    total=1,
                    storyboard=True,
                    storyboard_port=0,
                    open_browser=False,
                    disable_music=True,
                )

            worker.join(timeout=5)
            self.assertEqual(approver_errors, [])
            self.assertTrue(ok)
            self.assertFalse(skipped)
            self.assertEqual(len(spy.still_calls), 2)
            self.assertEqual(len(spy.render_calls), 1)
            self.assertTrue(os.path.isfile(os.path.join(root, "jobs", video_id, "output.mp4")))
            self.assertTrue(os.path.isfile(os.path.join(root, "out", f"{video_id}.mp4")))

            meta = load_metadata(os.path.join(root, "jobs", video_id, "metadata.json"))
            self.assertEqual(meta["status"], "awaiting_approval")
            self.assertEqual(get_storyboard_state(meta)["status"], "storyboard_approved")
            self.assertEqual(meta["approval"]["decision"], "pending")

            # Existing post-render approval + packaging flow remains unchanged
            approved_meta = approve_job(video_id=video_id, jobs_dir="jobs", notes="LGTM")
            self.assertEqual(approved_meta["status"], "approved")
            publish_pkg = package_approved_job(video_id=video_id, jobs_dir="jobs")
            self.assertEqual(publish_pkg["videoId"], video_id)
            packaged_meta = load_metadata(os.path.join(root, "jobs", video_id, "metadata.json"))
            self.assertEqual(packaged_meta["status"], "packaged")
            self.assertTrue(os.path.isfile(os.path.join(root, "jobs", video_id, "publish_ready.json")))
            self.assertEqual(get_storyboard_state(packaged_meta)["status"], "storyboard_approved")

    def _prepare_and_approve_via_review(self, root: str, video_id: str, spy: _RemotionSubprocessSpy) -> tuple[str, dict]:
        script_path = _seed_scene_script(root, video_id)
        with (
            patch("build_short.probe_media", side_effect=_fake_probe_media),
            patch("engine.narration.probe_media", side_effect=_fake_probe_media),
            patch("engine.storyboard_preview.subprocess.run", side_effect=spy),
        ):
            ok, skipped = build_short.render_single_script(
                script_path=script_path,
                idx=1,
                total=1,
                storyboard=True,
                storyboard_prepare_only=True,
                disable_music=True,
            )
        self.assertTrue(ok)
        self.assertTrue(skipped)
        self.assertEqual(len(spy.render_calls), 0)

        review_path = os.path.join(root, "jobs", video_id, "storyboard_review.json")
        review = _read_json(review_path)
        for s in review["scenes"]:
            s["verdict"] = "accepted"
        review["decision"] = "approved"
        review["approval"] = {
            "approvedAt": "2026-12-15T00:00:00+00:00",
            "approvedBy": "local_user",
            "approvedManifestHash": review["previewManifestHash"],
        }
        _write_json(review_path, review)
        return script_path, build_short.get_job_paths(video_id)

    def test_scene_revision_and_missing_approval_prevent_rendering(self) -> None:
        with _isolated_workspace() as root:
            video_id = "rev_01"
            spy = _RemotionSubprocessSpy()
            script_path, paths = self._prepare_and_approve_via_review(root, video_id, spy)

            # Reset to changes_requested
            review_path = os.path.join(paths["job_dir"], "storyboard_review.json")
            review = _read_json(review_path)
            review["scenes"][0]["verdict"] = "changes_requested"
            review["decision"] = "revision_requested"
            review["approval"] = None
            _write_json(review_path, review)

            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )

            # Still cannot render even if approval dict is forged while a scene is changes_requested
            review["decision"] = "approved"
            review["approval"] = {
                "approvedAt": "2026-12-15T00:00:00+00:00",
                "approvedBy": "local_user",
                "approvedManifestHash": review["previewManifestHash"],
            }
            _write_json(review_path, review)
            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            self.assertEqual(len(spy.render_calls), 0)

    def test_changed_script_invalidates_approval_and_blocks_render(self) -> None:
        with _isolated_workspace() as root:
            video_id = "script_drift"
            spy = _RemotionSubprocessSpy()
            script_path, paths = self._prepare_and_approve_via_review(root, video_id, spy)

            script_data = _read_json(script_path)
            script_data["hookTitle"] = "Edited Hook After Approval"
            _write_json(script_path, script_data)

            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            review_after = _read_json(os.path.join(paths["job_dir"], "storyboard_review.json"))
            self.assertEqual(review_after["decision"], "awaiting_review")
            self.assertIsNone(review_after["approval"])
            self.assertEqual(len(spy.render_calls), 0)

    def test_changed_props_invalidates_approval_and_blocks_render(self) -> None:
        with _isolated_workspace() as root:
            video_id = "props_drift"
            spy = _RemotionSubprocessSpy()
            script_path, paths = self._prepare_and_approve_via_review(root, video_id, spy)

            props = _read_json(paths["props"])
            props["hookTitle"] = "Tampered Props Hook"
            _write_json(paths["props"], props)

            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            review_after = _read_json(os.path.join(paths["job_dir"], "storyboard_review.json"))
            self.assertEqual(review_after["decision"], "awaiting_review")
            self.assertIsNone(review_after["approval"])
            self.assertEqual(len(spy.render_calls), 0)

    def test_changed_remotion_source_invalidates_approval(self) -> None:
        with _isolated_workspace() as root:
            video_id = "remotion_drift"
            spy = _RemotionSubprocessSpy()
            script_path, paths = self._prepare_and_approve_via_review(root, video_id, spy)

            with open(os.path.join(root, "src", "Root.tsx"), "a", encoding="utf-8") as f:
                f.write("// edited component\n")

            with self.assertRaises(build_short.StoryboardValidationError) as ctx:
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            self.assertIn("cache invalidated", str(ctx.exception).lower())
            review_after = _read_json(os.path.join(paths["job_dir"], "storyboard_review.json"))
            self.assertIsNone(review_after["approval"])
            self.assertEqual(review_after["decision"], "awaiting_review")

    def test_missing_or_corrupt_preview_blocks_render_and_invalidates_approval(self) -> None:
        with _isolated_workspace() as root:
            video_id = "corrupt_preview"
            spy = _RemotionSubprocessSpy()
            script_path, paths = self._prepare_and_approve_via_review(root, video_id, spy)

            manifest = _read_json(os.path.join(paths["job_dir"], "preview_manifest.json"))
            first_png = manifest["scenes"][0]["previewPath"]

            # Corrupt PNG payload first
            with open(first_png, "wb") as f:
                f.write(b"NOT_A_PNG_FILE")
            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            self.assertIsNone(_read_json(os.path.join(paths["job_dir"], "storyboard_review.json"))["approval"])

            # Delete preview PNG
            os.remove(first_png)
            with self.assertRaises(build_short.StoryboardValidationError):
                build_short.validate_storyboard_for_render(
                    video_id=video_id,
                    script_path=script_path,
                    paths=paths,
                )
            self.assertEqual(len(spy.render_calls), 0)

    def test_tts_not_regenerated_when_inputs_unchanged_and_reprepared_when_changed(self) -> None:
        with _isolated_workspace() as root:
            video_id = "tts_preserve"
            spy = _RemotionSubprocessSpy()
            orig_prepare = build_short.prepare_job_props
            prep_calls: list[bool] = []

            def _spy_prepare(*args, **kwargs):
                prep_calls.append(bool(kwargs.get("storyboard")))
                return orig_prepare(*args, **kwargs)

            with patch("build_short.prepare_job_props", side_effect=_spy_prepare):
                script_path, _ = self._prepare_and_approve_via_review(root, video_id, spy)
                self.assertEqual(len(prep_calls), 1)

                # Render run with unchanged script/inputs MUST NOT call prepare_job_props again
                with (
                    patch("build_short.subprocess.run", side_effect=spy),
                    patch("build_short.probe_media", side_effect=_fake_probe_media),
                    patch("engine.narration.probe_media", side_effect=_fake_probe_media),
                    patch("build_short.run_quality_checks", side_effect=_fake_passing_qc),
                    patch("engine.storyboard_preview.subprocess.run", side_effect=spy),
                ):
                    ok, skipped = build_short.render_single_script(
                        script_path=script_path,
                        idx=1,
                        total=1,
                        storyboard=True,
                        disable_music=True,
                    )

            self.assertTrue(ok)
            self.assertFalse(skipped)
            self.assertEqual(len(prep_calls), 1)
            self.assertEqual(len(spy.render_calls), 1)

            # Removing outputs and changing script triggers a fresh preparation (when unlocked)
            os.remove(os.path.join(root, "jobs", video_id, "output.mp4"))
            os.remove(os.path.join(root, "out", f"{video_id}.mp4"))
            meta = load_metadata(os.path.join(root, "jobs", video_id, "metadata.json"))
            meta["status"] = "draft"
            meta.pop("approval", None)
            _write_json(os.path.join(root, "jobs", video_id, "metadata.json"), meta)

            script_data = _read_json(script_path)
            script_data["hookTitle"] = "Changed Hook Requires Refresh"
            _write_json(script_path, script_data)

            with (
                patch("build_short.prepare_job_props", side_effect=_spy_prepare),
                patch("build_short.probe_media", side_effect=_fake_probe_media),
                patch("engine.narration.probe_media", side_effect=_fake_probe_media),
                patch("engine.storyboard_preview.subprocess.run", side_effect=spy),
            ):
                ok2, skipped2 = build_short.render_single_script(
                    script_path=script_path,
                    idx=1,
                    total=1,
                    storyboard=True,
                    storyboard_prepare_only=True,
                    disable_music=True,
                )
            self.assertTrue(ok2)
            self.assertTrue(skipped2)
            self.assertEqual(len(prep_calls), 2)

    def test_existing_outputs_and_protected_statuses_blocked_even_with_force(self) -> None:
        protected_scenarios = [
            "job_mp4",
            "out_mp4",
            "publish_ready",
            "status_awaiting_approval",
            "status_approved",
            "status_packaged",
            "status_published",
            "post_render_approval_record",
        ]
        for scenario in protected_scenarios:
            with self.subTest(scenario=scenario), _isolated_workspace() as root:
                video_id = f"prot_{scenario}"
                script_path = _seed_scene_script(root, video_id)
                paths = build_short.get_job_paths(video_id)
                os.makedirs(paths["job_dir"], exist_ok=True)
                meta = {"videoId": video_id, "status": "draft"}

                if scenario == "job_mp4":
                    with open(paths["output"], "wb") as f:
                        f.write(b"existing-mp4")
                elif scenario == "out_mp4":
                    with open(paths["out_mp4"], "wb") as f:
                        f.write(b"existing-out-mp4")
                elif scenario == "publish_ready":
                    _write_json(os.path.join(paths["job_dir"], "publish_ready.json"), {"videoId": video_id})
                elif scenario.startswith("status_"):
                    meta["status"] = scenario.replace("status_", "")
                elif scenario == "post_render_approval_record":
                    meta["approval"] = {"decision": "approved", "reviewedAt": "2026-12-15T00:00:00Z"}

                _write_json(paths["metadata"], meta)
                meta_before = _read_json(paths["metadata"])

                with (
                    patch("build_short.prepare_job_props") as prep_mock,
                    patch("build_short.subprocess.run") as run_mock,
                ):
                    ok, skipped = build_short.render_single_script(
                        script_path=script_path,
                        idx=1,
                        total=1,
                        force=True,
                        storyboard=True,
                        disable_music=True,
                    )

                self.assertFalse(ok)
                self.assertFalse(skipped)
                prep_mock.assert_not_called()
                run_mock.assert_not_called()
                self.assertEqual(_read_json(paths["metadata"]), meta_before)

    def test_ctrl_c_cancels_review_cleanly_without_render(self) -> None:
        with _isolated_workspace() as root:
            video_id = "ctrlc_01"
            script_path = _seed_scene_script(root, video_id)
            spy = _RemotionSubprocessSpy()
            shutdown_called = False
            orig_create = build_short.create_storyboard_server

            def _tracked_server(**kwargs):
                srv = orig_create(**kwargs)
                orig_shutdown = srv.shutdown

                def _spy_shutdown():
                    nonlocal shutdown_called
                    shutdown_called = True
                    return orig_shutdown()

                srv.shutdown = _spy_shutdown  # type: ignore[method-assign]
                return srv

            with (
                patch("build_short.subprocess.run", side_effect=spy),
                patch("build_short.probe_media", side_effect=_fake_probe_media),
                patch("engine.narration.probe_media", side_effect=_fake_probe_media),
                patch("engine.storyboard_preview.subprocess.run", side_effect=spy),
                patch("build_short.create_storyboard_server", side_effect=_tracked_server),
                patch("build_short.time.sleep", side_effect=KeyboardInterrupt()),
            ):
                ok, skipped = build_short.render_single_script(
                    script_path=script_path,
                    idx=1,
                    total=1,
                    storyboard=True,
                    storyboard_port=0,
                    open_browser=False,
                    disable_music=True,
                )

            self.assertTrue(ok)
            self.assertTrue(skipped)
            self.assertTrue(shutdown_called)
            self.assertEqual(len(spy.render_calls), 0)
            self.assertFalse(os.path.exists(os.path.join(root, "jobs", video_id, "output.mp4")))
            self.assertFalse(os.path.exists(os.path.join(root, "out", f"{video_id}.mp4")))

    def test_production_manager_storyboard_validation_and_forwarding(self) -> None:
        with _isolated_workspace() as root:
            script_path = _seed_scene_script(root, "pm_01")
            os.makedirs(os.path.join(root, "production"), exist_ok=True)
            _write_json(
                os.path.join(root, "production", "backlog.json"),
                {
                    "schemaVersion": 1,
                    "week": "2026-W51",
                    "items": [
                        {
                            "id": "pm_01",
                            "scriptRef": os.path.basename(script_path),
                            "week": "2026-W51",
                            "status": "assets_ready",
                        }
                    ],
                },
            )
            # Without --id must refuse safely
            with (
                patch("production_manager.render_single_script") as ren_mock,
                patch("sys.argv", ["production_manager.py", "render", "--storyboard"]),
            ):
                rc = production_manager.main()
            self.assertEqual(rc, 1)
            ren_mock.assert_not_called()

            # Invalid port must refuse safely
            with (
                patch("production_manager.render_single_script") as ren_mock,
                patch(
                    "sys.argv",
                    [
                        "production_manager.py",
                        "render",
                        "--id",
                        "pm_01",
                        "--storyboard",
                        "--storyboard-port",
                        "70000",
                    ],
                ),
            ):
                rc_port = production_manager.main()
            self.assertEqual(rc_port, 1)
            ren_mock.assert_not_called()

            # With --id forwards storyboard args cleanly
            with (
                patch("production_manager.render_single_script", return_value=(True, True)) as ren_mock,
                patch(
                    "sys.argv",
                    [
                        "production_manager.py",
                        "render",
                        "--id",
                        "pm_01",
                        "--storyboard",
                        "--storyboard-port",
                        "0",
                        "--no-browser",
                        "--storyboard-prepare-only",
                    ],
                ),
            ):
                rc2 = production_manager.main()
            self.assertEqual(rc2, 0)
            ren_mock.assert_called_once()
            _, kwargs = ren_mock.call_args
            self.assertTrue(kwargs["storyboard"])
            self.assertEqual(kwargs["storyboard_port"], 0)
            self.assertFalse(kwargs["open_browser"])
            self.assertTrue(kwargs["storyboard_prepare_only"])


if __name__ == "__main__":
    unittest.main()
