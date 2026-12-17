import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RESEARCH_DIR = Path(r"D:\youtube-shorts-engine\research")
YT_DLP = str(RESEARCH_DIR / ".venv" / "Scripts" / "yt-dlp.exe")

CHANNELS = [
    {
        "slug": "ai_learners",
        "url": "https://www.youtube.com/@AILearnersbyabhijeet",
    },
    {
        "slug": "ishan_sharma",
        "url": "https://www.youtube.com/@ishansharma7390",
    },
    {
        "slug": "vaibhav_sisinty",
        "url": "https://www.youtube.com/@vaibhavsisinty",
    },
    {
        "slug": "nawaz_shaikh",
        "url": "https://www.youtube.com/@thenawazshaikhceo",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_yt_dlp(args: list[str], timeout: int = 180) -> tuple[int, str, str]:
    cmd = [YT_DLP, "--no-warnings", "--ignore-errors"] + args
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return proc.returncode, proc.stdout, proc.stderr


def clean_vtt_to_text(vtt_path: Path) -> tuple[str, str]:
    """Return (plain_text, timestamped_text) from a VTT or SRT file without translating."""
    raw = vtt_path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    ts_lines = []
    plain_lines = []
    seen_recent = []

    ts_pattern = re.compile(r"(\d{2}:\d{2}:\d{2}[.,]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.,]\d{3}|\d{2}:\d{2}[.,]\d{3}\s*-->\s*\d{2}:\d{2}[.,]\d{3})")
    tag_pattern = re.compile(r"<[^>]+>")

    current_ts = None
    for line in lines:
        s = line.strip()
        if not s or s.startswith("WEBVTT") or s.startswith("Kind:") or s.startswith("Language:"):
            continue
        if s.isdigit():
            continue
        m = ts_pattern.search(s)
        if m:
            current_ts = m.group(1)
            continue
        cleaned = tag_pattern.sub("", s).strip()
        if not cleaned:
            continue
        # Deduplicate consecutive identical/rolling caption lines
        if seen_recent and cleaned == seen_recent[-1]:
            continue
        seen_recent.append(cleaned)
        if len(seen_recent) > 5:
            seen_recent.pop(0)
        plain_lines.append(cleaned)
        if current_ts:
            ts_lines.append(f"[{current_ts}] {cleaned}")
        else:
            ts_lines.append(cleaned)

    return "\n".join(plain_lines) + "\n", "\n".join(ts_lines) + "\n"


def discover_channel(channel: dict) -> dict:
    slug = channel["slug"]
    url = channel["url"]
    videos_url = url.rstrip("/") + "/videos"
    ch_dir = RESEARCH_DIR / "raw" / slug
    entries_path = ch_dir / "channel_entries.jsonl"

    print(f"[{slug}] Discovering videos from {videos_url} ...")
    rc, out, err = run_yt_dlp(["--flat-playlist", "--dump-json", videos_url], timeout=300)

    entries = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            entries.append(obj)
        except json.JSONDecodeError:
            pass

    with entries_path.open("w", encoding="utf-8") as f:
        for obj in entries:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    # Resolve channel identity from first entry if available
    resolved_channel = None
    resolved_channel_id = None
    resolved_uploader = None
    for e in entries:
        resolved_channel = e.get("channel") or e.get("playlist_channel") or resolved_channel
        resolved_channel_id = e.get("channel_id") or e.get("playlist_channel_id") or resolved_channel_id
        resolved_uploader = e.get("uploader") or e.get("playlist_uploader") or resolved_uploader
        if resolved_channel or resolved_channel_id:
            break

    # Filter: exclude Shorts and videos < 180s
    eligible = []
    for e in entries:
        vid_url = e.get("url") or e.get("webpage_url") or ""
        if "/shorts/" in vid_url:
            continue
        dur = e.get("duration")
        if dur is None or dur < 180:
            continue
        views = e.get("view_count")
        if views is None:
            views = -1
        eligible.append(e)

    eligible.sort(key=lambda x: x.get("view_count") or 0, reverse=True)
    top3 = eligible[:3]

    return {
        "slug": slug,
        "requested_url": url,
        "videos_listing_url": videos_url,
        "resolved_channel": resolved_channel,
        "resolved_channel_id": resolved_channel_id,
        "resolved_uploader": resolved_uploader,
        "total_entries_listed": len(entries),
        "eligible_longform_count": len(eligible),
        "channel_entries_jsonl": str(entries_path),
        "channel_entries_sha256": sha256_file(entries_path),
        "discovery_returncode": rc,
        "discovery_stderr": err.strip()[:1000] if err else "",
        "top_candidates": [
            {
                "id": v.get("id"),
                "title": v.get("title"),
                "url": f"https://www.youtube.com/watch?v={v.get('id')}" if v.get("id") else v.get("url"),
                "duration": v.get("duration"),
                "view_count": v.get("view_count"),
            }
            for v in top3
        ],
    }


def download_video_assets(slug: str, video_id: str) -> dict:
    vid_url = f"https://www.youtube.com/watch?v={video_id}"
    vid_dir = RESEARCH_DIR / "raw" / slug / "videos" / video_id
    vid_dir.mkdir(parents=True, exist_ok=True)
    out_tmpl = str(vid_dir / f"{video_id}.%(ext)s")

    print(f"[{slug}/{video_id}] Verifying metadata & downloading thumbnail/subtitles...")
    # Step 1: Metadata + Thumbnail + Manual Subtitles (en, hi)
    rc_meta, _, err_meta = run_yt_dlp(
        [
            "--skip-download",
            "--write-info-json",
            "--write-thumbnail",
            "--write-subs",
            "--sub-langs", "en,hi,en-US,en-GB,hi-IN",
            "--sub-format", "vtt/srt/best",
            "-o", out_tmpl,
            vid_url,
        ],
        timeout=180,
    )

    info_path = vid_dir / f"{video_id}.info.json"
    info_data = {}
    if info_path.exists():
        try:
            info_data = json.loads(info_path.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            pass

    # Check if any manual subtitle was downloaded
    sub_files = [p for p in vid_dir.iterdir() if p.suffix.lower() in {".vtt", ".srt"}]
    transcript_source = "Manual" if sub_files else None

    # Step 2: If no manual subtitles, try automatic subtitles
    rc_auto = None
    err_auto = ""
    if not sub_files:
        time.sleep(1.5)
        rc_auto, _, err_auto = run_yt_dlp(
            [
                "--skip-download",
                "--write-auto-subs",
                "--sub-langs", "en,hi,en-US,en-GB,hi-IN",
                "--sub-format", "vtt/srt/best",
                "-o", out_tmpl,
                vid_url,
            ],
            timeout=180,
        )
        sub_files = [p for p in vid_dir.iterdir() if p.suffix.lower() in {".vtt", ".srt"}]
        if sub_files:
            transcript_source = "Automatic"
        else:
            transcript_source = "Unavailable"

    # Extract plain-text & timestamped transcripts for each subtitle file
    transcripts_extracted = []
    for sf in sub_files:
        plain_txt, ts_txt = clean_vtt_to_text(sf)
        plain_path = vid_dir / f"{sf.stem}.txt"
        ts_path = vid_dir / f"{sf.stem}.timestamped.txt"
        plain_path.write_text(plain_txt, encoding="utf-8")
        ts_path.write_text(ts_txt, encoding="utf-8")
        transcripts_extracted.append(
            {
                "subtitle_file": sf.name,
                "plain_text_file": plain_path.name,
                "timestamped_file": ts_path.name,
            }
        )

    # Identify thumbnail
    thumb_exts = {".jpg", ".jpeg", ".png", ".webp"}
    thumb_files = [p for p in vid_dir.iterdir() if p.suffix.lower() in thumb_exts]

    # Compute SHA-256 for all files in vid_dir
    files_manifest = []
    for p in sorted(vid_dir.iterdir()):
        if p.is_file():
            files_manifest.append(
                {
                    "filename": p.name,
                    "size_bytes": p.stat().st_size,
                    "sha256": sha256_file(p),
                }
            )

    return {
        "video_id": video_id,
        "url": vid_url,
        "title": info_data.get("title"),
        "duration_seconds": info_data.get("duration"),
        "view_count": info_data.get("view_count"),
        "upload_date": info_data.get("upload_date"),
        "uploader": info_data.get("uploader"),
        "channel": info_data.get("channel"),
        "channel_id": info_data.get("channel_id"),
        "thumbnail_url": info_data.get("thumbnail"),
        "thumbnail_available": len(thumb_files) > 0,
        "thumbnail_files": [p.name for p in thumb_files],
        "transcript_status": transcript_source,
        "subtitle_files": [p.name for p in sub_files],
        "transcripts_extracted": transcripts_extracted,
        "unavailable_reason": (err_auto or err_meta or "No en/hi subtitles returned by yt-dlp").strip()[:500]
        if transcript_source == "Unavailable"
        else None,
        "files": files_manifest,
        "errors": {
            "meta_stderr": err_meta.strip()[:500] if err_meta else "",
            "auto_sub_stderr": err_auto.strip()[:500] if err_auto else "",
        },
    }


def main():
    rc_ver, ytdlp_ver, _ = run_yt_dlp(["--version"])
    manifest = {
        "phase": "1A",
        "collection_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version.split()[0],
        "yt_dlp_version": ytdlp_ver.strip(),
        "channels": [],
    }

    for ch in CHANNELS:
        ch_info = discover_channel(ch)
        time.sleep(2)
        selected_videos = []
        for cand in ch_info["top_candidates"]:
            vid_id = cand.get("id")
            if not vid_id:
                continue
            vid_res = download_video_assets(ch["slug"], vid_id)
            selected_videos.append(vid_res)
            time.sleep(2)
        ch_info["selected_videos"] = selected_videos
        manifest["channels"].append(ch_info)

    manifest_path = RESEARCH_DIR / "collection_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done. Manifest written to {manifest_path}")


if __name__ == "__main__":
    main()
