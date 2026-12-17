"""Reusable mixed-media production template presets for Taskeen AIOps."""

from typing import Any

TEMPLATE_PRESETS: dict[str, dict[str, Any]] = {
    "workflow_demo": {
        "template": "workflow_demo",
        "hookTitle": "Automate Lead Triage with n8n + AI Agents",
        "channelName": "Taskeen AIOps",
        "channelHandle": "@taskeen_aiops",
        "channelTagline": "BUILD AI SYSTEMS THAT WORK",
        "captionConfig": {
            "mode": "word",
            "position": "bottom",
            "emphasisKeywords": ["n8n", "agent", "webhook", "api"],
        },
        "audioConfig": {
            "voiceVolume": 1.0,
            "bgMusicVolume": 0.08,
            "bgMusicFadeInSeconds": 0.5,
            "bgMusicFadeOutSeconds": 1.0,
            "enableSfx": True,
        },
    },
    "ai_explainer": {
        "template": "ai_explainer",
        "hookTitle": "How LLM Tool Calling Actually Works",
        "channelName": "Taskeen AIOps",
        "channelHandle": "@taskeen_aiops",
        "channelTagline": "BUILD AI SYSTEMS THAT WORK",
        "captionConfig": {
            "mode": "sentence",
            "position": "bottom",
            "emphasisKeywords": ["llm", "tools", "json", "schema"],
        },
        "audioConfig": {
            "voiceVolume": 1.0,
            "bgMusicVolume": 0.08,
            "bgMusicFadeInSeconds": 0.5,
            "bgMusicFadeOutSeconds": 1.0,
            "enableSfx": True,
        },
    },
    "code_tutorial": {
        "template": "code_tutorial",
        "hookTitle": "Build Resilient Python AI Pipelines",
        "channelName": "Taskeen AIOps",
        "channelHandle": "@taskeen_aiops",
        "channelTagline": "BUILD AI SYSTEMS THAT WORK",
        "captionConfig": {
            "mode": "word",
            "position": "bottom",
            "emphasisKeywords": ["python", "retry", "async"],
        },
        "audioConfig": {
            "voiceVolume": 1.0,
            "bgMusicVolume": 0.08,
            "bgMusicFadeInSeconds": 0.5,
            "bgMusicFadeOutSeconds": 1.0,
            "enableSfx": True,
        },
    },
}


def apply_template_defaults(data: dict[str, Any]) -> dict[str, Any]:
    """Merge template defaults without overriding explicit script settings."""
    template_id = data.get("template")
    if not template_id or template_id not in TEMPLATE_PRESETS:
        return data

    preset = TEMPLATE_PRESETS[template_id]
    merged = dict(data)
    if "captionConfig" not in merged and "captionConfig" in preset:
        merged["captionConfig"] = dict(preset["captionConfig"])
    if "audioConfig" not in merged and "audioConfig" in preset:
        audio_cfg = dict(preset["audioConfig"])
        if merged.get("styleMode") == "reelShowcase":
            audio_cfg["bgMusicVolume"] = 0.12
        merged["audioConfig"] = audio_cfg
    return merged
