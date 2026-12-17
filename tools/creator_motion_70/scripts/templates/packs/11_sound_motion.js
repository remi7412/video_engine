/* Category 11: Sound Motion & Audio-Reactive Presets (SM01 - SM07) */
(function () {
  const E = window.EngineCore;

  // SM01: Voice-Reactive Spectrum Pill (24 symmetric bars pulsing live to speaker audioLevel)
  E.register("SM01_voice_reactive_wave", {
    meta: {
      category: "sound_motion",
      name: "Voice Reactive Spectrum",
      desc: "24-bar symmetric voice spectrum reacting live to actual video audio energy.",
      defaultSize: [1080, 290],
      defaultY: 1160,
      sfx: "ui_start.wav"
    },
    defaults: {
      theme: "clean_apple",
      label: "VOICE SYNC",
      title: "Live Audio-Reactive Wave"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};border-radius:26px;
        padding:20px 30px;color:${th.text};box-shadow:${th.shadow};
        display:flex;align-items:center;justify-content:space-between;gap:24px;
      `;
      const bars = Array.from({ length: 24 }, (_, i) => {
        const dist = Math.abs(i - 11.5) / 11.5;
        return `<div class="smBar" data-dist="${dist.toFixed(2)}" style="flex:1;height:14px;border-radius:99px;background:${i % 2 === 0 ? th.accent : th.secondary};"></div>`;
      }).join("");
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:14px;min-width:300px;">
          <div id="smMic" style="width:56px;height:56px;border-radius:16px;background:${th.accent};
               display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            ${E.icon("mic", th.accentText, 28)}
          </div>
          <div>
            <div style="font-size:15px;font-weight:800;letter-spacing:0.1em;color:${th.accent};">${E.esc(p.label)}</div>
            <div class="pop-black" style="font-size:26px;line-height:1.15;">${E.esc(p.title)}</div>
          </div>
        </div>
        <div style="flex:1;height:78px;display:flex;align-items:center;gap:6px;padding:10px 14px;background:${th.surfaceAlt};border-radius:18px;">
          ${bars}
        </div>
      `;
      root.appendChild(card);
      const bEls = card.querySelectorAll(".smBar"), mic = card.querySelector("#smMic");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const amp = 0.22 + lvl * 0.95;
        mic.style.transform = `scale(${(1 + lvl * 0.14).toFixed(3)})`;
        bEls.forEach((b, i) => {
          const dist = Number(b.dataset.dist);
          const centerEnv = 1 - dist * 0.55;
          const ripple = 0.55 + 0.45 * Math.sin(t * 14 + i * 0.85);
          const h = 10 + 56 * amp * centerEnv * ripple;
          b.style.height = `${Math.min(62, h).toFixed(1)}px`;
        });
      };
    }
  });

  // SM02: SFX Sound Impact Pop Sticker (Comic/Studio impact word + shockwave rings + impact SFX)
  E.register("SM02_sfx_pop_sticker", {
    meta: {
      category: "sound_motion",
      name: "SFX Impact Burst",
      desc: "High-impact sound-paired word burst with expanding shockwave rings.",
      defaultSize: [1080, 340],
      defaultY: 400,
      sfx: "impact_big.wav",
      sfxCues: [
        { offset: 0.0, file: "punch_hit.wav", gain_db: -8 },
        { offset: 0.12, file: "magic_sparkle.wav", gain_db: -11 }
      ]
    },
    defaults: {
      theme: "sunset_pop",
      word: "BOOM!",
      sub: "SOUND IMPACT SYNC"
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const stage = document.createElement("div");
      stage.style.cssText = `width:880px;height:280px;position:relative;display:flex;align-items:center;justify-content:center;`;
      stage.innerHTML = `
        <div id="r1" style="position:absolute;width:220px;height:220px;border-radius:50%;border:6px solid ${th.accent};opacity:0;"></div>
        <div id="r2" style="position:absolute;width:220px;height:220px;border-radius:50%;border:4px solid ${th.secondary};opacity:0;"></div>
        <div id="popBox" style="background:${th.accent};color:${th.accentText};border:5px solid #000;box-shadow:10px 10px 0 #000;
             border-radius:26px;padding:20px 54px;text-align:center;position:relative;">
          <div class="anton" style="font-size:84px;line-height:0.98;letter-spacing:0.03em;">${E.esc(p.word)}</div>
          <div class="mono" style="font-size:17px;font-weight:900;letter-spacing:0.14em;margin-top:6px;">${E.esc(p.sub)}</div>
        </div>
      `;
      root.appendChild(stage);
      const r1 = stage.querySelector("#r1"), r2 = stage.querySelector("#r2"), box = stage.querySelector("#popBox");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 16, fromScale: 0.5, overshoot: 2.3, inDur: 0.25 });
        const pulse = 1 + lvl * 0.06;
        box.style.transform = `${m.transform} scale(${pulse.toFixed(3)})`;
        box.style.opacity = m.op;
        const p1 = E.prog(t, 0.04, 0.65);
        const p2 = E.prog(t, 0.16, 0.65);
        r1.style.transform = `scale(${(0.7 + p1 * 2.4).toFixed(2)})`;
        r1.style.opacity = p1 > 0 && p1 < 1 ? (1 - p1).toFixed(2) : "0";
        r2.style.transform = `scale(${(0.7 + p2 * 2.1).toFixed(2)})`;
        r2.style.opacity = p2 > 0 && p2 < 1 ? (1 - p2).toFixed(2) : "0";
      };
    }
  });

  // SM03: Music "Now Playing" Vinyl Card (Spinning vinyl disc + audio-reactive equalizer)
  E.register("SM03_music_now_playing", {
    meta: {
      category: "sound_motion",
      name: "Now Playing Vinyl",
      desc: "Spinning vinyl disc & live reacting EQ bar showing background music or audio clip.",
      defaultSize: [1080, 290],
      defaultY: 1170,
      sfx: "ui_chime_rise.wav"
    },
    defaults: {
      theme: "luxury_noir",
      label: "NOW PLAYING",
      track: "Dark Tech Pulse — 120 BPM",
      artist: "Auto-Ducked Creator BGM"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};border-radius:999px;
        padding:16px 30px;color:${th.text};box-shadow:${th.shadow};
        display:flex;align-items:center;justify-content:space-between;gap:22px;
      `;
      const eq = Array.from({ length: 8 }, () => `<div class="npEq" style="width:9px;height:14px;border-radius:99px;background:${th.accent};"></div>`).join("");
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:20px;">
          <div id="vinyl" style="width:82px;height:82px;border-radius:50%;
               background:radial-gradient(circle, ${th.accent} 0 12px, #111 13px 22px, #27272A 23px 24px, #111 25px 34px, #27272A 35px 36px, #09090B 37px);
               border:3px solid ${th.accent};display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            <div style="width:12px;height:12px;border-radius:50%;background:${th.surface};"></div>
          </div>
          <div>
            <div class="mono" style="font-size:14px;font-weight:800;letter-spacing:0.12em;color:${th.accent};margin-bottom:4px;">${E.esc(p.label)}</div>
            <div class="pop-black" style="font-size:27px;line-height:1.15;">${E.esc(p.track)}</div>
            <div style="font-size:17px;color:${th.textMuted};font-weight:600;margin-top:2px;">${E.esc(p.artist)}</div>
          </div>
        </div>
        <div style="height:56px;display:flex;align-items:flex-end;gap:6px;padding:0 8px;">${eq}</div>
      `;
      root.appendChild(card);
      const disc = card.querySelector("#vinyl"), bars = card.querySelectorAll(".npEq");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        disc.style.transform = `rotate(${(t * 145).toFixed(1)}deg)`;
        const amp = 0.35 + lvl * 0.85;
        bars.forEach((b, i) => {
          const w = 0.5 + 0.5 * Math.sin(t * 11 + i * 0.9);
          b.style.height = `${Math.min(52, 10 + w * 40 * amp).toFixed(1)}px`;
        });
      };
    }
  });

  // SM04: Bass Drop Pulse Ring (Audio-reactive pulsing energy rings around punch word)
  E.register("SM04_bass_drop_pulse_ring", {
    meta: {
      category: "sound_motion",
      name: "Bass Pulse Hook",
      desc: "Audio-reactive glowing rings pulsing around a central punch hook word.",
      defaultSize: [1080, 320],
      defaultY: 395,
      sfx: "sub_impact.wav"
    },
    defaults: {
      theme: "neon_cyber",
      eyebrow: "LISTEN CAREFULLY",
      word: "GAME OVER"
    },
    render(root, p) {
      const th = E.theme(p, "neon_cyber");
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:920px;height:260px;position:relative;display:flex;align-items:center;justify-content:center;`;
      wrap.innerHTML = `
        <div id="pGlow" style="position:absolute;width:620px;height:150px;border-radius:999px;
             background:${E.hexAlpha(th.accent, 0.22)};border:3px solid ${th.accent};filter:blur(1px);"></div>
        <div style="position:relative;background:${th.surface};border:3px solid ${th.accent};border-radius:999px;
             padding:22px 58px;text-align:center;box-shadow:${th.shadow};">
          <div class="mono" style="font-size:16px;font-weight:800;letter-spacing:0.16em;color:${th.accent};margin-bottom:4px;">${E.esc(p.eyebrow)}</div>
          <div class="anton" style="font-size:74px;line-height:0.98;color:${th.text};letter-spacing:0.03em;">${E.esc(p.word)}</div>
        </div>
      `;
      root.appendChild(wrap);
      const glow = wrap.querySelector("#pGlow");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 22, fromScale: 0.85, overshoot: 1.8 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const scX = 1.0 + lvl * 0.16;
        const scY = 1.0 + lvl * 0.28;
        glow.style.transform = `scale(${scX.toFixed(3)}, ${scY.toFixed(3)})`;
        glow.style.opacity = (0.35 + lvl * 0.65).toFixed(2);
      };
    }
  });

  // SM05: Keystroke Sound-Synced Typing Card (Paired typing audio + animated keystroke rhythm)
  E.register("SM05_typing_keystroke_sync", {
    meta: {
      category: "sound_motion",
      name: "Keystroke Rhythm Card",
      desc: "Clean typing card synced with mechanical keyboard typing sound cues.",
      defaultSize: [1080, 300],
      defaultY: 405,
      sfx: "keyboard_typing.wav",
      sfxCues: [
        { offset: 0.0, file: "pop_dry.wav", gain_db: -11 },
        { offset: 0.15, file: "keyboard_typing.wav", gain_db: -9 }
      ]
    },
    defaults: {
      theme: "warm_editorial",
      tag: "TYPING PROMPT",
      text: "56 cards nahi, ab 77 sound-motion designs!",
      badge: "SYNCED"
    },
    render(root, p) {
      const th = E.theme(p, "warm_editorial");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};border-radius:24px;
        padding:22px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
          <span class="mono" style="font-size:16px;font-weight:900;color:${th.accent};letter-spacing:0.1em;">⌨ ${E.esc(p.tag)}</span>
          <span style="background:${th.accent};color:${th.accentText};padding:5px 14px;border-radius:999px;font-size:15px;font-weight:900;">${E.esc(p.badge)}</span>
        </div>
        <div class="mono" style="font-size:28px;font-weight:800;line-height:1.3;background:${th.surfaceAlt};padding:16px 22px;border-radius:16px;">
          <span id="ktStr"></span><span id="ktCur" style="display:inline-block;width:12px;height:28px;background:${th.accent};vertical-align:-4px;margin-left:4px;"></span>
        </div>
      `;
      root.appendChild(card);
      const str = card.querySelector("#ktStr"), cur = card.querySelector("#ktCur");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 28, fromScale: 0.92 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        str.textContent = E.typeSlice(p.text, E.prog(t, 0.15, Math.min(1.30, dur * 0.50)));
        cur.style.opacity = E.blink(t, 2.5) ? "1" : "0";
      };
    }
  });

  // SM06: Pro Studio Decibel / VU Meter (16 segmented LEDs reacting dynamically to audioLevel)
  E.register("SM06_decibel_meter_bar", {
    meta: {
      category: "sound_motion",
      name: "Studio dB VU Meter",
      desc: "16-segment studio LED audio level meter reacting live to speaker voice loudness.",
      defaultSize: [1080, 270],
      defaultY: 1180,
      sfx: "ui_tone.wav"
    },
    defaults: {
      theme: "finance_pro",
      label: "STUDIO AUDIO LEVEL",
      targetDb: "-14 LUFS"
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};border-radius:24px;
        padding:20px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      const segs = Array.from({ length: 16 }, (_, i) => {
        const col = i >= 13 ? "#EF4444" : (i >= 10 ? "#F59E0B" : "#22C55E");
        return `<div class="vuSeg" data-col="${col}" style="flex:1;height:42px;border-radius:8px;background:rgba(255,255,255,0.08);"></div>`;
      }).join("");
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <span class="mono" style="font-size:18px;font-weight:900;letter-spacing:0.1em;color:${th.accent};">${E.esc(p.label)}</span>
          <span class="mono" style="background:${th.surfaceAlt};padding:5px 16px;border-radius:999px;font-size:17px;font-weight:800;">${E.esc(p.targetDb)}</span>
        </div>
        <div style="display:flex;gap:10px;padding:12px 16px;background:rgba(0,0,0,0.35);border-radius:16px;">
          ${segs}
        </div>
      `;
      root.appendChild(card);
      const segEls = card.querySelectorAll(".vuSeg");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 30, fromScale: 0.92 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const litCount = Math.max(2, Math.round(lvl * segEls.length));
        segEls.forEach((s, i) => {
          s.style.background = i < litCount ? s.dataset.col : "rgba(255,255,255,0.08)";
          s.style.boxShadow = i < litCount ? `0 0 12px ${E.hexAlpha(s.dataset.col, 0.55)}` : "none";
        });
      };
    }
  });

  // SM07: Sound On / Audio Mood Banner (Silent-scroll hook with animated speaker waves)
  E.register("SM07_bgm_mood_banner", {
    meta: {
      category: "sound_motion",
      name: "Sound On Hook Pill",
      desc: "Floating Sound On pill with animated speaker waves to hook silent-scrolling viewers.",
      defaultSize: [1080, 230],
      defaultY: 315,
      sfx: "notify_bell_bright.wav"
    },
    defaults: {
      theme: "mint_ugc",
      title: "SOUND ON FOR FULL VIBE",
      badge: "AUDIO SYNCED"
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const pill = document.createElement("div");
      pill.style.cssText = `
        background:${th.surface};border:2.5px solid ${th.accent};border-radius:999px;
        padding:16px 30px;color:${th.text};box-shadow:${th.shadow};
        display:inline-flex;align-items:center;gap:18px;
      `;
      pill.innerHTML = `
        <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="${th.accent}" stroke-width="2.4" stroke-linecap="round">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" fill="${th.accent}"/>
          <path id="w1" d="M15.5 8.5a5 5 0 0 1 0 7"/>
          <path id="w2" d="M19 5a9.5 9.5 0 0 1 0 14"/>
        </svg>
        <span class="pop-black" style="font-size:25px;">${E.esc(p.title)}</span>
        <span style="background:${th.accent};color:${th.accentText};padding:6px 16px;border-radius:999px;font-size:15px;font-weight:900;">${E.esc(p.badge)}</span>
      `;
      root.appendChild(pill);
      const w1 = pill.querySelector("#w1"), w2 = pill.querySelector("#w2");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: -28, fromScale: 0.9 });
        pill.style.transform = m.transform;
        pill.style.opacity = m.op;
        const p1 = 0.35 + 0.65 * Math.abs(Math.sin(t * 7));
        const p2 = 0.20 + 0.80 * Math.abs(Math.sin(t * 7 - 0.8)) * (0.5 + lvl * 0.5);
        w1.style.opacity = p1.toFixed(2);
        w2.style.opacity = p2.toFixed(2);
      };
    }
  });
})();
