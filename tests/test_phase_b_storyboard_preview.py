"""Phase B tests: Remotion storyboard preview generation, conservative caching, and failure handling."""

import hashlib
import json
import os
import struct
import tempfile
import unittest
from unittest.mock import patch

import build_short
import production_manager
from engine.storyboard_preview import (
    PREVIEW_SCHEMA_VERSION,
    PreviewGenerationError,
    compute_preview_cache_key,
    extract_preview_targets,
    generate_storyboard_previews,
    load_preview_manifest,
    main as preview_cli_main,
    select_representative_frame,
)


def _write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _read_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _file_sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _make_valid_png_bytes(width: int = 540, height: int = 960) -> bytes:
    """Create a minimal valid PNG header + IHDR chunk for dimension/signature verification tests."""
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    ihdr_len = struct.pack(">I", len(ihdr_data))
    ihdr_crc = struct.pack(">I", 0)
    return b"\x89PNG\r\n\x1a\n" + ihdr_len + b"IHDR" + ihdr_data + ihdr_crc


class TestPhaseBStoryboardPreview(unittest.TestCase):
    def _seed_project_and_job(
        self,
        root: str,
        video_id: str = "pb_job_01",
        *,
        include_missing_asset: bool = False,
    ) -> tuple[str, str, str]:
        jobs_dir = os.path.join(root, "jobs")
        public_dir = os.path.join(root, "public")
        src_dir = os.path.join(root, "src")
        os.makedirs(src_dir, exist_ok=True)
        with open(os.path.join(root, "remotion.config.ts"), "w", encoding="utf-8") as f:
            f.write('import { Config } from "@remotion/cli/config";\n')
        with open(os.path.join(root, "package.json"), "w", encoding="utf-8") as f:
            f.write('{"name": "test"}\n')
        with open(os.path.join(src_dir, "TechShort.tsx"), "w", encoding="utf-8") as f:
            f.write("export const TechShort = () => null;\n")

        asset_rel = f"jobs/{video_id}/assets/images/diagram.png"
        asset_fs = os.path.join(public_dir, *asset_rel.split("/"))
        os.makedirs(os.path.dirname(asset_fs), exist_ok=True)
        with open(asset_fs, "wb") as f:
            f.write(_make_valid_png_bytes(1080, 1080))

        props = {
            "hookTitle": "Phase B Test Short",
            "channelName": "Taskeen AIOps",
            "channelHandle": "@taskeen_aiops",
            "channelTagline": "BUILD AI SYSTEMS THAT WORK",
            "audioFileName": "",
            "enableBgMusic": False,
            "bgMusicFileName": "",
            "bgMusicVolume": 0.08,
            "slides": [],
            "captions": [{"word": "Test", "startFrame": 0, "endFrame": 30}],
            "scenes": [
                {
                    "id": "01-hook",
                    "type": "diagram",
                    "transition": {"type": "cut", "durationFrames": 0},
                    "startFrame": 0,
                    "endFrame": 149,
                },
                {
                    "id": "02-visual",
                    "type": "image",
                    "src": asset_rel,
                    "missingAsset": include_missing_asset,
                    "effects": {"kenBurns": True},
                    "transition": {"type": "slide", "durationFrames": 10},
                    "startFrame": 150,
                    "endFrame": 299,
                },
                {
                    "id": "03-cta",
                    "type": "text",
                    "transition": {"type": "fade", "durationFrames": 10},
                    "startFrame": 300,
                    "endFrame": 419,
                },
            ],
        }
        job_dir = os.path.join(jobs_dir, video_id)
        _write_json(os.path.join(job_dir, "props.json"), props)
        _write_json(
            os.path.join(job_dir, "metadata.json"),
            {
                "videoId": video_id,
                "scriptPath": f"scripts/{video_id}.json",
                "status": "assets_ready",
            },
        )
        return jobs_dir, public_dir, root

    def _mock_remotion_factory(self, fail_on_frame: int | None = None):
        calls: list[dict[str, object]] = []

        def fake_run(cmd, capture_output=True, text=True, cwd=None):
            frame_val = None
            out_path = None
            for part in cmd:
                if str(part).startswith("--frame="):
                    frame_val = int(str(part).split("=", 1)[1])
            if "TechShort" in cmd:
                comp_idx = cmd.index("TechShort")
                if comp_idx + 1 < len(cmd):
                    out_path = str(cmd[comp_idx + 1])
            calls.append({"cmd": list(cmd), "frame": frame_val, "out": out_path})

            class _Proc:
                returncode = 0
                stdout = ""
                stderr = ""

            if fail_on_frame is not None and frame_val == fail_on_frame:
                proc = _Proc()
                proc.returncode = 1
                proc.stderr = f"Simulated Remotion error at frame {frame_val}"
                return proc

            assert out_path is not None
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(_make_valid_png_bytes(540, 960))
            return _Proc()

        return calls, fake_run

    def test_1_representative_frame_selection_and_validation(self) -> None:
        # 65% into [0, 99] (100 frames) -> offset 64 -> frame 64
        self.assertEqual(
            select_representative_frame(
                {"startFrame": 0, "endFrame": 99, "transition": {"type": "cut", "durationFrames": 0}}
            ),
            64,
        )
        # Avoids 10-frame transition and 15-frame opening settle even on short 25-frame scene
        f_short = select_representative_frame(
            {"startFrame": 100, "endFrame": 124, "transition": {"type": "slide", "durationFrames": 10}}
        )
        self.assertGreaterEqual(f_short, 115)
        self.assertLessEqual(f_short, 124)

        # Single-frame scene returns startFrame safely
        self.assertEqual(select_representative_frame({"startFrame": 50, "endFrame": 50}), 50)

        with self.assertRaises(ValueError):
            select_representative_frame({"startFrame": 20, "endFrame": 10})

        targets = extract_preview_targets(
            {
                "scenes": [
                    {"id": "s1", "type": "screen_recording", "startFrame": 0, "endFrame": 89},
                    {"id": "s2", "type": "diagram", "startFrame": 90, "endFrame": 179},
                ]
            }
        )
        self.assertEqual(targets[0]["previewStrategy"], "motion_candidate")
        self.assertEqual(targets[1]["previewStrategy"], "single_settled")

    def test_2_and_3_manifest_creation_and_deterministic_hashing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "manifest_job")
            calls, fake_run = self._mock_remotion_factory()

            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run):
                manifest = generate_storyboard_previews(
                    "manifest_job",
                    jobs_dir=jobs_dir,
                    public_dir=public_dir,
                    project_root=root,
                )

            self.assertEqual(manifest["schemaVersion"], PREVIEW_SCHEMA_VERSION)
            self.assertEqual(manifest["videoId"], "manifest_job")
            self.assertEqual(manifest["compositionId"], "TechShort")
            self.assertEqual(manifest["previewDimensions"]["width"], 540)
            self.assertEqual(manifest["previewDimensions"]["height"], 960)
            self.assertEqual(manifest["status"], "generated")
            self.assertFalse(manifest["fromCache"])
            self.assertEqual(manifest["sceneCount"], 3)
            self.assertEqual(manifest["generatedCount"], 3)
            self.assertEqual(manifest["errors"], [])
            self.assertEqual(len(calls), 3)

            manifest_path = os.path.join(jobs_dir, "manifest_job", "preview_manifest.json")
            loaded = load_preview_manifest(manifest_path)
            self.assertEqual(loaded["cacheKey"], manifest["cacheKey"])
            self.assertEqual(len(loaded["scenes"]), 3)
            for sc in loaded["scenes"]:
                self.assertEqual(sc["status"], "generated")
                self.assertTrue(os.path.isfile(sc["previewPath"]))
                self.assertEqual(len(sc["frames"]), 1)
                self.assertEqual(sc["frames"][0]["role"], "representative")

            # Deterministic hashing: unchanged inputs produce identical cacheKey
            props = _read_json(os.path.join(jobs_dir, "manifest_job", "props.json"))
            k1, _, _ = compute_preview_cache_key(
                props, "TechShort", manifest["previewDimensions"], project_root=root, public_dir=public_dir
            )
            k2, _, _ = compute_preview_cache_key(
                props, "TechShort", manifest["previewDimensions"], project_root=root, public_dir=public_dir
            )
            self.assertEqual(k1, k2)

    def test_4_and_5_cache_reuse_and_invalidation_on_shared_component_change(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "cache_job")
            calls, fake_run = self._mock_remotion_factory()

            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run):
                first = generate_storyboard_previews(
                    "cache_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertFalse(first["fromCache"])
                self.assertEqual(len(calls), 3)

                # Second call reuses cache with zero Remotion subprocess invocations
                second = generate_storyboard_previews(
                    "cache_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertTrue(second["fromCache"])
                self.assertEqual(len(calls), 3)

                # Modify shared Remotion component -> must invalidate ALL scene previews
                with open(os.path.join(root, "src", "TechShort.tsx"), "w", encoding="utf-8") as f:
                    f.write("export const TechShort = () => 'updated';\n")

                third = generate_storyboard_previews(
                    "cache_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertFalse(third["fromCache"])
                self.assertNotEqual(third["cacheKey"], first["cacheKey"])
                self.assertEqual(len(calls), 6)

    def test_6_missing_or_corrupted_preview_and_manifest_handling(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "corrupt_job")
            calls, fake_run = self._mock_remotion_factory()

            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run):
                m1 = generate_storyboard_previews(
                    "corrupt_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertEqual(len(calls), 3)

                # Delete one preview image -> cache miss, regenerates all
                os.remove(m1["scenes"][1]["previewPath"])
                m2 = generate_storyboard_previews(
                    "corrupt_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertFalse(m2["fromCache"])
                self.assertEqual(len(calls), 6)

                # Corrupt one preview image bytes -> cache miss, regenerates all
                with open(m2["scenes"][0]["previewPath"], "wb") as f:
                    f.write(b"not-a-valid-png")
                m3 = generate_storyboard_previews(
                    "corrupt_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertFalse(m3["fromCache"])
                self.assertEqual(len(calls), 9)

                # Corrupt manifest JSON -> cache miss, regenerates all
                manifest_path = os.path.join(jobs_dir, "corrupt_job", "preview_manifest.json")
                with open(manifest_path, "w", encoding="utf-8") as f:
                    f.write("{corrupt json")
                with self.assertRaises(json.JSONDecodeError):
                    load_preview_manifest(manifest_path)
                m4 = generate_storyboard_previews(
                    "corrupt_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
                self.assertFalse(m4["fromCache"])
                self.assertEqual(m4["status"], "generated")
                self.assertEqual(len(calls), 12)

    def test_7_partial_generation_and_missing_props_or_asset_failures(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "partial_job")
            props = _read_json(os.path.join(jobs_dir, "partial_job", "props.json"))
            fail_frame = select_representative_frame(props["scenes"][2])
            calls, fake_run = self._mock_remotion_factory(fail_on_frame=fail_frame)

            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run):
                with self.assertRaises(PreviewGenerationError) as ctx:
                    generate_storyboard_previews(
                        "partial_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                    )
            self.assertEqual(len(calls), 3)
            assert ctx.exception.manifest is not None
            self.assertEqual(ctx.exception.manifest["status"], "partial")
            self.assertEqual(ctx.exception.manifest["generatedCount"], 2)
            self.assertEqual(len(ctx.exception.manifest["errors"]), 1)

            # Partial manifest must NEVER be reused as a valid cache on subsequent run
            calls_ok, fake_run_ok = self._mock_remotion_factory()
            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run_ok):
                recovered = generate_storyboard_previews(
                    "partial_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )
            self.assertFalse(recovered["fromCache"])
            self.assertEqual(recovered["status"], "generated")
            self.assertEqual(len(calls_ok), 3)

            # Missing media asset fails fast before calling Remotion
            jobs_dir2, public_dir2, root2 = self._seed_project_and_job(
                os.path.join(td, "missing_asset_case"),
                "missing_asset_job",
                include_missing_asset=True,
            )
            with patch(
                "engine.storyboard_preview.subprocess.run",
                side_effect=AssertionError("Must not invoke Remotion when asset missing"),
            ):
                with self.assertRaises(PreviewGenerationError) as ctx2:
                    generate_storyboard_previews(
                        "missing_asset_job",
                        jobs_dir=jobs_dir2,
                        public_dir=public_dir2,
                        project_root=root2,
                    )
            assert ctx2.exception.manifest is not None
            self.assertEqual(ctx2.exception.manifest["status"], "failed")

            # Missing props.json fails safely
            empty_job_dir = os.path.join(jobs_dir, "no_props_job")
            os.makedirs(empty_job_dir, exist_ok=True)
            with self.assertRaises(PreviewGenerationError):
                generate_storyboard_previews(
                    "no_props_job", jobs_dir=jobs_dir, public_dir=public_dir, project_root=root
                )

    def test_8_existing_production_metadata_and_mp4_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "approved_prod_job")
            job_dir = os.path.join(jobs_dir, "approved_prod_job")
            meta_path = os.path.join(job_dir, "metadata.json")
            mp4_path = os.path.join(job_dir, "output.mp4")
            pub_ready_path = os.path.join(job_dir, "publish_ready.json")

            _write_json(
                meta_path,
                {
                    "videoId": "approved_prod_job",
                    "scriptPath": "scripts/approved_prod_job.json",
                    "status": "approved",
                    "approval": {
                        "decision": "approved",
                        "reviewedAt": "2026-12-12T00:00:00+00:00",
                        "notes": "Approved production short",
                        "autoPublish": False,
                    },
                    "publishReadyPath": pub_ready_path,
                },
            )
            with open(mp4_path, "wb") as f:
                f.write(b"original-production-mp4")
            _write_json(pub_ready_path, {"videoId": "approved_prod_job", "readyForUpload": True})

            before_meta_sha = _file_sha256(meta_path)
            before_mp4_sha = _file_sha256(mp4_path)
            before_pub_sha = _file_sha256(pub_ready_path)

            _, fake_run = self._mock_remotion_factory()
            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run):
                manifest = generate_storyboard_previews(
                    "approved_prod_job",
                    jobs_dir=jobs_dir,
                    public_dir=public_dir,
                    project_root=root,
                )

            self.assertEqual(manifest["status"], "generated")
            self.assertEqual(_file_sha256(meta_path), before_meta_sha)
            self.assertEqual(_file_sha256(mp4_path), before_mp4_sha)
            self.assertEqual(_file_sha256(pub_ready_path), before_pub_sha)

    def test_9_cli_backward_compatibility_and_preview_cli_entry_point(self) -> None:
        args = build_short.parse_args([])
        self.assertIsNone(args.script)
        self.assertFalse(args.list)
        self.assertFalse(args.force)

        pm_parser = production_manager.build_parser()
        pm_args = pm_parser.parse_args(["status"])
        self.assertEqual(pm_args.command, "status")

        with tempfile.TemporaryDirectory() as td:
            jobs_dir, public_dir, root = self._seed_project_and_job(td, "cli_preview_job")
            _, fake_run = self._mock_remotion_factory()
            with patch("engine.storyboard_preview.subprocess.run", side_effect=fake_run), \
                 patch(
                     "engine.storyboard_preview.generate_storyboard_previews",
                     wraps=generate_storyboard_previews,
                 ):
                # Invoke optional CLI against temp job
                code = preview_cli_main(
                    [
                        "--job-id",
                        "cli_preview_job",
                        "--jobs-dir",
                        jobs_dir,
                        "--public-dir",
                        public_dir,
                    ]
                )
            self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
