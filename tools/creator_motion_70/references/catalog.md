# Creator Motion 70 — Full Design & Props Reference

All 70 designs render at `1080px` stage width (`30 fps` default), embed local fonts from `Assets/Fonts/`, support `"theme"` overrides (`clean_apple`, `warm_editorial`, `luxury_noir`, `mint_ugc`, `finance_pro`, `sunset_pop`, `lavender_soft`, `neon_cyber`), and pair automatically with Mixkit SFX in `Assets/SFX/`.
All props are optional — omit any prop to keep its default.

## 01. Neo-Brutalist Comic Pop (`NB01`–`NB07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `NB01_comic_pop_hook` | Comic Pop Hook | `1080x380` `y=410` | `eyebrow`, `badge`, `title`, `tags[]`, `bg`, `secondary`, `icon` | `pop_crisp.wav` |
| `NB02_brutal_split_vs` | Brutal Split VS | `1080x340` `y=410` | `leftLabel`, `leftText`, `rightLabel`, `rightText`, `vsText`, `leftBg`, `rightBg`, `badgeBg` | `punch_hit.wav` |
| `NB03_sticker_stack_3` | Sticker Stack 3 | `1080x400` `y=400` | `items[{num, text, tag, bg, darkText}]` | `pop_dry.wav` |
| `NB04_brutal_alert_banner` | Brutal Alert Banner | `1080x320` `y=400` | `label`, `title`, `sub`, `accent`, `danger` | `error_short.wav` |
| `NB05_comic_speech_bubble` | Comic Speech Bubble | `1080x370` `y=400` | `speaker`, `quote`, `reaction`, `bg`, `accent` | `pop_bubble.wav` |
| `NB06_brutal_step_pill` | Brutal Step Card | `1080x310` `y=410` | `step`, `total`, `title`, `sub`, `progress`, `bg`, `accent` | `click_mech.wav` |
| `NB07_price_drop_slash` | Price Drop Slash | `1080x320` `y=410` | `eyebrow`, `oldPrice`, `newPrice`, `note`, `bg`, `accent` | `coin_win.wav` |

## 02. AI & Tech UI (`AI01`–`AI07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `AI01_prompt_window` | AI Prompt Window | `1080x360` `y=410` | `theme`, `model`, `prompt`, `btnText`, `accent` | `keyboard_type.wav` |
| `AI02_model_switch_pill` | AI Model Switch | `1080x300` `y=410` | `theme`, `eyebrow`, `title`, `offText`, `onText`, `switchAt`, `accent` | `click_mech.wav` |
| `AI03_audio_eq_voice` | Voice AI Equalizer | `1080x320` `y=410` | `theme`, `title`, `sub`, `status`, `accent` | `ui_scifi_beep.wav` |
| `AI04_pipeline_nodes` | AI Workflow Nodes | `1080x320` `y=410` | `theme`, `eyebrow`, `nodes[3]`, `accent` | `tech_data_stream.wav` |
| `AI05_scan_hud_box` | Cyber Scan HUD | `1080x340` `y=410` | `theme`, `tag`, `title`, `metric`, `accent` | `laser_snap.wav` |
| `AI06_tool_dock_bar` | Tool Dock Bar | `1080x290` `y=410` | `theme`, `label`, `tools[]`, `accent` | `ui_chime_rise.wav` |
| `AI07_ai_thinking_card` | AI Thinking To Done | `1080x320` `y=410` | `theme`, `thinkingText`, `doneTitle`, `doneSub`, `resolveAt`, `accent` | `success_ding.wav` |

## 03. Paper, Editorial & Scrapbook (`PE01`–`PE07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `PE01_viral_tweet_highlight` | Viral Tweet Highlighter | `1080x380` `y=405` | `author`, `handle`, `prefix`, `highlight`, `suffix`, `accent` | `pop_crisp.wav` |
| `PE02_torn_ruled_note` | Torn Ruled Note | `1080x410` `y=400` | `eyebrow`, `badge`, `h1`, `h2`, `sub`, `accent` | `paper_flick.wav` |
| `PE03_sticky_postit_pop` | Sticky Post-It Note | `1080x360` `y=405` | `tag`, `note`, `author`, `bg`, `pinColor` | `pop_dry.wav` |
| `PE04_polaroid_frame` | Polaroid Flash Cutout | `1080x410` `y=400` | `headline`, `stat`, `caption`, `accent` | `camera_shutter.wav` |
| `PE05_red_ink_stamp` | Red Ink Stamp | `1080x350` `y=405` | `title`, `sub`, `stamp`, `stampColor`, `stampAt` | `sub_impact.wav` |
| `PE06_news_clipping` | News Article Clipping | `1080x360` `y=405` | `masthead`, `headline`, `stat`, `accent` | `paper_flip.wav` |
| `PE07_blueprint_sketch` | Blueprint Schematic | `1080x340` `y=405` | `code`, `title`, `dim`, `accent` | `ui_tone.wav` |

## 04. Data, Counters & Comparisons (`DC01`–`DC07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `DC01_split_flap_counter` | Split-Flap Counter | `1080x350` `y=405` | `theme`, `tape`, `label`, `from`, `to`, `suffix`, `digits`, `accent` | `click_mech.wav` |
| `DC02_bar_chart_rise` | Bar Chart Rise | `1080x390` `y=400` | `theme`, `title`, `bars[{label, val, peak}]`, `accent` | `ui_chime_rise.wav` |
| `DC03_sparkline_growth` | Sparkline Growth Curve | `1080x350` `y=405` | `theme`, `label`, `metric`, `sub`, `accent` | `riser_short_hit.wav` |
| `DC04_donut_progress` | Donut Progress Gauge | `1080x340` `y=405` | `theme`, `percent`, `title`, `sub`, `accent` | `achievement_bell.wav` |
| `DC05_before_after_toggle` | Before After Comparison | `1080x340` `y=405` | `theme`, `eyebrow`, `beforeLabel`, `beforeSub`, `afterLabel`, `afterSub`, `accent` | `swish_fast.wav` |
| `DC06_checklist_ticks` | Animated Checklist | `1080x380` `y=400` | `theme`, `title`, `items[3]`, `accent` | `success_ding.wav` |
| `DC07_countdown_timer` | Countdown Timer Bar | `1080x290` `y=405` | `theme`, `label`, `startSec`, `endSec`, `accent` | `timer_beeps.wav` |

## 05. Social, Chat & Notifications (`SC01`–`SC07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `SC01_whatsapp_chat_duo` | WhatsApp Chat Duo | `1080x340` `y=405` | `theme`, `inText`, `outText`, `time`, `accent` | `notify_message.wav` |
| `SC02_ig_dm_notification` | IG DM Notification | `1080x260` `y=315` | `theme`, `app`, `sender`, `message`, `time`, `accent` | `notify_double_ping.wav` |
| `SC03_yt_subscribe_pill` | Subscribe & Bell Click | `1080x290` `y=1180` | `theme`, `channel`, `subs`, `beforeBtn`, `afterBtn`, `accent` | `click_mouse.wav` |
| `SC04_ig_comment_pop` | IG Comment Card | `1080x310` `y=410` | `theme`, `user`, `comment`, `likes`, `accent` | `pop_crisp.wav` |
| `SC05_like_save_bar` | Engagement Metric Bar | `1080x270` `y=410` | `theme`, `likes`, `comments`, `shares`, `saves`, `accent` | `coin_unlock.wav` |
| `SC06_search_autocomplete` | Search Bar Autocomplete | `1080x380` `y=400` | `theme`, `query`, `suggestions[2]`, `accent` | `keyboard_typing.wav` |
| `SC07_story_poll_card` | IG Story Poll Sticker | `1080x360` `y=405` | `theme`, `question`, `optA`, `pctA`, `optB`, `pctB`, `accent` | `pop_bubble.wav` |

## 06. Terminal, Code & Dev HUD (`TC01`–`TC07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `TC01_mac_terminal_cmd` | macOS Terminal CLI | `1080x370` `y=405` | `theme`, `title`, `cmd`, `out1`, `out2`, `accent` | `typewriter_typing.wav` |
| `TC02_code_diff_card` | Code Diff Highlight | `1080x320` `y=405` | `theme`, `file`, `oldLine`, `newLine`, `accent` | `ui_tone.wav` |
| `TC03_json_spec_card` | JSON Config Spotlight | `1080x360` `y=405` | `theme`, `title`, `lines[{k, v}]`, `accent` | `click_mech.wav` |
| `TC04_api_request_flow` | API Request Flow | `1080x290` `y=410` | `theme`, `method`, `endpoint`, `status`, `latency`, `accent` | `ping_notify.wav` |
| `TC05_keyboard_shortcut` | 3D Keycap Shortcut | `1080x310` `y=410` | `theme`, `keys[]`, `caption`, `accent` | `click_mech.wav` |
| `TC06_error_to_fixed` | Error To Fixed Flip | `1080x300` `y=410` | `theme`, `errTitle`, `errSub`, `okTitle`, `okSub`, `flipAt`, `accent` | `success_chime.wav` |
| `TC07_file_tree_reveal` | Project Tree Reveal | `1080x370` `y=405` | `theme`, `rootName`, `entries[{name, note, active}]`, `accent` | `pop_dry.wav` |

## 07. Kinetic Typography & Hooks (`KT01`–`KT07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `KT01_kinetic_word_slam` | Kinetic Word Slam | `1080x320` `y=390` | `theme`, `eyebrow`, `word`, `accent` | `impact_big.wav` |
| `KT02_highlighter_phrase` | Highlighter Phrase | `1080x310` `y=395` | `theme`, `lead`, `punch`, `accent` | `swish_fast.wav` |
| `KT03_masked_slide_up` | Masked Slide-Up Reveal | `1080x300` `y=390` | `theme`, `line1`, `line2`, `accent` | `whoosh_cinematic.wav` |
| `KT04_glitch_cyber_title` | Cyber Glitch Title | `1080x300` `y=395` | `theme`, `sub`, `title`, `accent` | `glitch_snap.wav` |
| `KT05_breaking_ticker` | Breaking News Ticker | `1080x230` `y=1210` | `theme`, `tag`, `headline`, `accent` | `ui_scifi_beep.wav` |
| `KT06_quote_callout` | Giant Quote Callout | `1080x350` `y=405` | `theme`, `quote`, `author`, `accent` | `pop_crisp.wav` |
| `KT07_split_word_reveal` | Split Word Collision | `1080x290` `y=405` | `theme`, `left`, `right`, `sub`, `accent` | `swoosh_whip.wav` |

## 08. Badges, Lower Thirds & CTAs (`BC01`–`BC07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `BC01_creator_lower_third` | Creator Lower Third | `1080x260` `y=1180` | `theme`, `name`, `role`, `badge`, `accent` | `swish_fast.wav` |
| `BC02_comment_cta_pill` | Comment Keyword CTA | `1080x270` `y=1170` | `theme`, `prefix`, `keyword`, `sub`, `accent` | `notify_bell_bright.wav` |
| `BC03_chapter_marker_bar` | Chapter Progress Pill | `1080x220` `y=300` | `theme`, `part`, `title`, `accent` | `pop_dry.wav` |
| `BC04_handdrawn_arrow_callout` | Hand-Drawn Arrow Callout | `1080x320` `y=360` | `theme`, `label`, `sub`, `direction` (`up`/`down`), `accent` | `swish_fast.wav` |
| `BC05_rec_camera_hud` | Camera Viewfinder HUD | `1080x1920` `y=0` | `theme`, `recLabel`, `spec`, `accent` | `camera_digital.wav` |
| `BC06_verified_trust_seal` | Verified Trust Seal | `1080x300` `y=405` | `theme`, `badge`, `title`, `sub`, `accent` | `magic_sparkle.wav` |
| `BC07_follow_end_card` | Follow End Card | `1080x340` `y=400` | `theme`, `eyebrow`, `title`, `handle`, `accent` | `ui_start.wav` |

## 09. Minimal Apple & Notion Light UI (`ML01`–`ML07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `ML01_apple_bento_stat` | Apple Bento Stat | `1080x340` `y=405` | `theme`, `eyebrow`, `metric`, `title`, `sub`, `accent` | `ui_tone.wav` |
| `ML02_notion_callout_box` | Notion Callout Card | `1080x310` `y=410` | `theme`, `label`, `title`, `accent` | `pop_dry.wav` |
| `ML03_ios_pill_toast` | iOS Dynamic Pill Toast | `1080x220` `y=315` | `theme`, `title`, `badge`, `accent` | `ping_notify.wav` |
| `ML04_minimal_quote_serif` | Minimal Serif Quote | `1080x350` `y=405` | `theme`, `quote`, `author`, `accent` | `paper_flick.wav` |
| `ML05_clean_roadmap_steps` | Minimal Step Timeline | `1080x300` `y=410` | `theme`, `title`, `steps[3]`, `accent` | `ui_chime_rise.wav` |
| `ML06_spotlight_search_mac` | Mac Spotlight Bar | `1080x250` `y=405` | `theme`, `query`, `shortcut`, `accent` | `keyboard_type.wav` |
| `ML07_glass_frost_badge` | Soft Pastel Frost Card | `1080x310` `y=405` | `theme`, `tag`, `title`, `sub`, `accent`, `secondary` | `magic_sparkle.wav` |

## 10. Cinema Noir, Finance & Retro Print (`CN01`–`CN07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `CN01_luxury_gold_title` | Luxury Gold Title | `1080x320` `y=405` | `theme`, `eyebrow`, `title`, `sub`, `accent` | `whoosh_cinematic.wav` |
| `CN02_stock_ticker_card` | Finance Ticker Card | `1080x320` `y=405` | `theme`, `symbol`, `price`, `change`, `up` (`true`/`false`) | `coin_win.wav` |
| `CN03_cinema_letterbox_quote` | Cinema Noir Quote | `1080x320` `y=1140` | `quote`, `tag` | `sub_impact.wav` |
| `CN04_retro_receipt_slip` | Thermal Paper Receipt | `1080x400` `y=400` | `store`, `items[{name, price}]`, `total` | `paper_flip.wav` |
| `CN05_podcast_waveform_gold` | Podcast Gold Waveform | `1080x320` `y=1140` | `show`, `quote` | `ui_chime_rise.wav` |
| `CN06_vintage_ticket_stub` | Vintage Ticket Stub | `1080x310` `y=405` | `pass`, `title`, `serial` | `paper_flick.wav` |
| `CN07_3d_clay_pill` | 3D Pastel Clay Card | `1080x320` `y=405` | `badge`, `title`, `sub` | `pop_bubble.wav` |

## 11. Sound Motion & Audio-Reactive (`SM01`–`SM07`)
| ID | Name | Size / Default Y | Props | Default SFX |
|---|---|---|---|---|
| `SM01_voice_reactive_wave` | Voice Reactive Spectrum | `1080x290` `y=1160` | `theme`, `label`, `title`, `accent`, `secondary` | `ui_start.wav` |
| `SM02_sfx_pop_sticker` | SFX Impact Burst | `1080x340` `y=400` | `theme`, `word`, `sub`, `accent`, `secondary` | `punch_hit.wav` + `magic_sparkle.wav` |
| `SM03_music_now_playing` | Now Playing Vinyl | `1080x290` `y=1170` | `theme`, `label`, `track`, `artist`, `accent` | `ui_chime_rise.wav` |
| `SM04_bass_drop_pulse_ring` | Bass Pulse Hook | `1080x320` `y=395` | `theme`, `eyebrow`, `word`, `accent` | `sub_impact.wav` |
| `SM05_typing_keystroke_sync` | Keystroke Rhythm Card | `1080x300` `y=405` | `theme`, `tag`, `text`, `badge`, `accent` | `pop_dry.wav` + `keyboard_typing.wav` |
| `SM06_decibel_meter_bar` | Studio dB VU Meter | `1080x270` `y=1180` | `theme`, `label`, `targetDb`, `accent` | `ui_tone.wav` |
| `SM07_bgm_mood_banner` | Sound On Hook Pill | `1080x230` `y=315` | `theme`, `title`, `badge`, `accent` | `notify_bell_bright.wav` |
