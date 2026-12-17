/* Category 2: AI & Tech UI (AI01 - AI07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // AI01: Prompt Window
  E.register("AI01_prompt_window", {
    meta: {
      category: "dark_glass_ai",
      name: "AI Prompt Window",
      desc: "Modern AI prompt window with typing animation and clickable Generate button.",
      defaultSize: [1080, 360],
      defaultY: 410,
      sfx: "keyboard_type.wav"
    },
    defaults: {
      theme: "clean_apple",
      model: "CLAUDE + ANTIGRAVITY",
      prompt: "Is raw video ko viral reel bana do...",
      btnText: "GENERATE"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:940px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 28px;color:${th.text};box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <div style="display:flex;align-items:center;gap:10px;font-size:17px;font-weight:800;letter-spacing:0.08em;color:${th.accent};">
            ${E.icon("spark", th.accent, 22)} <span>${E.esc(p.model)}</span>
          </div>
          <div style="display:flex;align-items:center;gap:8px;font-size:15px;color:${th.textMuted};font-weight:700;">
            <span style="width:9px;height:9px;border-radius:50%;background:#22C55E;display:inline-block;"></span> READY
          </div>
        </div>
        <div style="background:${th.surfaceAlt};border:1.5px solid ${th.borderSubtle};border-radius:18px;
             padding:18px 22px;display:flex;align-items:center;justify-content:space-between;gap:18px;">
          <div class="pop-med" style="font-size:27px;line-height:1.25;color:${th.text};flex:1;">
            <span id="aiTyped"></span><span id="aiCur" style="display:inline-block;width:3px;height:28px;background:${th.accent};vertical-align:-4px;margin-left:3px;"></span>
          </div>
          <div id="aiBtn" style="background:${th.accent};color:${th.accentText};padding:12px 22px;border-radius:14px;
               font-size:18px;font-weight:900;display:flex;align-items:center;gap:8px;flex-shrink:0;">
            ${E.icon("bolt", th.accentText, 18)} <span>${E.esc(p.btnText)}</span>
          </div>
        </div>
      `;
      root.appendChild(card);
      const typed = card.querySelector("#aiTyped"), cur = card.querySelector("#aiCur"), btn = card.querySelector("#aiBtn");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const tp = E.prog(t, 0.20, Math.min(1.4, dur * 0.55));
        typed.textContent = E.typeSlice(p.prompt, tp);
        cur.style.opacity = E.blink(t, 2.2) ? "1" : "0";
        const clickT = Math.min(1.85, dur * 0.65);
        const press = t >= clickT && t <= clickT + 0.16 ? 0.92 : 1.0;
        btn.style.transform = `scale(${press})`;
        btn.style.boxShadow = t >= clickT ? `0 6px 20px ${E.hexAlpha(th.accent, 0.45)}` : "none";
      };
    }
  });

  // AI02: Model Switch Pill
  E.register("AI02_model_switch_pill", {
    meta: {
      category: "dark_glass_ai",
      name: "AI Model Switch",
      desc: "Floating toggle pill flipping ON mid-beat with crisp theme glow.",
      defaultSize: [1080, 300],
      defaultY: 410,
      sfx: "click_mech.wav",
      sfxCues: [
        { offset: 0.0, file: "swish_fast.wav", gain_db: -12 },
        { offset: 0.75, file: "click_mech.wav", gain_db: -7 }
      ]
    },
    defaults: {
      theme: "mint_ugc",
      eyebrow: "AUTO MODE",
      title: "Claude + FFmpeg Engine",
      offText: "MANUAL",
      onText: "ACTIVE",
      switchAt: 0.75
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.borderSubtle};
        border-radius:999px;padding:20px 30px;color:${th.text};
        display:flex;align-items:center;justify-content:space-between;gap:24px;box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:18px;">
          <div id="swIcon" style="width:66px;height:66px;border-radius:50%;background:${th.surfaceAlt};
               display:flex;align-items:center;justify-content:center;border:2px solid ${th.borderSubtle};">
            ${E.icon("cpu", th.accent, 32)}
          </div>
          <div>
            <div style="font-size:15px;font-weight:800;letter-spacing:0.1em;color:${th.textMuted};">${E.esc(p.eyebrow)}</div>
            <div class="pop-black" style="font-size:32px;">${E.esc(p.title)}</div>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:14px;">
          <span id="swLabel" style="font-size:18px;font-weight:900;letter-spacing:0.06em;color:${th.textMuted};">${E.esc(p.offText)}</span>
          <div id="swTrack" style="width:104px;height:54px;border-radius:999px;background:${th.surfaceAlt};border:2px solid ${th.borderSubtle};padding:5px;position:relative;">
            <div id="swKnob" style="width:40px;height:40px;border-radius:50%;background:#FFF;box-shadow:0 2px 8px rgba(0,0,0,0.2);"></div>
          </div>
        </div>
      `;
      root.appendChild(card);
      const track = card.querySelector("#swTrack"), knob = card.querySelector("#swKnob"), lbl = card.querySelector("#swLabel"), ico = card.querySelector("#swIcon");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const flipAt = Math.min(Number(p.switchAt ?? 0.75), dur * 0.55);
        const sP = E.easeOutBack(E.prog(t, flipAt, 0.28), 1.4);
        knob.style.transform = `translateX(${(sP * 50).toFixed(1)}px)`;
        const isOn = sP > 0.5;
        track.style.background = isOn ? th.accent : th.surfaceAlt;
        knob.style.background = isOn ? th.accentText : "#FFF";
        lbl.textContent = isOn ? p.onText : p.offText;
        lbl.style.color = isOn ? th.accent : th.textMuted;
        card.style.borderColor = isOn ? th.border : th.borderSubtle;
        ico.style.borderColor = isOn ? th.accent : th.borderSubtle;
      };
    }
  });

  // AI03: Audio EQ Voice Card
  E.register("AI03_audio_eq_voice", {
    meta: {
      category: "dark_glass_ai",
      name: "Voice AI Equalizer",
      desc: "Studio speech enhancement card with 18 live dancing frequency bars.",
      defaultSize: [1080, 320],
      defaultY: 410,
      sfx: "ui_scifi_beep.wav"
    },
    defaults: {
      theme: "luxury_noir",
      title: "RNNoise Voice Polish",
      sub: "Studio Crisp • -14 LUFS",
      status: "DENOISING"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      const bars = Array.from({ length: 18 }, (_, i) =>
        `<div class="eqb" data-i="${i}" style="flex:1;height:14px;border-radius:99px;background:${i % 3 === 0 ? th.accent : th.secondary};"></div>`
      ).join("");
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
          <div style="display:flex;align-items:center;gap:14px;">
            <div style="width:52px;height:52px;border-radius:14px;background:${E.hexAlpha(th.accent, 0.16)};
                 border:1.5px solid ${th.accent};display:flex;align-items:center;justify-content:center;">
              ${E.icon("mic", th.accent, 28)}
            </div>
            <div>
              <div class="pop-black" style="font-size:30px;">${E.esc(p.title)}</div>
              <div style="font-size:18px;color:${th.textMuted};font-weight:700;">${E.esc(p.sub)}</div>
            </div>
          </div>
          <div style="background:${th.accent};color:${th.accentText};padding:7px 18px;border-radius:999px;font-size:16px;font-weight:900;">${E.esc(p.status)}</div>
        </div>
        <div style="height:78px;display:flex;align-items:center;gap:8px;padding:10px 14px;background:${th.surfaceAlt};border-radius:16px;">
          ${bars}
        </div>
      `;
      root.appendChild(card);
      const eqBars = card.querySelectorAll(".eqb");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const amp = 0.35 + lvl * 0.85;
        eqBars.forEach((b, i) => {
          const wave = 0.5 + 0.5 * Math.sin(t * 9.5 + i * 0.72) * Math.cos(t * 4.3 + i * 0.31);
          const h = 10 + wave * 52 * amp;
          b.style.height = `${Math.min(64, h).toFixed(1)}px`;
        });
      };
    }
  });

  // AI04: Pipeline Nodes
  E.register("AI04_pipeline_nodes", {
    meta: {
      category: "dark_glass_ai",
      name: "AI Workflow Nodes",
      desc: "3-step animated workflow node diagram with pulsing connection beam.",
      defaultSize: [1080, 320],
      defaultY: 410,
      sfx: "tech_data_stream.wav"
    },
    defaults: {
      theme: "lavender_soft",
      eyebrow: "2-STAGE PIPELINE",
      nodes: ["RAW VIDEO", "AI CAPTIONS", "FINAL REEL"]
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const card = document.createElement("div");
      card.style.cssText = `
        width:940px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 28px 26px;color:${th.text};box-shadow:${th.shadow};
      `;
      const nodes = (p.nodes || ["INPUT", "PROCESS", "OUTPUT"]).slice(0, 3);
      card.innerHTML = `
        <div style="font-size:16px;font-weight:800;letter-spacing:0.1em;color:${th.accent};margin-bottom:18px;display:flex;align-items:center;gap:8px;">
          ${E.icon("bolt", th.accent, 18)} <span>${E.esc(p.eyebrow)}</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;position:relative;gap:14px;">
          ${nodes.map((n, idx) => `
            <div class="pnode" style="flex:1;background:${th.surfaceAlt};border:2px solid ${th.borderSubtle};
                 border-radius:18px;padding:18px 14px;text-align:center;position:relative;z-index:2;">
              <div style="font-size:14px;font-weight:800;color:${th.textMuted};margin-bottom:4px;">0${idx + 1}</div>
              <div class="pop-black" style="font-size:23px;white-space:nowrap;">${E.esc(n)}</div>
            </div>
            ${idx < 2 ? `<div style="width:58px;height:6px;background:${th.borderSubtle};border-radius:99px;position:relative;overflow:hidden;flex-shrink:0;">
              <div class="pbeam" style="position:absolute;top:0;left:0;height:100%;width:0%;background:${th.accent};"></div>
            </div>` : ""}
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const nEls = card.querySelectorAll(".pnode"), bEls = card.querySelectorAll(".pbeam");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const activeIdx = Math.min(2, Math.floor(E.clamp(t - 0.2, 0, 1.5) / 0.45));
        nEls.forEach((el, i) => {
          const lit = t >= 0.15 + i * 0.42;
          el.style.borderColor = lit ? th.accent : th.borderSubtle;
          el.style.background = (i === activeIdx && t > 0.2) ? E.hexAlpha(th.accent, 0.15) : th.surfaceAlt;
        });
        bEls.forEach((b, i) => {
          const bp = E.easeOutCubic(E.prog(t, 0.30 + i * 0.45, 0.35));
          b.style.width = `${(bp * 100).toFixed(1)}%`;
        });
      };
    }
  });

  // AI05: Scan HUD Box
  E.register("AI05_scan_hud_box", {
    meta: {
      category: "dark_glass_ai",
      name: "Cyber Scan HUD",
      desc: "Corner-bracket HUD box with vertical laser scan sweep and metric readout.",
      defaultSize: [1080, 340],
      defaultY: 410,
      sfx: "laser_snap.wav"
    },
    defaults: {
      theme: "finance_pro",
      tag: "FACE & FRAME CHECK",
      title: "IG 4:5 SAFE ZONE LOCKED",
      metric: "100%"
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const box = document.createElement("div");
      box.style.cssText = `
        width:920px;background:${th.surface};border:1.5px solid ${th.border};
        border-radius:20px;padding:28px 34px;color:${th.text};position:relative;overflow:hidden;box-shadow:${th.shadow};
      `;
      const corner = (pos) => `<div style="position:absolute;${pos};width:26px;height:26px;border-color:${th.accent};border-style:solid;"></div>`;
      box.innerHTML = `
        ${corner("top:10px;left:10px;border-width:4px 0 0 4px;border-radius:6px 0 0 0")}
        ${corner("top:10px;right:10px;border-width:4px 4px 0 0;border-radius:0 6px 0 0")}
        ${corner("bottom:10px;left:10px;border-width:0 0 4px 4px;border-radius:0 0 0 6px")}
        ${corner("bottom:10px;right:10px;border-width:0 4px 4px 0;border-radius:0 0 6px 0")}
        <div id="laser" style="position:absolute;left:0;right:0;top:0;height:4px;background:${th.accent};
             box-shadow:0 0 18px ${th.accent};opacity:0.85;"></div>
        <div style="display:flex;align-items:center;justify-content:space-between;position:relative;">
          <div>
            <div class="mono" style="font-size:17px;color:${th.accent};letter-spacing:0.12em;margin-bottom:8px;">[ ${E.esc(p.tag)} ]</div>
            <div class="pop-black" style="font-size:38px;">${E.esc(p.title)}</div>
          </div>
          <div class="pop-black" style="font-size:54px;color:${th.accent};border:2px solid ${th.border};
               padding:10px 24px;border-radius:16px;background:${E.hexAlpha(th.accent, 0.1)};">${E.esc(p.metric)}</div>
        </div>
      `;
      root.appendChild(box);
      const laser = box.querySelector("#laser");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 26, fromScale: 0.92 });
        box.style.transform = m.transform;
        box.style.opacity = m.op;
        const yPct = 5 + 90 * (0.5 - 0.5 * Math.cos(t * 3.2));
        laser.style.top = `${yPct.toFixed(1)}%`;
      };
    }
  });

  // AI06: Tool Dock Bar
  E.register("AI06_tool_dock_bar", {
    meta: {
      category: "dark_glass_ai",
      name: "Tool Dock Bar",
      desc: "Frosted app dock highlighting creator tools sequentially in a wave.",
      defaultSize: [1080, 290],
      defaultY: 410,
      sfx: "ui_chime_rise.wav"
    },
    defaults: {
      theme: "clean_apple",
      label: "INSTALLED STACK",
      tools: ["Claude", "Gemini", "FFmpeg", "GSAP"]
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const dock = document.createElement("div");
      dock.style.cssText = `
        background:${th.surface};border:2px solid ${th.border};
        border-radius:28px;padding:18px 28px;color:${th.text};box-shadow:${th.shadow};
        display:inline-flex;flex-direction:column;align-items:center;gap:14px;min-width:780px;
      `;
      const tools = (p.tools || []).slice(0, 5);
      dock.innerHTML = `
        <div style="font-size:15px;font-weight:800;letter-spacing:0.12em;color:${th.textMuted};">${E.esc(p.label)}</div>
        <div style="display:flex;align-items:center;gap:16px;">
          ${tools.map((tool) => `
            <div class="dchip" style="background:${th.surfaceAlt};border:2px solid ${th.borderSubtle};
                 border-radius:18px;padding:14px 24px;display:flex;align-items:center;gap:10px;font-size:24px;font-weight:800;">
              <span class="ddot" style="width:10px;height:10px;border-radius:50%;background:${th.textMuted};"></span>
              <span>${E.esc(tool)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(dock);
      const chips = dock.querySelectorAll(".dchip"), dots = dock.querySelectorAll(".ddot");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.88 });
        dock.style.transform = m.transform;
        dock.style.opacity = m.op;
        const active = Math.floor(t / 0.55) % Math.max(1, chips.length);
        chips.forEach((c, i) => {
          const isHot = i === active && t > 0.25;
          c.style.transform = `translateY(${isHot ? -7 : 0}px) scale(${isHot ? 1.08 : 1})`;
          c.style.borderColor = isHot ? th.accent : th.borderSubtle;
          c.style.background = isHot ? E.hexAlpha(th.accent, 0.14) : th.surfaceAlt;
          dots[i].style.background = isHot ? th.accent : th.textMuted;
        });
      };
    }
  });

  // AI07: AI Thinking -> Done Card
  E.register("AI07_ai_thinking_card", {
    meta: {
      category: "dark_glass_ai",
      name: "AI Thinking To Done",
      desc: "Animated shimmer thinking state resolving cleanly into a verified done badge.",
      defaultSize: [1080, 320],
      defaultY: 410,
      sfx: "success_ding.wav",
      sfxCues: [
        { offset: 0.0, file: "ui_scifi_beep.wav", gain_db: -12 },
        { offset: 0.90, file: "success_ding.wav", gain_db: -8 }
      ]
    },
    defaults: {
      theme: "neon_cyber",
      thinkingText: "Analyzing speech + faces...",
      doneTitle: "Ready in 1.4 Seconds!",
      doneSub: "Zero manual keyframing needed",
      resolveAt: 0.9
    },
    render(root, p) {
      const th = E.theme(p, "neon_cyber");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.borderSubtle};
        border-radius:26px;padding:24px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div id="thinkRow" style="display:flex;align-items:center;justify-content:space-between;">
          <div style="display:flex;align-items:center;gap:14px;font-size:26px;font-weight:700;color:${th.textMuted};">
            <span id="spin" style="display:inline-flex;">${E.icon("spark", th.accent, 28)}</span>
            <span>${E.esc(p.thinkingText)}</span>
          </div>
          <div class="mono" style="font-size:18px;color:${th.accent};">AI...</div>
        </div>
        <div id="shimTrack" style="height:10px;background:${th.surfaceAlt};border-radius:99px;overflow:hidden;margin-top:16px;">
          <div id="shimBar" style="height:100%;width:0%;background:linear-gradient(90deg, ${th.accent}, ${th.secondary});border-radius:99px;"></div>
        </div>
        <div id="doneRow" style="display:none;align-items:center;justify-content:space-between;">
          <div style="display:flex;align-items:center;gap:16px;">
            <div style="width:58px;height:58px;border-radius:50%;background:${th.accent};display:flex;align-items:center;justify-content:center;">
              ${E.icon("check", th.accentText, 30)}
            </div>
            <div>
              <div class="pop-black" style="font-size:33px;">${E.esc(p.doneTitle)}</div>
              <div style="font-size:20px;color:${th.textMuted};font-weight:600;">${E.esc(p.doneSub)}</div>
            </div>
          </div>
          <span style="background:${E.hexAlpha(th.accent, 0.16)};border:2px solid ${th.accent};color:${th.accent};padding:8px 18px;border-radius:999px;font-size:17px;font-weight:900;">DONE</span>
        </div>
      `;
      root.appendChild(card);
      const tr = card.querySelector("#thinkRow"), st = card.querySelector("#shimTrack"), sb = card.querySelector("#shimBar"), dr = card.querySelector("#doneRow"), sp = card.querySelector("#spin");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const resT = Math.min(Number(p.resolveAt ?? 0.9), dur * 0.55);
        if (t < resT) {
          tr.style.display = "flex";
          st.style.display = "block";
          dr.style.display = "none";
          sb.style.width = `${(E.easeOutCubic(t / resT) * 100).toFixed(1)}%`;
          sp.style.transform = `rotate(${(t * 280).toFixed(0)}deg)`;
          card.style.borderColor = th.borderSubtle;
        } else {
          tr.style.display = "none";
          st.style.display = "none";
          dr.style.display = "flex";
          const dp = E.easeOutBack(E.prog(t, resT, 0.28), 1.6);
          dr.style.transform = `scale(${0.92 + 0.08 * dp})`;
          card.style.borderColor = th.border;
        }
      };
    }
  });
})();
