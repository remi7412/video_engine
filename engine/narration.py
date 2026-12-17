"""Provider-independent narration engine (Human MP3/WAV + extensible AI TTS)."""

import asyncio
import json
import os
import time
from typing import Any
import urllib.error
import urllib.request

import edge_tts

from .media_tools import preprocess_audio_trim, probe_media
from .schema import link_or_copy, resolve_input_asset_path

FPS = 30


class TTSConfigurationError(RuntimeError):
    """Raised when an AI TTS provider is unconfigured or unavailable."""


class TTSProvider:
    """Base interface for pluggable AI TTS providers."""

    name: str = "base"

    def synthesize(
        self,
        text: str,
        voice: str,
        audio_out_path: str,
    ) -> tuple[list[dict[str, Any]], int]:
        raise NotImplementedError


def align_text_to_duration(
    text: str, total_duration_sec: float, start_offset_sec: float = 0.0
) -> list[dict[str, Any]]:
    """Generate deterministic word-level frame timings proportional to word length."""
    tokens = [t for t in text.strip().split() if t]
    if not tokens or total_duration_sec <= 0:
        return []

    weights = [max(1, len(tok)) for tok in tokens]
    total_weight = sum(weights)
    captions: list[dict[str, Any]] = []
    cursor_sec = start_offset_sec

    for tok, w in zip(tokens, weights):
        dur_sec = total_duration_sec * (w / total_weight)
        start_frame = int(round(cursor_sec * FPS))
        end_frame = max(start_frame + 1, int(round((cursor_sec + dur_sec) * FPS)))
        captions.append(
            {
                "word": tok,
                "startFrame": start_frame,
                "endFrame": end_frame,
            }
        )
        cursor_sec += dur_sec

    return captions


class EdgeTTSProvider(TTSProvider):
    """Free neural TTS via Microsoft Edge TTS with WordBoundary timestamps."""

    name = "edge_tts"

    def __init__(self, retries: int = 4) -> None:
        self.retries = retries

    async def _synthesize_async(
        self, text: str, voice: str, audio_out_path: str
    ) -> tuple[list[dict[str, Any]], int]:
        tmp_path = f"{audio_out_path}.tmp.mp3"
        os.makedirs(os.path.dirname(audio_out_path) or ".", exist_ok=True)
        communicate = edge_tts.Communicate(text, voice, boundary="WordBoundary")

        captions: list[dict[str, Any]] = []
        max_end_frame = 0

        try:
            with open(tmp_path, "wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        start_sec = chunk["offset"] / 10_000_000
                        dur_sec = chunk["duration"] / 10_000_000
                        start_frame = int(round(start_sec * FPS))
                        end_frame = max(
                            start_frame + 1, int(round((start_sec + dur_sec) * FPS))
                        )
                        captions.append(
                            {
                                "word": chunk["text"],
                                "startFrame": start_frame,
                                "endFrame": end_frame,
                            }
                        )
                        if end_frame > max_end_frame:
                            max_end_frame = end_frame

            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) == 0:
                raise RuntimeError("Edge TTS produced an empty audio file")
            os.replace(tmp_path, audio_out_path)
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

        if not captions:
            try:
                info = probe_media(audio_out_path)
                dur = float(info.get("duration") or 0.0)
                if dur > 0:
                    captions = align_text_to_duration(text, dur)
                    max_end_frame = captions[-1]["endFrame"] if captions else int(round(dur * FPS))
            except Exception:
                pass

        total_frames = max(FPS, max_end_frame + FPS)
        return captions, total_frames

    def synthesize(
        self, text: str, voice: str, audio_out_path: str
    ) -> tuple[list[dict[str, Any]], int]:
        for attempt in range(1, self.retries + 1):
            try:
                return asyncio.run(self._synthesize_async(text, voice, audio_out_path))
            except Exception:
                if attempt == self.retries:
                    raise
                wait_sec = attempt * 4
                print(
                    f"TTS connection dropped (attempt {attempt}/{self.retries}). Retrying in {wait_sec}s..."
                )
                time.sleep(wait_sec)
        raise RuntimeError("Unreachable EdgeTTS retry exit")


class OpenAITTSProvider(TTSProvider):
    """Optional OpenAI TTS provider gated strictly on OPENAI_API_KEY env var."""

    name = "openai"

    def synthesize(
        self, text: str, voice: str, audio_out_path: str
    ) -> tuple[list[dict[str, Any]], int]:
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise TTSConfigurationError(
                "OpenAI TTS selected, but OPENAI_API_KEY is not set in environment variables. "
                "Set OPENAI_API_KEY, use 'provider': 'edge_tts', or switch to human narration ('mode': 'human')."
            )

        payload = json.dumps(
            {
                "model": os.environ.get("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"),
                "input": text,
                "voice": voice or "onyx",
                "response_format": "mp3",
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            "https://api.openai.com/v1/audio/speech",
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        os.makedirs(os.path.dirname(audio_out_path) or ".", exist_ok=True)
        tmp_path = f"{audio_out_path}.tmp.mp3"
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            if not data:
                raise RuntimeError("OpenAI TTS returned empty response")
            with open(tmp_path, "wb") as f:
                f.write(data)
            os.replace(tmp_path, audio_out_path)
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

        info = probe_media(audio_out_path)
        dur = max(1.0, float(info.get("duration") or 1.0))
        captions = align_text_to_duration(text, dur)
        total_frames = max(FPS, int(round(dur * FPS)) + FPS)
        return captions, total_frames


class ElevenLabsTTSProvider(TTSProvider):
    """Optional ElevenLabs TTS provider gated strictly on ELEVENLABS_API_KEY env var."""

    name = "elevenlabs"

    def synthesize(
        self, text: str, voice: str, audio_out_path: str
    ) -> tuple[list[dict[str, Any]], int]:
        api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
        if not api_key:
            raise TTSConfigurationError(
                "ElevenLabs TTS selected, but ELEVENLABS_API_KEY is not set in environment variables. "
                "Set ELEVENLABS_API_KEY, use 'provider': 'edge_tts', or switch to human narration ('mode': 'human')."
            )

        voice_id = voice or os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        payload = json.dumps(
            {
                "text": text,
                "model_id": os.environ.get("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            data=payload,
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            method="POST",
        )
        os.makedirs(os.path.dirname(audio_out_path) or ".", exist_ok=True)
        tmp_path = f"{audio_out_path}.tmp.mp3"
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            if not data:
                raise RuntimeError("ElevenLabs TTS returned empty response")
            with open(tmp_path, "wb") as f:
                f.write(data)
            os.replace(tmp_path, audio_out_path)
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

        info = probe_media(audio_out_path)
        dur = max(1.0, float(info.get("duration") or 1.0))
        captions = align_text_to_duration(text, dur)
        total_frames = max(FPS, int(round(dur * FPS)) + FPS)
        return captions, total_frames


def get_tts_provider(provider_name: str) -> TTSProvider:
    """Resolve configured AI TTS provider or fail clearly with actionable alternatives."""
    key = (provider_name or "edge_tts").strip().lower()
    if key == "edge_tts":
        return EdgeTTSProvider()
    if key == "openai":
        return OpenAITTSProvider()
    if key == "elevenlabs":
        return ElevenLabsTTSProvider()
    raise TTSConfigurationError(
        f"No valid TTS provider configured for '{provider_name}'. "
        "Supported AI providers: 'edge_tts' (free default), 'openai' (OPENAI_API_KEY), "
        "'elevenlabs' (ELEVENLABS_API_KEY). Alternatively, use human narration ('mode': 'human')."
    )


def process_narration(
    data: dict[str, Any],
    script_path: str,
    video_id: str,
    default_voice: str,
    jobs_dir: str = "jobs",
    public_dir: str = "public",
) -> dict[str, Any]:
    """Produce isolated narration audio, captions, and target frame duration."""
    narration_field = data.get("narration")
    scenes = data.get("scenes") or []

    # Normalize string or omitted narration into config dict
    if isinstance(narration_field, str):
        narration_cfg: dict[str, Any] = {
            "mode": "ai",
            "provider": data.get("ttsProvider", "edge_tts"),
            "voice": data.get("voice") or default_voice,
            "text": narration_field,
        }
    elif isinstance(narration_field, dict):
        narration_cfg = dict(narration_field)
        narration_cfg.setdefault("mode", "ai")
    else:
        narration_cfg = {"mode": "none", "text": ""}

    mode = narration_cfg["mode"]
    audio_job_dir = os.path.join(jobs_dir, video_id, "assets", "audio")
    audio_public_dir = os.path.join(public_dir, "jobs", video_id, "assets", "audio")
    os.makedirs(audio_job_dir, exist_ok=True)
    os.makedirs(audio_public_dir, exist_ok=True)

    # MODE A: Human narration (MP3/WAV) — never calls AI TTS
    if mode == "human":
        raw_audio = narration_cfg.get("audioFile", "")
        resolved = resolve_input_asset_path(raw_audio, script_path)
        if not resolved:
            raise FileNotFoundError(
                f"Human narration audio file not found: '{raw_audio}'"
            )

        ext = os.path.splitext(resolved)[1].lower()
        if ext not in {".mp3", ".wav"}:
            raise ValueError(
                f"Unsupported human narration format '{ext}'. Supported: .mp3, .wav"
            )

        out_name = f"narration{ext}"
        job_audio_path = os.path.join(audio_job_dir, out_name)
        public_audio_path = os.path.join(audio_public_dir, out_name)
        audio_rel = f"jobs/{video_id}/assets/audio/{out_name}"

        trim_start = narration_cfg.get("trimStartSeconds")
        trim_end = narration_cfg.get("trimEndSeconds")
        preprocess_audio_trim(resolved, job_audio_path, trim_start, trim_end)
        link_or_copy(job_audio_path, public_audio_path)

        probe = probe_media(job_audio_path)
        if not probe.get("hasAudio") or probe.get("duration", 0.0) <= 0.0:
            raise RuntimeError(f"Human narration file has no valid audio stream: {resolved}")

        audio_dur = float(probe["duration"])
        total_frames = max(FPS, int(round(audio_dur * FPS)) + FPS)

        # Resolve captions: explicit word captions -> explicit sentence captions -> transcript/scene text
        explicit_captions = narration_cfg.get("captions") or data.get("captions")
        explicit_sentences = narration_cfg.get("sentenceCaptions") or data.get("sentenceCaptions")

        if isinstance(explicit_captions, list) and len(explicit_captions) > 0:
            captions = explicit_captions
        else:
            transcript = narration_cfg.get("transcript") or narration_cfg.get("text")
            if isinstance(transcript, str) and transcript.strip():
                captions = align_text_to_duration(transcript, audio_dur)
            else:
                captions = _captions_from_scenes(scenes, audio_dur)

        return {
            "mode": "human",
            "provider": "human_recording",
            "hasNarration": True,
            "audioRel": audio_rel,
            "audioJobPath": job_audio_path,
            "audioPublicPath": public_audio_path,
            "audioDurationSeconds": round(audio_dur, 3),
            "captions": captions,
            "sentenceCaptions": explicit_sentences or [],
            "totalFrames": total_frames,
        }

    # MODE B: AI narration (provider-independent, edge-tts free default)
    if mode == "ai":
        text = narration_cfg.get("text")
        if not isinstance(text, str) or not text.strip():
            segments = [
                s.get("narrationSegment", "").strip()
                for s in scenes
                if isinstance(s.get("narrationSegment"), str) and s.get("narrationSegment", "").strip()
            ]
            text = " ".join(segments)

        if not text.strip():
            raise ValueError("AI narration enabled, but no narration text was provided.")

        provider_name = narration_cfg.get("provider") or data.get("ttsProvider") or "edge_tts"
        voice = narration_cfg.get("voice") or data.get("voice") or default_voice

        # Preserve legacy voice path convention for Milestone 1 compatibility when no scenes
        if not scenes:
            public_voice_path = os.path.join(public_dir, "jobs", video_id, "voice.mp3")
            job_voice_path = os.path.join(jobs_dir, video_id, "voice.mp3")
            audio_rel = f"jobs/{video_id}/voice.mp3"
        else:
            public_voice_path = os.path.join(audio_public_dir, "narration.mp3")
            job_voice_path = os.path.join(audio_job_dir, "narration.mp3")
            audio_rel = f"jobs/{video_id}/assets/audio/narration.mp3"

        provider = get_tts_provider(provider_name)
        captions, total_frames = provider.synthesize(text, voice, job_voice_path)
        link_or_copy(job_voice_path, public_voice_path)

        probe = probe_media(job_voice_path)
        audio_dur = float(probe.get("duration") or (total_frames / FPS))

        return {
            "mode": "ai",
            "provider": provider.name,
            "voice": voice,
            "hasNarration": True,
            "audioRel": audio_rel,
            "audioJobPath": job_voice_path,
            "audioPublicPath": public_voice_path,
            "audioDurationSeconds": round(audio_dur, 3),
            "captions": captions,
            "sentenceCaptions": narration_cfg.get("sentenceCaptions") or data.get("sentenceCaptions") or [],
            "totalFrames": total_frames,
        }

    # Silent / visual-only mode when narration is explicitly omitted
    return {
        "mode": "none",
        "provider": "none",
        "hasNarration": False,
        "audioRel": "",
        "audioJobPath": "",
        "audioPublicPath": "",
        "audioDurationSeconds": 0.0,
        "captions": data.get("captions") or [],
        "sentenceCaptions": data.get("sentenceCaptions") or [],
        "totalFrames": max(FPS, int(round(sum(float(s.get("durationSeconds", 5.0)) for s in scenes) * FPS))),
    }


def _captions_from_scenes(
    scenes: list[dict[str, Any]], total_duration_sec: float
) -> list[dict[str, Any]]:
    """Build timed word captions from per-scene caption/narrationSegment text."""
    if not scenes:
        return []

    explicit_total = sum(float(s.get("durationSeconds") or 0.0) for s in scenes)
    use_explicit = explicit_total > 0 and all(s.get("durationSeconds") for s in scenes)

    captions: list[dict[str, Any]] = []
    cursor = 0.0
    per_scene_default = total_duration_sec / len(scenes)

    for s in scenes:
        seg_dur = (
            total_duration_sec * (float(s["durationSeconds"]) / explicit_total)
            if use_explicit
            else per_scene_default
        )
        text = (s.get("narrationSegment") or s.get("caption") or "").strip()
        if text:
            captions.extend(align_text_to_duration(text, seg_dur, cursor))
        cursor += seg_dur

    return captions
