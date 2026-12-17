"""Phase C tests: localhost storyboard review server, security hardening, and review persistence."""

import hashlib
import http.client
import json
import os
import re
import struct
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from engine.storyboard_preview import PREVIEW_SCHEMA_VERSION
from engine.storyboard_server import (
    CSRF_HEADER_NAME,
    LOCAL_HOST,
    MAX_REQUEST_BODY_BYTES,
    REVIEW_SCHEMA_VERSION,
    create_storyboard_server,
    main as server_cli_main,
)


def _write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _make_png(width: int = 540, height: int = 960) -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


class TestPhaseCStoryboardServer(unittest.TestCase):
    def _seed_job(self, root: str, job_id: str = "pc_job_01", scene_count: int = 3) -> str:
        jobs_dir = os.path.join(root, "jobs")
        job_dir = os.path.join(jobs_dir, job_id)
        previews_dir = os.path.join(job_dir, "previews")
        os.makedirs(previews_dir, exist_ok=True)

        scenes_manifest = []
        scenes_props = []
        for idx in range(scene_count):
            sid = f"0{idx + 1}-scene-{idx + 1}"
            fname = f"scene_{idx:02d}_{sid}_f{idx * 100 + 50}.png"
            fpath = os.path.join(previews_dir, fname)
            png_bytes = _make_png(540, 960) + bytes([idx])
            with open(fpath, "wb") as f:
                f.write(png_bytes)
            sha = hashlib.sha256(png_bytes).hexdigest()
            scenes_manifest.append(
                {
                    "sceneId": sid,
                    "sceneIndex": idx,
                    "sceneType": "diagram",
                    "previewStrategy": "single_settled",
                    "startFrame": idx * 100,
                    "endFrame": idx * 100 + 99,
                    "selectedFrame": idx * 100 + 50,
                    "previewPath": fpath.replace("\\", "/"),
                    "status": "generated",
                    "width": 540,
                    "height": 960,
                    "fileSizeBytes": len(png_bytes),
                    "sha256": sha,
                    "frames": [{"frame": idx * 100 + 50, "previewPath": fpath.replace("\\", "/")}],
                    "error": None,
                }
            )
            scenes_props.append(
                {
                    "id": sid,
                    "type": "diagram",
                    "badge": f"{idx + 1} • Scene {idx + 1}",
                    "narrationSegment": f"Narration for scene {idx + 1}.",
                    "startFrame": idx * 100,
                    "endFrame": idx * 100 + 99,
                }
            )

        _write_json(
            os.path.join(job_dir, "props.json"),
            {
                "hookTitle": "Phase C Review Test Short",
                "channelName": "Taskeen AIOps",
                "channelHandle": "@taskeen_aiops",
                "scenes": scenes_props,
                "captions": [
                    {"word": "Hello", "startFrame": 10, "endFrame": 20},
                    {"word": "World", "startFrame": 110, "endFrame": 120},
                ],
            },
        )
        _write_json(
            os.path.join(job_dir, "metadata.json"),
            {
                "videoId": job_id,
                "status": "awaiting_approval",
                "approval": {"decision": "pending", "autoPublish": False},
            },
        )
        _write_json(
            os.path.join(job_dir, "preview_manifest.json"),
            {
                "schemaVersion": PREVIEW_SCHEMA_VERSION,
                "videoId": job_id,
                "scriptPath": f"scripts/{job_id}.json",
                "compositionId": "TechShort",
                "compositionDimensions": {"width": 1080, "height": 1920, "fps": 30},
                "previewDimensions": {"width": 540, "height": 960, "scale": 0.5, "imageFormat": "png"},
                "cacheKey": "abc123",
                "sourceHashes": {"propsSha256": "p1", "remotionSourceDigest": "r1", "referencedAssets": {}},
                "generatedAt": "2026-12-15T00:00:00+00:00",
                "status": "generated",
                "fromCache": False,
                "sceneCount": scene_count,
                "generatedCount": scene_count,
                "scenes": scenes_manifest,
                "errors": [],
            },
        )
        return jobs_dir

    def _start_server(self, jobs_dir: str, default_job_id: str = "pc_job_01"):
        server = create_storyboard_server(port=0, jobs_dir=jobs_dir, default_job_id=default_job_id)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        host, port = server.server_address
        return server, thread, f"http://{host}:{port}"

    def _request(
        self,
        url: str,
        method: str = "GET",
        payload: dict | None = None,
        raw_body: bytes | None = None,
        headers: dict[str, str] | None = None,
        server=None,
        include_default_post_auth: bool = True,
    ):
        data = raw_body
        req_headers = dict(headers or {})
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json")
        if method == "POST" and include_default_post_auth and server is not None:
            port = server.server_address[1]
            req_headers.setdefault("Origin", f"http://127.0.0.1:{port}")
            req_headers.setdefault(CSRF_HEADER_NAME, server.csrf_token)
            req_headers.setdefault("Content-Type", "application/json")

        req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(req, timeout=5) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as err:
            try:
                return err.code, dict(err.headers), err.read()
            finally:
                err.close()

    def _raw_http_request(
        self,
        port: int,
        method: str,
        path: str,
        headers: dict[str, str],
        body: bytes = b"",
    ) -> tuple[int, dict[str, str], bytes]:
        conn = http.client.HTTPConnection(LOCAL_HOST, port, timeout=5)
        try:
            conn.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
            for k, v in headers.items():
                conn.putheader(k, v)
            conn.endheaders(body)
            resp = conn.getresponse()
            return resp.status, dict(resp.getheaders()), resp.read()
        finally:
            conn.close()

    def test_1_localhost_only_server_configuration_and_headers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td)
            with self.assertRaises(ValueError):
                create_storyboard_server(port=0, jobs_dir=jobs_dir, host="0.0.0.0")
            with self.assertRaises(ValueError):
                create_storyboard_server(port=0, jobs_dir=jobs_dir, host="192.168.1.10")
            with self.assertRaises(ValueError):
                create_storyboard_server(port=70000, jobs_dir=jobs_dir)

            server, thread, base_url = self._start_server(jobs_dir)
            try:
                self.assertEqual(server.server_address[0], LOCAL_HOST)
                actual_port = server.server_address[1]
                self.assertGreater(actual_port, 0)
                self.assertIn(f"127.0.0.1:{actual_port}", server.allowed_hosts)
                self.assertIn(f"localhost:{actual_port}", server.allowed_hosts)

                status, headers, body = self._request(f"{base_url}/api/health")
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(body)["host"], "127.0.0.1")
                self.assertEqual(headers.get("X-Frame-Options"), "DENY")
                self.assertIn("frame-ancestors 'none'", headers.get("Content-Security-Policy", ""))
                self.assertNotIn("Access-Control-Allow-Origin", headers)

                ui_status, ui_headers, ui_body = self._request(f"{base_url}/")
                self.assertEqual(ui_status, 200)
                self.assertIn("text/html", ui_headers.get("Content-Type", ""))
                self.assertEqual(ui_headers.get("X-Frame-Options"), "DENY")
                ui_csp = ui_headers.get("Content-Security-Policy", "")
                self.assertIn("frame-ancestors 'none'", ui_csp)
                self.assertIn("img-src 'self'", ui_csp)
                self.assertIn("connect-src 'self'", ui_csp)
                self.assertIn(b"Taskeen AIOps", ui_body)
                self.assertIn(server.csrf_token.encode("utf-8"), ui_body)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_2_and_3_manifest_loading_and_preview_image_serving(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td)
            server, thread, base_url = self._start_server(jobs_dir)
            try:
                status, _, body = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(status, 200)
                data = json.loads(body)
                self.assertEqual(data["job"]["hookTitle"], "Phase C Review Test Short")
                self.assertEqual(len(data["scenes"]), 3)
                self.assertEqual(data["scenes"][0]["narration"], "Narration for scene 1.")
                self.assertEqual(data["scenes"][0]["captionText"], "Hello")
                self.assertFalse(data["canApprove"])

                img_url = base_url + data["scenes"][0]["previewUrl"]
                img_status, img_headers, img_bytes = self._request(img_url)
                self.assertEqual(img_status, 200)
                self.assertEqual(img_headers.get("Content-Type"), "image/png")
                self.assertEqual(img_headers.get("X-Content-Type-Options"), "nosniff")
                self.assertEqual(img_headers.get("X-Frame-Options"), "DENY")
                self.assertTrue(img_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_4_and_5_invalid_ids_and_path_traversal_prevention(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td)
            secret_preview = os.path.join(jobs_dir, "pc_job_01", "previews", "secret.png")
            with open(secret_preview, "wb") as f:
                f.write(_make_png())

            server, thread, base_url = self._start_server(jobs_dir)
            try:
                for bad_url in (
                    f"{base_url}/api/jobs/missing_job_id",
                    f"{base_url}/api/jobs/..%2fsecret",
                    f"{base_url}/api/jobs/pc_job_01/previews/..%2fmetadata.json",
                    f"{base_url}/api/jobs/pc_job_01/previews/..%5cprops.json",
                    f"{base_url}/api/jobs/pc_job_01/previews/metadata.json",
                    f"{base_url}/api/jobs/pc_job_01/previews/secret.png",
                ):
                    code, _, _ = self._request(bad_url)
                    self.assertIn(code, {400, 403, 404}, f"Expected block for {bad_url}, got {code}")

                bad_scene_code, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/nonexistent-scene/review",
                    method="POST",
                    payload={"verdict": "accepted", "comment": ""},
                    server=server,
                )
                self.assertEqual(bad_scene_code, 404)

                bad_json_code, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=b"{not valid json",
                    server=server,
                )
                self.assertEqual(bad_json_code, 400)

                # Tampered manifest previewPath pointing outside previews/ must be rejected
                mpath = os.path.join(jobs_dir, "pc_job_01", "preview_manifest.json")
                with open(mpath, "r", encoding="utf-8") as mf:
                    manifest = json.load(mf)
                manifest["scenes"][0]["previewPath"] = "../secret/scene_00_01-scene-1_f50.png"
                _write_json(mpath, manifest)

                tampered_get, _, tampered_body = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(tampered_get, 200)
                self.assertFalse(json.loads(tampered_body)["previewIntegrity"]["valid"])
                tampered_img, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/previews/scene_00_01-scene-1_f50.png"
                )
                self.assertEqual(tampered_img, 409)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_6_through_11_review_persistence_and_approval_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td, scene_count=3)
            meta_path = os.path.join(jobs_dir, "pc_job_01", "metadata.json")
            with open(meta_path, "rb") as mf:
                before_meta = mf.read()

            server, thread, base_url = self._start_server(jobs_dir)
            try:
                # Extract CSRF token directly from served HTML UI boot config
                ui_code, _, ui_html = self._request(f"{base_url}/")
                self.assertEqual(ui_code, 200)
                m_boot = re.search(r"const BOOT_CONFIG = (\{.*?\});", ui_html.decode("utf-8"))
                assert m_boot is not None
                boot_cfg = json.loads(m_boot.group(1))
                ui_csrf = boot_cfg["csrfToken"]

                status, _, body = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(status, 200)
                initial = json.loads(body)
                manifest_hash = initial["manifest"]["previewManifestHash"]
                review_path = os.path.join(jobs_dir, "pc_job_01", "storyboard_review.json")
                self.assertTrue(os.path.isfile(review_path))
                self.assertFalse(os.path.exists(review_path + ".tmp"))
                self.assertEqual(initial["review"]["schemaVersion"], REVIEW_SCHEMA_VERSION)
                self.assertEqual(initial["review"]["decision"], "awaiting_review")

                # 9. Approval blocked when scenes are pending
                s_blk, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"manifestHash": manifest_hash},
                    server=server,
                )
                self.assertEqual(s_blk, 409)

                # 7 & 8. Accept scene 1 via UI-extracted token + localhost Origin
                port = server.server_address[1]
                s1, _, b1 = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    payload={"verdict": "accepted", "comment": "Hook looks sharp"},
                    headers={
                        "Origin": f"http://localhost:{port}",
                        "Sec-Fetch-Site": "same-origin",
                        CSRF_HEADER_NAME: ui_csrf,
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(s1, 200)
                self.assertEqual(json.loads(b1)["progress"]["accepted"], 1)

                s2, _, b2 = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/02-scene-2/review",
                    method="POST",
                    payload={"verdict": "changes_requested", "comment": "Make badge larger"},
                    server=server,
                )
                self.assertEqual(s2, 200)
                d2 = json.loads(b2)
                self.assertEqual(d2["review"]["decision"], "revision_requested")
                self.assertFalse(d2["canApprove"])

                # 10. Approval blocked when scenes request changes
                s_blk2, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"manifestHash": manifest_hash},
                    server=server,
                )
                self.assertEqual(s_blk2, 409)

                # Accept remaining scenes -> awaiting_review until explicit approve
                self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/02-scene-2/review",
                    method="POST",
                    payload={"verdict": "accepted", "comment": "Fixed"},
                    server=server,
                )
                s3, _, b3 = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/03-scene-3/review",
                    method="POST",
                    payload={"verdict": "accepted", "comment": ""},
                    server=server,
                )
                self.assertEqual(s3, 200)
                d3 = json.loads(b3)
                self.assertEqual(d3["review"]["decision"], "awaiting_review")
                self.assertTrue(d3["canApprove"])

                # 11. Explicit approval succeeds when all scenes accepted and manifestHash matches
                s_app, _, b_app = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"approvedBy": "local user", "manifestHash": manifest_hash},
                    headers={
                        "Origin": f"http://127.0.0.1:{port}",
                        "Sec-Fetch-Site": "same-origin",
                        CSRF_HEADER_NAME: ui_csrf,
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(s_app, 200)
                d_app = json.loads(b_app)
                self.assertEqual(d_app["review"]["decision"], "approved")
                self.assertEqual(
                    d_app["review"]["approval"]["approvedManifestHash"],
                    manifest_hash,
                )
                with open(meta_path, "rb") as mf:
                    self.assertEqual(mf.read(), before_meta)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_12_approval_invalidated_when_manifest_hash_changes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td, scene_count=2)
            server, thread, base_url = self._start_server(jobs_dir)
            try:
                _, _, b_init = self._request(f"{base_url}/api/jobs/pc_job_01")
                manifest_hash = json.loads(b_init)["manifest"]["previewManifestHash"]

                for sid in ("01-scene-1", "02-scene-2"):
                    self._request(
                        f"{base_url}/api/jobs/pc_job_01/scenes/{sid}/review",
                        method="POST",
                        payload={"verdict": "accepted", "comment": "ok"},
                        server=server,
                    )
                s_app, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"manifestHash": manifest_hash},
                    server=server,
                )
                self.assertEqual(s_app, 200)

                mpath = os.path.join(jobs_dir, "pc_job_01", "preview_manifest.json")
                with open(mpath, "r", encoding="utf-8") as mf:
                    manifest = json.load(mf)
                manifest["cacheKey"] = "updated_cache_key_xyz"
                _write_json(mpath, manifest)

                s_get, _, b_get = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(s_get, 200)
                payload = json.loads(b_get)
                self.assertEqual(payload["invalidatedReason"], "manifest_hash_changed")
                self.assertEqual(payload["review"]["decision"], "awaiting_review")
                self.assertIsNone(payload["review"]["approval"])
                self.assertEqual(payload["review"]["reviewRound"], 2)
                self.assertFalse(payload["canApprove"])
                self.assertTrue(all(s["verdict"] == "pending" for s in payload["review"]["scenes"]))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_13_and_14_corrupt_review_json_and_missing_preview_image(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td, scene_count=2)
            server, thread, base_url = self._start_server(jobs_dir)
            try:
                review_path = os.path.join(jobs_dir, "pc_job_01", "storyboard_review.json")
                with open(review_path, "w", encoding="utf-8") as f:
                    f.write("{corrupt json")
                c_get, _, c_body = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(c_get, 409)
                self.assertFalse(json.loads(c_body).get("approved", True))

                _write_json(
                    review_path,
                    {
                        "schemaVersion": REVIEW_SCHEMA_VERSION,
                        "videoId": "pc_job_01",
                        "previewManifestHash": "fake",
                        "decision": "approved",
                        "scenes": [
                            {"sceneId": "01-scene-1", "verdict": "pending", "comment": ""},
                            {"sceneId": "02-scene-2", "verdict": "pending", "comment": ""},
                        ],
                        "approval": {"approvedAt": "2026-12-15T00:00:00Z", "approvedManifestHash": "fake"},
                    },
                )
                forged_code, _, forged_body = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(forged_code, 409)
                self.assertFalse(json.loads(forged_body).get("approved", True))

                os.remove(review_path)
                _, _, b_init = self._request(f"{base_url}/api/jobs/pc_job_01")
                manifest_hash = json.loads(b_init)["manifest"]["previewManifestHash"]
                for sid in ("01-scene-1", "02-scene-2"):
                    self._request(
                        f"{base_url}/api/jobs/pc_job_01/scenes/{sid}/review",
                        method="POST",
                        payload={"verdict": "accepted", "comment": ""},
                        server=server,
                    )
                mpath = os.path.join(jobs_dir, "pc_job_01", "preview_manifest.json")
                with open(mpath, "r", encoding="utf-8") as mf:
                    manifest = json.load(mf)
                missing_img = manifest["scenes"][1]["previewPath"]
                missing_fname = os.path.basename(missing_img)
                os.remove(missing_img)

                s_get, _, b_get = self._request(f"{base_url}/api/jobs/pc_job_01")
                self.assertEqual(s_get, 200)
                d_get = json.loads(b_get)
                self.assertFalse(d_get["canApprove"])
                self.assertFalse(d_get["previewIntegrity"]["valid"])

                s_app, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"manifestHash": manifest_hash},
                    server=server,
                )
                self.assertEqual(s_app, 409)

                s_img, _, _ = self._request(f"{base_url}/api/jobs/pc_job_01/previews/{missing_fname}")
                self.assertEqual(s_img, 404)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_15_security_hardening_host_origin_csrf_body_and_no_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td, scene_count=2)
            server, thread, base_url = self._start_server(jobs_dir)
            try:
                port = server.server_address[1]
                # Initialize review file and accept scene 1 only (so scene 2 stays pending)
                _, _, b_init = self._request(f"{base_url}/api/jobs/pc_job_01")
                manifest_hash = json.loads(b_init)["manifest"]["previewManifestHash"]

                review_path = os.path.join(jobs_dir, "pc_job_01", "storyboard_review.json")
                with open(review_path, "rb") as rf:
                    baseline_review_bytes = rf.read()

                # 1. Malicious Host rejected on GET and POST
                c_host_get, _, _ = self._raw_http_request(
                    port,
                    "GET",
                    "/api/jobs/pc_job_01",
                    {"Host": f"rebind.evil.example:{port}"},
                )
                self.assertEqual(c_host_get, 403)

                c_host_wrong_port, _, _ = self._raw_http_request(
                    port,
                    "GET",
                    "/api/health",
                    {"Host": "127.0.0.1:9999"},
                )
                self.assertEqual(c_host_wrong_port, 403)

                body_accept = json.dumps({"verdict": "accepted", "comment": "hijack"}).encode("utf-8")
                c_host_post, _, _ = self._raw_http_request(
                    port,
                    "POST",
                    "/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    {
                        "Host": f"rebind.evil.example:{port}",
                        "Origin": f"http://127.0.0.1:{port}",
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "application/json",
                        "Content-Length": str(len(body_accept)),
                    },
                    body_accept,
                )
                self.assertEqual(c_host_post, 403)

                # 2. Foreign Origin rejected
                c_foreign_origin, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        "Origin": "https://evil.example",
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_foreign_origin, 403)

                # 3. Missing Origin rejected
                c_missing_origin, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_missing_origin, 403)

                # 4. Cross-site Fetch Metadata rejected
                c_cross_site, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        "Origin": f"http://127.0.0.1:{port}",
                        "Sec-Fetch-Site": "cross-site",
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_cross_site, 403)

                # 5. Missing and invalid CSRF token rejected
                c_no_csrf, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        "Origin": f"http://127.0.0.1:{port}",
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_no_csrf, 403)

                c_bad_csrf, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        "Origin": f"http://127.0.0.1:{port}",
                        CSRF_HEADER_NAME: "wrong-token",
                        "Content-Type": "application/json",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_bad_csrf, 403)

                # 6. text/plain POST rejected (415)
                c_text_plain, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=body_accept,
                    headers={
                        "Origin": f"http://127.0.0.1:{port}",
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "text/plain",
                    },
                    include_default_post_auth=False,
                )
                self.assertEqual(c_text_plain, 415)

                # 7. Oversized request rejected (413)
                oversize = json.dumps(
                    {"verdict": "accepted", "comment": "x" * (MAX_REQUEST_BODY_BYTES + 100)}
                ).encode("utf-8")
                c_oversize, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    method="POST",
                    raw_body=oversize,
                    server=server,
                )
                self.assertEqual(c_oversize, 413)

                # 8. Unsupported Transfer-Encoding rejected (400)
                c_te, _, _ = self._raw_http_request(
                    port,
                    "POST",
                    "/api/jobs/pc_job_01/scenes/01-scene-1/review",
                    {
                        "Host": f"127.0.0.1:{port}",
                        "Origin": f"http://127.0.0.1:{port}",
                        CSRF_HEADER_NAME: server.csrf_token,
                        "Content-Type": "application/json",
                        "Transfer-Encoding": "chunked",
                    },
                    b"0\r\n\r\n",
                )
                self.assertEqual(c_te, 400)

                # 9. Missing manifestHash and invalid approvedBy rejected on /approve (400)
                c_no_hash, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"approvedBy": "local user"},
                    server=server,
                )
                self.assertEqual(c_no_hash, 400)

                c_bad_actor, _, _ = self._request(
                    f"{base_url}/api/jobs/pc_job_01/approve",
                    method="POST",
                    payload={"approvedBy": {"bad": 1}, "manifestHash": manifest_hash},
                    server=server,
                )
                self.assertEqual(c_bad_actor, 400)

                # Critical proof: none of the rejected requests modified storyboard_review.json
                with open(review_path, "rb") as rf:
                    self.assertEqual(rf.read(), baseline_review_bytes)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_16_occupied_port_and_cli_port_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jobs_dir = self._seed_job(td, scene_count=1)
            server, thread, _ = self._start_server(jobs_dir)
            try:
                occupied_port = server.server_address[1]
                # CLI exits cleanly with code 1 when port is invalid or already occupied
                self.assertEqual(
                    server_cli_main(["--port", "70000", "--jobs-dir", jobs_dir]),
                    1,
                )
                if os.name == "nt":
                    # On Windows allow_reuse_address=False prevents second bind on occupied port
                    self.assertEqual(
                        server_cli_main(["--port", str(occupied_port), "--jobs-dir", jobs_dir]),
                        1,
                    )
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
