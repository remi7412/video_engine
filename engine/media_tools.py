"""FFmpeg and FFprobe discovery, media probing, and non-destructive preprocessing."""

import glob
import json
import os
import shutil
import subprocess
from typing import Any


def _find_remotion_binary(binary_base: str) -> str | None:
    exe_name = f"{binary_base}.exe" if os.name == "nt" else binary_base
    pattern = os.path.join("node_modules", "@remotion", "**", exe_name)
    matches = glob.glob(pattern, recursive=True)
    for match in matches:
        if os.path.isfile(match):
            return match
    return None


def find_ffprobe() -> str | None:
    """Locate ffprobe on PATH or inside Remotion's bundled compositor."""
    return shutil.which("ffprobe") or _find_remotion_binary("ffprobe")


def find_ffmpeg() -> str | None:
    """Locate ffmpeg on PATH or inside Remotion's bundled compositor."""
    return shutil.which("ffmpeg") or _find_remotion_binary("ffmpeg")


def probe_media(file_path: str) -> dict[str, Any]:
    """Return parsed format and stream metadata from ffprobe."""
    ffprobe = find_ffprobe()
    if not ffprobe:
        raise RuntimeError("ffprobe binary not found on PATH or in node_modules/@remotion")
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Media file not found for probing: {file_path}")

    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration,size,format_name:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,sample_rate,channels",
        "-of",
        "json",
        file_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout or "{}")

    fmt = data.get("format", {})
    streams = data.get("streams", [])
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration = float(fmt.get("duration") or 0.0)
    fps = 0.0
    if video_stream:
        rate_str = video_stream.get("r_frame_rate") or video_stream.get("avg_frame_rate") or "0/1"
        if "/" in rate_str:
            num, den = rate_str.split("/", 1)
            if float(den) > 0:
                fps = round(float(num) / float(den), 3)
        else:
            fps = float(rate_str)

    return {
        "duration": duration,
        "sizeBytes": int(fmt.get("size") or os.path.getsize(file_path)),
        "formatName": fmt.get("format_name"),
        "hasVideo": video_stream is not None,
        "hasAudio": audio_stream is not None,
        "videoCodec": video_stream.get("codec_name") if video_stream else None,
        "width": int(video_stream.get("width") or 0) if video_stream else 0,
        "height": int(video_stream.get("height") or 0) if video_stream else 0,
        "fps": fps,
        "audioCodec": audio_stream.get("codec_name") if audio_stream else None,
        "sampleRate": int(audio_stream.get("sample_rate") or 0) if audio_stream else 0,
        "channels": int(audio_stream.get("channels") or 0) if audio_stream else 0,
    }


def preprocess_audio_trim(
    src_path: str,
    dst_path: str,
    trim_start: float | None = None,
    trim_end: float | None = None,
) -> str:
    """Trim or normalize-copy an audio file without clipping when trimming is requested."""
    os.makedirs(os.path.dirname(dst_path) or ".", exist_ok=True)
    start = float(trim_start or 0.0)
    needs_trim = start > 0.0 or (trim_end is not None and float(trim_end) > start)

    if not needs_trim:
        shutil.copy2(src_path, dst_path)
        return dst_path

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to trim human narration audio")

    ext = os.path.splitext(dst_path)[1].lower()
    tmp_path = f"{dst_path}.tmp{ext}"
    cmd = [ffmpeg, "-y", "-i", src_path]
    if start > 0.0:
        cmd.extend(["-ss", f"{start:.3f}"])
    if trim_end is not None and float(trim_end) > start:
        cmd.extend(["-to", f"{float(trim_end):.3f}"])

    # Avoid clipping and preserve clean quality
    if ext == ".wav":
        cmd.extend(["-c:a", "pcm_s16le", tmp_path])
    else:
        cmd.extend(["-c:a", "libmp3lame", "-q:a", "2", tmp_path])

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        os.replace(tmp_path, dst_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
    return dst_path


def preprocess_video_if_needed(src_path: str, dst_path: str) -> str:
    """Stage MP4 directly or transcode MOV/incompatible clips to H.264 MP4 when needed."""
    os.makedirs(os.path.dirname(dst_path) or ".", exist_ok=True)
    ext = os.path.splitext(src_path)[1].lower()

    if ext == ".mp4":
        shutil.copy2(src_path, dst_path)
        return dst_path

    # Remux/transcode .mov to H.264 MP4 only when necessary for consistent Remotion decoding
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        shutil.copy2(src_path, dst_path)
        return dst_path

    tmp_path = f"{dst_path}.tmp.mp4"
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        src_path,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-preset",
        "veryfast",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        tmp_path,
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        os.replace(tmp_path, dst_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
    return dst_path
