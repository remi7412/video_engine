# Beat Spec Schema (`beats.json`), Themes & Safe Zones

## Top-Level Fields
```json
{
  "fps": 30,
  "theme": "clean_apple",
  "bgm": {
    "file": "clean_ugc_uplift_110bpm.wav",
    "gain_db": -22,
    "duck": true
  },
  "beats": [
    {
      "id": "beat_1_hook",
      "design": "ML01_apple_bento_stat",
      "start": 0.25,
      "end": 3.10,
      "zone": "lower_card",
      "sfx": "ui_tone.wav",
      "sfx_gain_db": -9,
      "props": {
        "eyebrow": "PERFORMANCE",
        "metric": "3.4x",
        "title": "Faster Reel Production",
        "sub": "Clean Apple Light aesthetic"
      }
    }
  ]
}
```

## 8 Built-In Themes (`theme`)
- `clean_apple` — Pure white/frosted light Apple & Notion aesthetic with `#007AFF` blue accent
- `warm_editorial` — Ivory/parchment magazine paper with `#D97706` amber & `#C2410C` terracotta ink
- `luxury_noir` — Deep obsidian `#09090B` with `#F5C451` champagne gold border & ivory type
- `mint_ugc` — Crisp white + `#ECFDF5` soft mint with `#10B981` emerald & `#0EA5E9` sky accents
- `finance_pro` — Wall Street `#0B192C` navy with `#22C55E` market green & `#38BDF8` cyan
- `sunset_pop` — Warm peach `#FFF7ED` with `#FF4D6D` coral pink & `#FF9E00` tangerine
- `lavender_soft` — Soft `#FAF5FF` violet SaaS aesthetic with `#7C3AED` purple & `#EC4899` pink
- `neon_cyber` — Classic `#0D111A` dark mode with `#D4FF00` neon lime accent

*(You can set `"theme"` globally in `beats.json`, per beat, or via CLI `--theme <name>`.)*

## Beat Object Fields
| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique beat folder name for rendered frames |
| `design` | string | Exact ID from the 70-design registry |
| `theme` | string (opt) | Override theme for this specific beat |
| `start`, `end` | float (sec) | Timeline start & end in seconds |
| `zone` | string (opt) | Named vertical preset (see Safe Zones below) |
| `y` | int (opt) | Exact top-left Y pixel offset inside `1080x1920` (overrides `zone`) |
| `x` | string (opt) | FFmpeg overlay X expression (default `"(W-w)/2"`) |
| `width`, `height` | int (opt) | Override design viewport stage size |
| `sfx` | string (opt) | WAV filename inside `Assets/SFX/` (defaults to design's paired SFX) |
| `sfx_cues` | array (opt) | Multi-cue list `[{"offset": 0.0, "file": "swish_fast.wav", "gain_db": -10}]` |
| `exit_sfx` | string (opt) | Exit swoosh WAV played at `dur - 0.24s` |
| `sfx_gain_db` | float (opt) | SFX volume adjustment in dB (default `-10`) |
| `props` | object | Design-specific text, numbers, and hex overrides (`accent`, `surface`, etc.) |

## Instagram `4:5` Feed-Safe Zones (`1080x1920`)
Instagram Home Feed crops `1080x1920` vertically to `y = 285..1635px`. Stage 1 headlines occupy `y ≈ 295–405px`, and Stage 1 subtitles occupy `y ≈ 1475px`.

| Zone Key | Y (`px`) | Best Used When |
|---|---|---|
| `top_bar` | `295` | Compact top bar (`BC03`) when no Stage 1 headline is active |
| `upper_card` | `320` | Upper sky zone when no Stage 1 headline is active |
| `upper_headline_clear` | `415` | Upper-middle zone right below Stage 1 headline (check head clearance) |
| `lower_card` | `1120` | Chest/jacket zone cleanly below speaker face & above `y=1475` subtitles |
| `bottom_banner` | `1220` | Lower-third ticker/CTA pills (`KT05`, `BC01`, `BC02`, `SC03`) |
| `fullscreen` | `0` | Full `1080x1920` HUD overlays (`BC05_rec_camera_hud`) |
