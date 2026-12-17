/* Category 8: Badges, Lower Thirds, Arrows & CTAs (BC01 - BC07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // BC01: Creator Lower Third
  E.register("BC01_creator_lower_third", {
    meta: {
      category: "badges_cta",
      name: "Creator Lower Third",
      desc: "Sleek creator nameplate with animated vertical accent bar wiping open horizontally.",
      defaultSize: [1080, 260],
      defaultY: 1180,
      sfx: "swish_fast.wav"
    },
    defaults: {
      theme: "clean_apple",
      name: "akshayjoshi",
      role: "AI Video Workflows & Motion",
      badge: "VERIFIED"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:860px;display:flex;align-items:stretch;gap:0;overflow:hidden;border-radius:20px;box-shadow:${th.shadow};`;
      wrap.innerHTML = `
        <div style="width:14px;background:${th.accent};flex-shrink:0;"></div>
        <div id="ltBody" style="flex:1;background:${th.surface};border:2px solid ${th.border};border-left:none;
             border-radius:0 20px 20px 0;padding:18px 28px;color:${th.text};display:flex;align-items:center;justify-content:space-between;">
          <div>
            <div class="pop-black" style="font-size:34px;line-height:1.1;">${E.esc(p.name)}</div>
            <div style="font-size:20px;color:${th.textMuted};font-weight:700;margin-top:4px;">${E.esc(p.role)}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;background:${E.hexAlpha(th.accent, 0.14)};
               border:2px solid ${th.accent};color:${th.accent};padding:8px 18px;border-radius:999px;font-size:17px;font-weight:900;">
            ${E.icon("verified", th.accent, 20)} <span>${E.esc(p.badge)}</span>
          </div>
        </div>
      `;
      root.appendChild(wrap);
      const body = wrap.querySelector("#ltBody");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 28, fromScale: 0.92 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const wipe = E.easeOutExpo(E.prog(t, 0.08, 0.42));
        body.style.clipPath = `inset(0 ${((1 - wipe) * 100).toFixed(1)}% 0 0)`;
      };
    }
  });

  // BC02: Comment CTA Pill
  E.register("BC02_comment_cta_pill", {
    meta: {
      category: "badges_cta",
      name: "Comment Keyword CTA",
      desc: "High-visibility retention CTA pill prompting viewers to comment a trigger word.",
      defaultSize: [1080, 270],
      defaultY: 1170,
      sfx: "notify_bell_bright.wav"
    },
    defaults: {
      theme: "sunset_pop",
      prefix: "COMMENT",
      keyword: '"SKILL"',
      sub: "Direct DM mein pura setup bhej dunga!"
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const pill = document.createElement("div");
      pill.style.cssText = `
        width:900px;background:${th.surface};border:4px solid ${th.accent};border-radius:999px;
        padding:18px 30px;color:${th.text};display:flex;align-items:center;justify-content:space-between;gap:20px;
        box-shadow:${th.shadow};
      `;
      pill.innerHTML = `
        <div style="display:flex;align-items:center;gap:18px;">
          <div id="ctaIco" style="width:64px;height:64px;border-radius:50%;background:${th.accent};
               display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            ${E.icon("comment", th.accentText, 30)}
          </div>
          <div>
            <div class="pop-black" style="font-size:32px;line-height:1.1;">
              <span>${E.esc(p.prefix)}</span> <span style="color:${th.accent};">${E.esc(p.keyword)}</span>
            </div>
            <div style="font-size:19px;color:${th.textMuted};font-weight:700;margin-top:3px;">${E.esc(p.sub)}</div>
          </div>
        </div>
        <div id="ctaArr">${E.icon("arrowRight", th.accent, 34)}</div>
      `;
      root.appendChild(pill);
      const ico = pill.querySelector("#ctaIco"), arr = pill.querySelector("#ctaArr");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 40, fromScale: 0.85, overshoot: 1.9 });
        pill.style.transform = m.transform;
        pill.style.opacity = m.op;
        const bounce = Math.abs(Math.sin(t * 5.2)) * 8;
        ico.style.transform = `scale(${(1 + 0.08 * Math.sin(t * 7)).toFixed(3)})`;
        arr.style.transform = `translateX(${bounce.toFixed(1)}px)`;
      };
    }
  });

  // BC03: Chapter Marker Bar
  E.register("BC03_chapter_marker_bar", {
    meta: {
      category: "badges_cta",
      name: "Chapter Progress Pill",
      desc: "Compact chapter marker bar showing part number and live beat duration fill.",
      defaultSize: [1080, 220],
      defaultY: 300,
      sfx: "pop_dry.wav"
    },
    defaults: {
      theme: "lavender_soft",
      part: "PART 02 / 05",
      title: "Stage 2 Motion Graphics Engine"
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const bar = document.createElement("div");
      bar.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:18px;overflow:hidden;color:${th.text};box-shadow:${th.shadow};
      `;
      bar.innerHTML = `
        <div style="padding:16px 24px;display:flex;align-items:center;justify-content:space-between;gap:16px;">
          <span class="mono" style="background:${th.accent};color:${th.accentText};padding:6px 16px;border-radius:999px;font-size:17px;font-weight:900;">${E.esc(p.part)}</span>
          <span class="pop-black" style="font-size:27px;flex:1;">${E.esc(p.title)}</span>
        </div>
        <div style="height:8px;background:${th.surfaceAlt};">
          <div id="chFill" style="height:100%;width:0%;background:${th.accent};"></div>
        </div>
      `;
      root.appendChild(bar);
      const fill = bar.querySelector("#chFill");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -28, fromScale: 0.94 });
        bar.style.transform = m.transform;
        bar.style.opacity = m.op;
        const fp = E.clamp(t / Math.max(0.4, dur - 0.2), 0, 1);
        fill.style.width = `${(fp * 100).toFixed(1)}%`;
      };
    }
  });

  // BC04: Handdrawn Arrow Callout
  E.register("BC04_handdrawn_arrow_callout", {
    meta: {
      category: "badges_cta",
      name: "Hand-Drawn Arrow Callout",
      desc: "Self-drawing curved SVG arrow pointing to subject with handwritten Kalam label.",
      defaultSize: [1080, 320],
      defaultY: 360,
      sfx: "swish_fast.wav"
    },
    defaults: {
      theme: "warm_editorial",
      label: "YAHAN DEKHO!",
      sub: "Zero overlap safe zone",
      direction: "down"
    },
    render(root, p) {
      const th = E.theme(p, "warm_editorial");
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:860px;display:flex;align-items:center;justify-content:center;gap:24px;`;
      const isUp = String(p.direction).toLowerCase() === "up";
      wrap.innerHTML = `
        <svg width="160" height="160" viewBox="0 0 160 160" style="transform:${isUp ? "scaleY(-1)" : "none"};filter:drop-shadow(0 6px 12px rgba(0,0,0,0.45));">
          <path id="arrShaft" d="M 24 22 Q 112 24, 118 134" fill="none" stroke="${th.accent}" stroke-width="9" stroke-linecap="round"
                stroke-dasharray="220" stroke-dashoffset="220"/>
          <path id="arrHead" d="M 92 110 L 118 140 L 142 108" fill="none" stroke="${th.accent}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"
                stroke-dasharray="90" stroke-dashoffset="90"/>
        </svg>
        <div style="background:${th.surface};border:3px solid ${th.accent};border-radius:20px;padding:18px 28px;
             box-shadow:${th.shadow};transform:rotate(-2deg);">
          <div class="kalam" style="font-size:44px;font-weight:700;color:${th.accent};line-height:1.05;">${E.esc(p.label)}</div>
          <div class="pop-bold" style="font-size:20px;color:${th.text};margin-top:4px;">${E.esc(p.sub)}</div>
        </div>
      `;
      root.appendChild(wrap);
      const shaft = wrap.querySelector("#arrShaft"), head = wrap.querySelector("#arrHead");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 22, fromScale: 0.88 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const p1 = E.easeOutCubic(E.prog(t, 0.14, 0.40));
        const p2 = E.easeOutCubic(E.prog(t, 0.44, 0.22));
        shaft.style.strokeDashoffset = (220 * (1 - p1)).toFixed(1);
        head.style.strokeDashoffset = (90 * (1 - p2)).toFixed(1);
      };
    }
  });

  // BC05: REC Camera Viewfinder HUD
  E.register("BC05_rec_camera_hud", {
    meta: {
      category: "badges_cta",
      name: "Camera Viewfinder HUD",
      desc: "Full-frame IG 4:5 safe cinema camera viewfinder with blinking REC dot and ticking timecode.",
      defaultSize: [1080, 1920],
      defaultY: 0,
      sfx: "camera_digital.wav"
    },
    defaults: {
      theme: "luxury_noir",
      recLabel: "REC",
      spec: "4K • 30FPS • BT.709"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const hud = document.createElement("div");
      hud.style.cssText = `
        position:absolute;left:42px;right:42px;top:300px;bottom:300px;pointer-events:none;
      `;
      const brk = (pos) => `<div style="position:absolute;${pos};width:68px;height:68px;border-color:${th.accent};border-style:solid;"></div>`;
      hud.innerHTML = `
        ${brk("top:0;left:0;border-width:8px 0 0 8px")}
        ${brk("top:0;right:0;border-width:8px 8px 0 0")}
        ${brk("bottom:0;left:0;border-width:0 0 8px 8px")}
        ${brk("bottom:0;right:0;border-width:0 8px 8px 0")}
        <div style="position:absolute;top:26px;left:32px;right:32px;display:flex;justify-content:space-between;align-items:center;">
          <div style="display:flex;align-items:center;gap:12px;background:rgba(0,0,0,0.78);padding:12px 24px;border-radius:999px;border:2px solid rgba(255,255,255,0.25);">
            <span id="recDot" style="width:18px;height:18px;border-radius:50%;background:#EF4444;"></span>
            <span class="mono" style="font-size:28px;font-weight:900;color:#FFF;">${E.esc(p.recLabel)}</span>
          </div>
          <div class="mono" style="background:rgba(0,0,0,0.78);color:${th.accent};padding:12px 24px;border-radius:999px;font-size:24px;font-weight:800;border:2px solid ${E.hexAlpha(th.accent, 0.5)};">
            ${E.esc(p.spec)}
          </div>
        </div>
        <div id="tcClock" class="mono" style="position:absolute;bottom:26px;right:32px;background:rgba(0,0,0,0.78);
             color:#FFF;padding:10px 22px;border-radius:12px;font-size:28px;font-weight:800;border:2px solid rgba(255,255,255,0.2);">00:00:00:00</div>
      `;
      root.appendChild(hud);
      const dot = hud.querySelector("#recDot"), tc = hud.querySelector("#tcClock");
      return (t, dur) => {
        const op = E.clamp(t / 0.25, 0, 1) * (t >= dur - 0.25 ? 1 - E.prog(t, dur - 0.25, 0.25) : 1);
        hud.style.opacity = op.toFixed(2);
        dot.style.opacity = E.blink(t, 1.5) ? "1" : "0.2";
        const frames = Math.floor(t * 30) % 30;
        const secs = Math.floor(t) % 60;
        const mins = Math.floor(t / 60) % 60;
        tc.textContent = `00:${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}:${String(frames).padStart(2, "0")}`;
      };
    }
  });

  // BC06: Verified Trust Seal
  E.register("BC06_verified_trust_seal", {
    meta: {
      category: "badges_cta",
      name: "Verified Trust Seal",
      desc: "Rotating sunburst seal badge paired with bold trust callout card and light sheen.",
      defaultSize: [1080, 300],
      defaultY: 405,
      sfx: "magic_sparkle.wav"
    },
    defaults: {
      theme: "mint_ugc",
      badge: "100%",
      title: "TESTED & VERIFIED",
      sub: "Works offline on Windows + Mac"
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const card = document.createElement("div");
      card.style.cssText = `
        width:880px;background:${th.surface};border:2.5px solid ${th.border};
        border-radius:26px;padding:20px 30px;color:${th.text};display:flex;align-items:center;gap:26px;
        position:relative;overflow:hidden;box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="position:relative;width:108px;height:108px;flex-shrink:0;display:flex;align-items:center;justify-content:center;">
          <svg id="sealRot" width="108" height="108" viewBox="0 0 100 100">
            <polygon points="50,2 60,18 78,10 80,28 98,32 90,48 98,66 80,70 78,88 60,82 50,98 40,82 22,88 20,70 2,66 10,48 2,32 20,28 22,10 40,18"
                     fill="${th.accent}" stroke="${th.text}" stroke-width="2.5"/>
          </svg>
          <span class="pop-black" style="position:absolute;font-size:26px;color:${th.accentText};">${E.esc(p.badge)}</span>
        </div>
        <div style="flex:1;">
          <div class="pop-black" style="font-size:38px;color:${th.accent};">${E.esc(p.title)}</div>
          <div class="pop-bold" style="font-size:22px;color:${th.textMuted};margin-top:4px;">${E.esc(p.sub)}</div>
        </div>
        <div id="sheen" style="position:absolute;top:-40%;left:-30%;width:90px;height:180%;background:linear-gradient(90deg,transparent,rgba(255,255,255,0.35),transparent);transform:rotate(22deg);"></div>
      `;
      root.appendChild(card);
      const seal = card.querySelector("#sealRot"), sheen = card.querySelector("#sheen");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.88 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        seal.style.transform = `rotate(${(t * 45).toFixed(1)}deg)`;
        const sp = (t % 1.8) / 1.8;
        sheen.style.left = `${(-30 + sp * 160).toFixed(1)}%`;
      };
    }
  });

  // BC07: Follow End Card
  E.register("BC07_follow_end_card", {
    meta: {
      category: "badges_cta",
      name: "Follow End Card",
      desc: "Compact closing retention card with @handle pill and animated follow prompt.",
      defaultSize: [1080, 340],
      defaultY: 400,
      sfx: "ui_start.wav"
    },
    defaults: {
      theme: "luxury_noir",
      eyebrow: "PART 2 COMING SOON",
      title: "FOLLOW KARO FOR MORE!",
      handle: "@akshayjooshii"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const card = document.createElement("div");
      card.style.cssText = `
        width:880px;background:${th.surface};border:3px solid ${th.accent};border-radius:28px;
        box-shadow:${th.shadow};padding:24px 32px;color:${th.text};text-align:center;
      `;
      card.innerHTML = `
        <div style="display:inline-block;background:${th.accent};color:${th.accentText};padding:6px 18px;border-radius:999px;font-size:17px;font-weight:900;margin-bottom:10px;">
          ${E.esc(p.eyebrow)}
        </div>
        <div class="pop-black" style="font-size:44px;line-height:1.08;margin-bottom:16px;">${E.esc(p.title)}</div>
        <div id="hPill" style="display:inline-flex;align-items:center;gap:12px;background:${th.surfaceAlt};border:2.5px solid ${th.accent};
             color:${th.accent};padding:10px 26px;border-radius:999px;font-size:26px;font-weight:900;">
          <span>${E.esc(p.handle)}</span>
          ${E.icon("arrowUpRight", th.accent, 26)}
        </div>
      `;
      root.appendChild(card);
      const hp = card.querySelector("#hPill");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 42, fromScale: 0.84, overshoot: 1.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const pulse = 1 + 0.05 * Math.sin(t * 7);
        hp.style.transform = `scale(${pulse.toFixed(3)})`;
      };
    }
  });
})();
