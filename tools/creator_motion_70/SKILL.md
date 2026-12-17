---
name: creator_motion_70
description: >-
  Renders 77 deterministic 30fps motion-graphics & audio-reactive Sound Motion overlays across 8
  visual themes (Minimal Apple, Warm Editorial, Luxury Noir, Mint UGC, Finance Pro, Sunset Pop,
  Lavender Soft, Neon Cyber) for 9:16 Reels and Shorts (1080x1920) inside IG 4:5 safe zones using
  Playwright, GSAP, and FFmpeg with multi-cue SFX, voice-reactive waveforms, and auto-ducked BGM.
  Use when adding Stage 2 cards, Bento stats, Apple/Notion UI, charts, luxury titles, receipts,
  sound-reactive visualizers, chat mockups, terminal snippets, kinetic text, or CTAs onto vertical videos.
---

# Creator Motion 70+ (Multi-Theme & Sound Motion)

Render transparent RGBA PNG sequences for **77 animated motion & sound-motion presets** across **11 categories** and **8 curated visual themes**, with **real voice-reactive motion**, **multi-cue SFX**, and **auto-ducked BGM**.

## 8 Built-In Visual Themes (`--theme` or `"theme"` in `beats.json`)
`clean_apple` · `warm_editorial` · `luxury_noir` · `mint_ugc` · `finance_pro` · `sunset_pop` · `lavender_soft` · `neon_cyber`

## Sound Motion Features
- **Audio-Reactive Visuals:** `build` automatically extracts a per-frame voice loudness envelope from `<input.mp4>` so `SM01`, `SM03`, `SM04`, `SM06`, `AI03`, and `CN05` pulse dynamically to your voice.
- **Multi-Cue SFX (`--with-sfx`):** Triggers entry + mid-beat action SFX (clicks, stamps, flips, impacts) + optional `--exit-sfx swish_fast.wav`.
- **Auto-Ducked BGM (`--bgm`):** Loops `Assets/BGM/*.wav` underneath voice with FFmpeg `sidechaincompress` ducking.
- **Voice Polish (`--voice-polish`):** Optional `arnndn` (`Assets/Vendor/sh.rnnn`) denoising + `-14 LUFS` loudnorm.

## Progressive Disclosure (Save Tokens)
- Pick a design ID below or view `assets/catalog/catalog_page_1.png`–`catalog_page_6.png`.
- Read [references/catalog.md](./references/catalog.md) only when checking exact `props` keys for a chosen ID.
- Read [references/spec-schema.md](./references/spec-schema.md) only for JSON schema, BGM/SFX cue format, or safe-zone coordinates.

## 77-Design Index (11 Categories x 7 Presets)

- **01. Neo-Brutalist (`NB01`–`NB07`):** `NB01_comic_pop_hook`, `NB02_brutal_split_vs`, `NB03_sticker_stack_3`, `NB04_brutal_alert_banner`, `NB05_comic_speech_bubble`, `NB06_brutal_step_pill`, `NB07_price_drop_slash`
- **02. AI & Tech UI (`AI01`–`AI07`):** `AI01_prompt_window`, `AI02_model_switch_pill`, `AI03_audio_eq_voice`, `AI04_pipeline_nodes`, `AI05_scan_hud_box`, `AI06_tool_dock_bar`, `AI07_ai_thinking_card`
- **03. Paper & Editorial (`PE01`–`PE07`):** `PE01_viral_tweet_highlight`, `PE02_torn_ruled_note`, `PE03_sticky_postit_pop`, `PE04_polaroid_frame`, `PE05_red_ink_stamp`, `PE06_news_clipping`, `PE07_blueprint_sketch`
- **04. Data & Charts (`DC01`–`DC07`):** `DC01_split_flap_counter`, `DC02_bar_chart_rise`, `DC03_sparkline_growth`, `DC04_donut_progress`, `DC05_before_after_toggle`, `DC06_checklist_ticks`, `DC07_countdown_timer`
- **05. Social & Chat (`SC01`–`SC07`):** `SC01_whatsapp_chat_duo`, `SC02_ig_dm_notification`, `SC03_yt_subscribe_pill`, `SC04_ig_comment_pop`, `SC05_like_save_bar`, `SC06_search_autocomplete`, `SC07_story_poll_card`
- **06. Terminal & Code (`TC01`–`TC07`):** `TC01_mac_terminal_cmd`, `TC02_code_diff_card`, `TC03_json_spec_card`, `TC04_api_request_flow`, `TC05_keyboard_shortcut`, `TC06_error_to_fixed`, `TC07_file_tree_reveal`
- **07. Kinetic Text (`KT01`–`KT07`):** `KT01_kinetic_word_slam`, `KT02_highlighter_phrase`, `KT03_masked_slide_up`, `KT04_glitch_cyber_title`, `KT05_breaking_ticker`, `KT06_quote_callout`, `KT07_split_word_reveal`
- **08. Badges & CTAs (`BC01`–`BC07`):** `BC01_creator_lower_third`, `BC02_comment_cta_pill`, `BC03_chapter_marker_bar`, `BC04_handdrawn_arrow_callout`, `BC05_rec_camera_hud`, `BC06_verified_trust_seal`, `BC07_follow_end_card`
- **09. Minimal Apple & Notion Light (`ML01`–`ML07`):** `ML01_apple_bento_stat`, `ML02_notion_callout_box`, `ML03_ios_pill_toast`, `ML04_minimal_quote_serif`, `ML05_clean_roadmap_steps`, `ML06_spotlight_search_mac`, `ML07_glass_frost_badge`
- **10. Cinema Noir, Finance & Print (`CN01`–`CN07`):** `CN01_luxury_gold_title`, `CN02_stock_ticker_card`, `CN03_cinema_letterbox_quote`, `CN04_retro_receipt_slip`, `CN05_podcast_waveform_gold`, `CN06_vintage_ticket_stub`, `CN07_3d_clay_pill`
- **11. Sound Motion & Audio-Reactive (`SM01`–`SM07`):** `SM01_voice_reactive_wave`, `SM02_sfx_pop_sticker`, `SM03_music_now_playing`, `SM04_bass_drop_pulse_ring`, `SM05_typing_keystroke_sync`, `SM06_decibel_meter_bar`, `SM07_bgm_mood_banner`

## Workflow

1. **List Designs / SFX / BGM:**
   ```bash
   python ".agents/skills/creator_motion_70/scripts/render_motion.py" list
   python ".agents/skills/creator_motion_70/scripts/render_motion.py" sfx-list
   ```
2. **Write `beats.json`** inside **IG `4:5` Feed-Safe bounds (`y = 285–1635px`)**.
3. **Preview on Video Frames Before Full Render:**
   ```bash
   python ".agents/skills/creator_motion_70/scripts/render_motion.py" preview beats.json --video temp_captioned.mp4 --out-dir previews
   ```
4. **Render & Composite Final Reel (with Sound Motion):**
   ```bash
   python ".agents/skills/creator_motion_70/scripts/render_motion.py" build temp_captioned.mp4 beats.json Exports/final_complete_reel.mp4 --with-sfx --bgm clean_ugc_uplift_110bpm.wav --exit-sfx swish_fast.wav
   ```
   Verify `Exports/final_complete_reel.mp4` with `ffprobe` (`1080x1920`, `30 fps`, `yuv420p`, audio sync) and spot-check frames.
