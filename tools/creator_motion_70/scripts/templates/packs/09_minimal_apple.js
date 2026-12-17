/* Category 9: Minimal Apple & Notion Light UI (ML01 - ML07) */
(function () {
  const E = window.EngineCore;

  // ML01: Apple Bento Stat Tile
  E.register("ML01_apple_bento_stat", {
    meta: {
      category: "minimal_apple",
      name: "Apple Bento Stat",
      desc: "Clean white Apple Keynote Bento card with electric blue metric and soft hairline tiles.",
      defaultSize: [1080, 340],
      defaultY: 405,
      sfx: "ui_tone.wav"
    },
    defaults: {
      theme: "clean_apple",
      eyebrow: "PERFORMANCE",
      metric: "3.4x",
      title: "Faster Reel Production",
      sub: "Zero manual timeline dragging"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:1.5px solid ${th.borderSubtle};
        border-radius:30px;padding:26px 34px;color:${th.text};box-shadow:${th.shadow};
        display:flex;align-items:center;justify-content:space-between;gap:28px;
      `;
      card.innerHTML = `
        <div style="background:${th.surfaceAlt};border-radius:22px;padding:22px 32px;text-align:center;min-width:240px;">
          <div style="font-size:15px;font-weight:800;letter-spacing:0.12em;color:${th.textMuted};margin-bottom:4px;">${E.esc(p.eyebrow)}</div>
          <div id="abVal" class="outfit" style="font-size:64px;font-weight:900;color:${th.accent};line-height:1;">${E.esc(p.metric)}</div>
        </div>
        <div style="flex:1;">
          <div class="outfit" style="font-size:38px;font-weight:900;line-height:1.12;">${E.esc(p.title)}</div>
          <div style="height:2px;width:72px;background:${th.accent};margin:14px 0;border-radius:99px;"></div>
          <div class="pop-med" style="font-size:22px;color:${th.textMuted};">${E.esc(p.sub)}</div>
        </div>
      `;
      root.appendChild(card);
      const val = card.querySelector("#abVal");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 28, fromScale: 0.92, overshoot: 1.1 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const pIn = E.easeOutBack(E.prog(t, 0.16, 0.36), 1.4);
        val.style.transform = `scale(${(0.85 + 0.15 * pIn).toFixed(3)})`;
      };
    }
  });

  // ML02: Notion Callout Box
  E.register("ML02_notion_callout_box", {
    meta: {
      category: "minimal_apple",
      name: "Notion Callout Card",
      desc: "Minimal Notion-style off-white callout card with lightbulb icon and clean left accent.",
      defaultSize: [1080, 310],
      defaultY: 410,
      sfx: "pop_dry.wav"
    },
    defaults: {
      theme: "clean_apple",
      label: "KEY TAKEAWAY",
      title: "Hamesha pehle audio clean karo, phir visual cards lagao.",
      accentBg: "#EFF6FF"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:#F8FAFC;border:1.5px solid #E2E8F0;border-left:8px solid ${th.accent};
        border-radius:20px;padding:24px 30px;color:#0F172A;box-shadow:${th.shadow};
        display:flex;align-items:flex-start;gap:20px;
      `;
      card.innerHTML = `
        <div style="width:54px;height:54px;border-radius:14px;background:${E.hexAlpha(th.accent, 0.12)};
             display:flex;align-items:center;justify-content:center;flex-shrink:0;">
          ${E.icon("bulb", th.accent, 28)}
        </div>
        <div style="flex:1;">
          <div style="font-size:15px;font-weight:800;letter-spacing:0.1em;color:${th.accent};margin-bottom:6px;">${E.esc(p.label)}</div>
          <div class="pop-bold" style="font-size:29px;line-height:1.28;">${E.esc(p.title)}</div>
        </div>
      `;
      root.appendChild(card);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 24, fromScale: 0.94, overshoot: 1.0 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
      };
    }
  });

  // ML03: iOS Dynamic Pill Toast
  E.register("ML03_ios_pill_toast", {
    meta: {
      category: "minimal_apple",
      name: "iOS Dynamic Pill Toast",
      desc: "Minimal Apple pill expanding smoothly from a small dot into a sleek status toast.",
      defaultSize: [1080, 220],
      defaultY: 315,
      sfx: "ping_notify.wav"
    },
    defaults: {
      theme: "clean_apple",
      title: "4K Color Profile Locked",
      badge: "REC.709"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const pill = document.createElement("div");
      pill.style.cssText = `
        background:${th.surface};border:1.5px solid ${th.border};border-radius:999px;
        padding:16px 28px;color:${th.text};box-shadow:${th.shadow};
        display:inline-flex;align-items:center;gap:16px;overflow:hidden;white-space:nowrap;
      `;
      pill.innerHTML = `
        <div style="width:38px;height:38px;border-radius:50%;background:${th.accent};display:flex;align-items:center;justify-content:center;flex-shrink:0;">
          ${E.icon("check", th.accentText, 22)}
        </div>
        <span class="outfit" style="font-size:26px;font-weight:800;">${E.esc(p.title)}</span>
        <span style="background:${th.surfaceAlt};color:${th.accent};padding:6px 14px;border-radius:999px;font-size:16px;font-weight:800;">${E.esc(p.badge)}</span>
      `;
      root.appendChild(pill);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -30, fromScale: 0.72, overshoot: 1.3 });
        const expand = E.easeOutExpo(E.prog(t, 0.05, 0.35));
        pill.style.transform = `${m.transform} scaleX(${(0.55 + 0.45 * expand).toFixed(3)})`;
        pill.style.opacity = m.op;
      };
    }
  });

  // ML04: Minimal Serif Quote
  E.register("ML04_minimal_quote_serif", {
    meta: {
      category: "minimal_apple",
      name: "Minimal Serif Quote",
      desc: "Clean white magazine editorial quote with RozhaOne serif typography and fine accent line.",
      defaultSize: [1080, 350],
      defaultY: 405,
      sfx: "paper_flick.wav"
    },
    defaults: {
      theme: "clean_apple",
      quote: "Simple design beats noisy clutter every time.",
      author: "EDITORIAL PRINCIPLE"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:#FFFFFF;border:1px solid #E2E8F0;border-radius:24px;
        padding:30px 42px;color:#0F172A;box-shadow:${th.shadow};text-align:center;
      `;
      card.innerHTML = `
        <div class="rozha" style="font-size:44px;line-height:1.2;color:#0F172A;">“${E.esc(p.quote)}”</div>
        <div id="mqRule" style="height:3px;width:0px;background:${th.accent};margin:16px auto 12px;border-radius:99px;"></div>
        <div class="mono" style="font-size:16px;font-weight:800;letter-spacing:0.16em;color:${th.textMuted};">${E.esc(p.author)}</div>
      `;
      root.appendChild(card);
      const rule = card.querySelector("#mqRule");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 26, fromScale: 0.94, overshoot: 1.0 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        rule.style.width = `${(E.easeOutExpo(E.prog(t, 0.22, 0.45)) * 120).toFixed(1)}px`;
      };
    }
  });

  // ML05: Clean Horizontal Roadmap Steps
  E.register("ML05_clean_roadmap_steps", {
    meta: {
      category: "minimal_apple",
      name: "Minimal Step Timeline",
      desc: "Horizontal 3-step Apple/Linear progress stepper filling cleanly from left to right.",
      defaultSize: [1080, 300],
      defaultY: 410,
      sfx: "ui_chime_rise.wav"
    },
    defaults: {
      theme: "clean_apple",
      title: "WORKFLOW STAGES",
      steps: ["Script", "Captions", "Motion"]
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:1.5px solid ${th.borderSubtle};border-radius:26px;
        padding:24px 36px;color:${th.text};box-shadow:${th.shadow};
      `;
      const steps = (p.steps || ["Step 1", "Step 2", "Step 3"]).slice(0, 3);
      card.innerHTML = `
        <div style="font-size:15px;font-weight:800;letter-spacing:0.12em;color:${th.textMuted};margin-bottom:20px;">${E.esc(p.title)}</div>
        <div style="position:relative;display:flex;align-items:flex-start;justify-content:space-between;">
          <div style="position:absolute;left:60px;right:60px;top:22px;height:6px;background:${th.surfaceAlt};border-radius:99px;">
            <div id="rmFill" style="height:100%;width:0%;background:${th.accent};border-radius:99px;"></div>
          </div>
          ${steps.map((s, i) => `
            <div style="display:flex;flex-direction:column;align-items:center;gap:10px;position:relative;z-index:2;width:140px;">
              <div class="rmDot" style="width:46px;height:46px;border-radius:50%;background:${th.surface};border:4px solid ${th.borderSubtle};
                   display:flex;align-items:center;justify-content:center;font-weight:900;font-size:20px;">0${i + 1}</div>
              <span class="outfit" style="font-size:22px;font-weight:800;">${E.esc(s)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const fill = card.querySelector("#rmFill"), dots = card.querySelectorAll(".rmDot");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 28, fromScale: 0.92 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const fp = E.easeOutCubic(E.prog(t, 0.22, 0.95));
        fill.style.width = `${(fp * 100).toFixed(1)}%`;
        dots.forEach((d, i) => {
          const hit = fp >= i * 0.45;
          d.style.borderColor = hit ? th.accent : th.borderSubtle;
          d.style.background = hit ? th.accent : th.surface;
          d.style.color = hit ? th.accentText : th.textMuted;
        });
      };
    }
  });

  // ML06: Spotlight Search Mac Light
  E.register("ML06_spotlight_search_mac", {
    meta: {
      category: "minimal_apple",
      name: "Mac Spotlight Bar",
      desc: "Crisp macOS Spotlight light search bar typing an action with Command shortcut pill.",
      defaultSize: [1080, 250],
      defaultY: 405,
      sfx: "keyboard_type.wav"
    },
    defaults: {
      theme: "clean_apple",
      query: "Apply Clean Apple Theme...",
      shortcut: "⌘ SPACE"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const bar = document.createElement("div");
      bar.style.cssText = `
        width:920px;background:rgba(255,255,255,0.96);border:1.5px solid rgba(15,23,42,0.12);
        border-radius:24px;padding:20px 28px;color:#0F172A;box-shadow:${th.shadow};
        display:flex;align-items:center;gap:18px;
      `;
      bar.innerHTML = `
        ${E.icon("search", th.accent, 34)}
        <div class="outfit" style="font-size:30px;font-weight:700;flex:1;">
          <span id="msTxt"></span><span id="msCur" style="display:inline-block;width:3px;height:30px;background:${th.accent};vertical-align:-5px;margin-left:3px;"></span>
        </div>
        <div class="mono" style="background:#F1F5F9;border:1px solid #CBD5E1;color:#475569;padding:8px 16px;border-radius:12px;font-size:18px;font-weight:800;">
          ${E.esc(p.shortcut)}
        </div>
      `;
      root.appendChild(bar);
      const txt = bar.querySelector("#msTxt"), cur = bar.querySelector("#msCur");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 26, fromScale: 0.94, overshoot: 1.1 });
        bar.style.transform = m.transform;
        bar.style.opacity = m.op;
        txt.textContent = E.typeSlice(p.query, E.prog(t, 0.14, 0.9));
        cur.style.opacity = E.blink(t, 2.2) ? "1" : "0";
      };
    }
  });

  // ML07: Soft Pastel Glass Frost Badge
  E.register("ML07_glass_frost_badge", {
    meta: {
      category: "minimal_apple",
      name: "Soft Pastel Frost Card",
      desc: "Airy white frosted card with soft pastel gradient rim and smooth floating pulse.",
      defaultSize: [1080, 310],
      defaultY: 405,
      sfx: "magic_sparkle.wav"
    },
    defaults: {
      theme: "lavender_soft",
      tag: "PRO DESIGN",
      title: "Zero Neon. Ultra Clean.",
      sub: "Works great for lifestyle, tech & finance"
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const outer = document.createElement("div");
      outer.style.cssText = `
        width:900px;padding:4px;border-radius:28px;
        background:linear-gradient(125deg, ${th.accent}, ${th.secondary}, #38BDF8);
        box-shadow:${th.shadow};
      `;
      outer.innerHTML = `
        <div style="background:rgba(255,255,255,0.94);border-radius:24px;padding:24px 32px;color:#0F172A;display:flex;align-items:center;justify-content:space-between;gap:20px;">
          <div>
            <span style="display:inline-block;background:${E.hexAlpha(th.accent, 0.12)};color:${th.accent};padding:5px 14px;border-radius:999px;font-size:15px;font-weight:900;margin-bottom:8px;">
              ${E.esc(p.tag)}
            </span>
            <div class="outfit" style="font-size:38px;font-weight:900;line-height:1.1;">${E.esc(p.title)}</div>
            <div class="pop-med" style="font-size:21px;color:#475569;margin-top:4px;">${E.esc(p.sub)}</div>
          </div>
          <div style="width:74px;height:74px;border-radius:22px;background:linear-gradient(135deg,${th.accent},${th.secondary});
               display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            ${E.icon("spark", "#FFF", 36)}
          </div>
        </div>
      `;
      root.appendChild(outer);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 30, fromScale: 0.9 });
        outer.style.transform = m.transform;
        outer.style.opacity = m.op;
      };
    }
  });
})();
