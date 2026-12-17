/* Category 4: Data, Counters & Comparisons (DC01 - DC07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // DC01: Split-Flap Counter + Neon/Accent Tape
  E.register("DC01_split_flap_counter", {
    meta: {
      category: "data_charts",
      name: "Split-Flap Counter",
      desc: "Mechanical flip-board tiles rolling numbers live with a tilted accent tape badge.",
      defaultSize: [1080, 350],
      defaultY: 405,
      sfx: "click_mech.wav"
    },
    defaults: {
      theme: "luxury_noir",
      tape: "LIVE METRIC",
      label: "TOTAL REELS GENERATED",
      from: 0,
      to: 1480,
      suffix: "+",
      digits: 4
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const wrap = document.createElement("div");
      wrap.style.cssText = `
        width:900px;background:${th.surface};border:2.5px solid ${th.border};border-radius:26px;
        padding:30px 32px 26px;color:${th.text};position:relative;box-shadow:${th.shadow};
      `;
      const dCount = Math.max(2, Math.min(6, Number(p.digits ?? String(p.to).length)));
      const tileBg = th.isDark ? "#18181B" : "#0F172A";
      const tilesHtml = Array.from({ length: dCount }, (_, i) => `
        <div class="flap-tile" style="width:82px;height:106px;background:${tileBg};border:2.5px solid #3F3F46;
             border-radius:14px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;">
          <span class="archivo fdigit" style="font-size:60px;color:${i === dCount - 1 ? th.accent : "#FFF"};">0</span>
          <div style="position:absolute;left:0;right:0;top:50%;height:3px;background:#000;opacity:0.78;"></div>
        </div>
      `).join("");
      wrap.innerHTML = `
        <div style="position:absolute;top:-18px;left:34px;transform:rotate(-3deg);background:${th.accent};
             color:${th.accentText};padding:7px 22px;border:3px solid #000;border-radius:8px;font-size:18px;font-weight:900;box-shadow:4px 4px 0 #000;">
          ${E.esc(p.tape)}
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:20px;margin-top:6px;">
          <div>
            <div style="font-size:18px;font-weight:800;letter-spacing:0.08em;color:${th.textMuted};margin-bottom:6px;">${E.esc(p.label)}</div>
            <div class="pop-black" style="font-size:28px;color:${th.accent};">REAL-TIME COUNT</div>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            ${tilesHtml}
            <span class="archivo" style="font-size:50px;color:${th.accent};margin-left:4px;">${E.esc(p.suffix || "")}</span>
          </div>
        </div>
      `;
      root.appendChild(wrap);
      const digitEls = wrap.querySelectorAll(".fdigit");
      const fromV = Number(p.from ?? 0), toV = Number(p.to ?? 100);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.88 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const cp = E.easeOutExpo(E.prog(t, 0.16, Math.min(1.5, dur * 0.6)));
        const cur = Math.round(E.lerp(fromV, toV, cp));
        const str = String(cur).padStart(dCount, "0").slice(-dCount);
        digitEls.forEach((el, idx) => { el.textContent = str[idx]; });
      };
    }
  });

  // DC02: Bar Chart Rise
  E.register("DC02_bar_chart_rise", {
    meta: {
      category: "data_charts",
      name: "Bar Chart Rise",
      desc: "Analytics bar chart with 4 staggered rising bars and peak bar highlight.",
      defaultSize: [1080, 390],
      defaultY: 400,
      sfx: "ui_chime_rise.wav"
    },
    defaults: {
      theme: "clean_apple",
      title: "RETENTION BOOST",
      bars: [
        { label: "RAW", val: 28 },
        { label: "CUTS", val: 52 },
        { label: "CAPTIONS", val: 74 },
        { label: "MOTION", val: 96, peak: true }
      ]
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 32px 24px;color:${th.text};box-shadow:${th.shadow};
      `;
      const bars = (p.bars || []).slice(0, 5);
      const mutedBar = th.isDark ? "#334155" : "#CBD5E1";
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <span class="pop-black" style="font-size:28px;">${E.esc(p.title)}</span>
          <span style="background:${E.hexAlpha(th.accent, 0.15)};border:1.5px solid ${th.accent};color:${th.accent};
                padding:5px 14px;border-radius:999px;font-size:16px;font-weight:800;">ANALYTICS</span>
        </div>
        <div style="height:190px;display:flex;align-items:flex-end;gap:24px;padding:12px 16px 0;background:${th.surfaceAlt};border-radius:18px;">
          ${bars.map((b) => `
            <div style="flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:8px;">
              <span class="bval pop-black" style="font-size:20px;color:${b.peak ? th.accent : th.textMuted};">0%</span>
              <div class="bfill" style="width:100%;height:0px;background:${b.peak ? th.accent : mutedBar};border-radius:12px 12px 4px 4px;"></div>
              <span style="font-size:16px;font-weight:800;color:${th.textMuted};padding-bottom:8px;">${E.esc(b.label)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const fills = card.querySelectorAll(".bfill"), vals = card.querySelectorAll(".bval");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        bars.forEach((b, i) => {
          const bp = E.easeOutBack(E.prog(t, 0.2 + i * 0.12, 0.45), 1.2);
          const maxH = 112 * (E.clamp(b.val, 5, 100) / 100);
          fills[i].style.height = `${Math.max(6, maxH * bp).toFixed(1)}px`;
          vals[i].textContent = `${Math.round(b.val * E.clamp(bp, 0, 1))}%`;
        });
      };
    }
  });

  // DC03: Sparkline Growth
  E.register("DC03_sparkline_growth", {
    meta: {
      category: "data_charts",
      name: "Sparkline Growth Curve",
      desc: "Smooth SVG trend line drawing left-to-right with trailing glow dot and growth badge.",
      defaultSize: [1080, 350],
      defaultY: 405,
      sfx: "riser_short_hit.wav"
    },
    defaults: {
      theme: "finance_pro",
      label: "REACH MULTIPLIER",
      metric: "+340%",
      sub: "Hook + Stage 2 Graphics"
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const uid = "spg_" + Math.random().toString(36).slice(2, 7);
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:24px 32px;color:${th.text};box-shadow:${th.shadow};
        display:flex;align-items:center;justify-content:space-between;gap:24px;
      `;
      card.innerHTML = `
        <div style="flex:1;">
          <div style="font-size:17px;font-weight:800;letter-spacing:0.1em;color:${th.textMuted};margin-bottom:6px;">${E.esc(p.label)}</div>
          <div class="pop-black" style="font-size:64px;line-height:1;color:${th.accent};">${E.esc(p.metric)}</div>
          <div class="pop-bold" style="font-size:21px;color:${th.textMuted};margin-top:8px;">${E.esc(p.sub)}</div>
        </div>
        <svg width="420" height="170" viewBox="0 0 420 170" style="flex-shrink:0;">
          <defs>
            <linearGradient id="${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${th.accent}" stop-opacity="0.35"/>
              <stop offset="100%" stop-color="${th.accent}" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <path id="spArea" d="M12 148 Q80 142 135 110 T250 75 T398 18 L398 158 L12 158 Z" fill="url(#${uid})" opacity="0"/>
          <path id="spLine" d="M12 148 Q80 142 135 110 T250 75 T398 18" fill="none" stroke="${th.accent}" stroke-width="7" stroke-linecap="round"/>
          <circle id="spDot" cx="398" cy="18" r="10" fill="#FFF" stroke="${th.accent}" stroke-width="5" opacity="0"/>
        </svg>
      `;
      root.appendChild(card);
      const line = card.querySelector("#spLine"), area = card.querySelector("#spArea"), dot = card.querySelector("#spDot");
      const totalLen = 460;
      line.style.strokeDasharray = totalLen;
      line.style.strokeDashoffset = totalLen;
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const lp = E.easeOutCubic(E.prog(t, 0.2, 0.8));
        line.style.strokeDashoffset = (totalLen * (1 - lp)).toFixed(1);
        area.style.opacity = lp.toFixed(2);
        const dp = E.easeOutBack(E.prog(t, 0.88, 0.25), 2.0);
        dot.style.opacity = E.clamp(dp * 2, 0, 1);
        dot.setAttribute("r", (6 + 5 * dp).toFixed(1));
      };
    }
  });

  // DC04: Donut Progress Gauge
  E.register("DC04_donut_progress", {
    meta: {
      category: "data_charts",
      name: "Donut Progress Gauge",
      desc: "Circular radial progress ring sweeping smoothly to target percent with giant readout.",
      defaultSize: [1080, 340],
      defaultY: 405,
      sfx: "achievement_bell.wav"
    },
    defaults: {
      theme: "mint_ugc",
      percent: 96,
      title: "AUDIO + FACE SYNC",
      sub: "Whisper Word-Level Precision"
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 34px;color:${th.text};box-shadow:${th.shadow};
        display:flex;align-items:center;gap:34px;
      `;
      const R = 74, C = 2 * Math.PI * R;
      card.innerHTML = `
        <div style="position:relative;width:184px;height:184px;flex-shrink:0;display:flex;align-items:center;justify-content:center;">
          <svg width="184" height="184" viewBox="0 0 184 184" style="transform:rotate(-90deg);">
            <circle cx="92" cy="92" r="${R}" fill="none" stroke="${th.surfaceAlt}" stroke-width="18"/>
            <circle id="ring" cx="92" cy="92" r="${R}" fill="none" stroke="${th.accent}" stroke-width="18"
                    stroke-linecap="round" stroke-dasharray="${C.toFixed(1)}" stroke-dashoffset="${C.toFixed(1)}"/>
          </svg>
          <div id="pctTxt" class="pop-black" style="position:absolute;font-size:44px;color:${th.accent};">0%</div>
        </div>
        <div style="flex:1;">
          <div style="font-size:17px;font-weight:800;letter-spacing:0.1em;color:${th.accent};margin-bottom:6px;">ACCURACY SCORE</div>
          <div class="pop-black" style="font-size:38px;line-height:1.1;">${E.esc(p.title)}</div>
          <div class="pop-bold" style="font-size:22px;color:${th.textMuted};margin-top:8px;">${E.esc(p.sub)}</div>
        </div>
      `;
      root.appendChild(card);
      const ring = card.querySelector("#ring"), txt = card.querySelector("#pctTxt");
      const target = E.clamp(Number(p.percent ?? 95), 0, 100);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const rp = E.easeOutCubic(E.prog(t, 0.20, 0.85));
        const cur = target * rp;
        ring.style.strokeDashoffset = (C * (1 - cur / 100)).toFixed(1);
        txt.textContent = `${Math.round(cur)}%`;
      };
    }
  });

  // DC05: Before / After Toggle Card
  E.register("DC05_before_after_toggle", {
    meta: {
      category: "data_charts",
      name: "Before After Comparison",
      desc: "Split before-vs-after comparison card flipping cleanly to AFTER state.",
      defaultSize: [1080, 340],
      defaultY: 405,
      sfx: "swish_fast.wav"
    },
    defaults: {
      theme: "sunset_pop",
      eyebrow: "PRO TRANSFORMATION",
      beforeLabel: "RAW FOOTAGE",
      beforeSub: "Boring • Dead Air",
      afterLabel: "FINAL REEL",
      afterSub: "Crisp • Studio Motion"
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 28px;color:${th.text};box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="font-size:16px;font-weight:800;letter-spacing:0.1em;color:${th.accent};margin-bottom:14px;">${E.esc(p.eyebrow)}</div>
        <div style="display:flex;gap:18px;">
          <div id="baBefore" style="flex:1;background:${th.surfaceAlt};border:2px solid ${th.borderSubtle};border-radius:18px;padding:18px 22px;">
            <div style="font-size:16px;font-weight:800;color:${th.textMuted};margin-bottom:6px;">BEFORE</div>
            <div class="pop-black" style="font-size:30px;">${E.esc(p.beforeLabel)}</div>
            <div style="font-size:19px;color:${th.textMuted};margin-top:4px;">${E.esc(p.beforeSub)}</div>
          </div>
          <div id="baAfter" style="flex:1;background:${th.surfaceAlt};border:2px solid ${th.borderSubtle};border-radius:18px;padding:18px 22px;">
            <div style="font-size:16px;font-weight:800;color:${th.accent};margin-bottom:6px;">AFTER</div>
            <div class="pop-black" style="font-size:30px;">${E.esc(p.afterLabel)}</div>
            <div style="font-size:19px;color:${th.text};margin-top:4px;">${E.esc(p.afterSub)}</div>
          </div>
        </div>
      `;
      root.appendChild(card);
      const bEl = card.querySelector("#baBefore"), aEl = card.querySelector("#baAfter");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const flipAt = Math.min(0.85, dur * 0.45);
        const ap = E.easeOutCubic(E.prog(t, flipAt, 0.35));
        bEl.style.opacity = (1 - ap * 0.45).toFixed(2);
        aEl.style.borderColor = ap > 0.3 ? th.accent : th.borderSubtle;
        aEl.style.background = E.hexAlpha(th.accent, 0.05 + ap * 0.14);
        aEl.style.transform = `scale(${(1 + ap * 0.04).toFixed(3)})`;
      };
    }
  });

  // DC06: Checklist Ticks
  E.register("DC06_checklist_ticks", {
    meta: {
      category: "data_charts",
      name: "Animated Checklist",
      desc: "3-row sleek checklist where checkmarks tick off sequentially.",
      defaultSize: [1080, 380],
      defaultY: 400,
      sfx: "success_ding.wav"
    },
    defaults: {
      theme: "warm_editorial",
      title: "REEL CHECKLIST",
      items: ["Silences Trimmed (0 Drift)", "IG 4:5 Safe Framing", "60+ Studio SFX Ready"]
    },
    render(root, p) {
      const th = E.theme(p, "warm_editorial");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      const items = (p.items || []).slice(0, 3);
      card.innerHTML = `
        <div style="font-size:16px;font-weight:800;letter-spacing:0.1em;color:${th.accent};margin-bottom:14px;">${E.esc(p.title)}</div>
        <div style="display:flex;flex-direction:column;gap:12px;">
          ${items.map((txt) => `
            <div class="ckrow" style="display:flex;align-items:center;gap:16px;background:${th.surfaceAlt};
                 border:1.5px solid ${th.borderSubtle};border-radius:16px;padding:14px 20px;">
              <div class="ckbox" style="width:38px;height:38px;border-radius:10px;border:2.5px solid ${th.textMuted};
                   display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <polyline class="ckpath" points="4 12 10 18 20 6" stroke="${th.accentText}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"
                            stroke-dasharray="30" stroke-dashoffset="30"/>
                </svg>
              </div>
              <span class="pop-bold" style="font-size:27px;">${E.esc(txt)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const boxes = card.querySelectorAll(".ckbox"), paths = card.querySelectorAll(".ckpath"), rows = card.querySelectorAll(".ckrow");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        items.forEach((_, i) => {
          const cp = E.easeOutCubic(E.prog(t, 0.25 + i * 0.35, 0.26));
          paths[i].style.strokeDashoffset = (30 * (1 - cp)).toFixed(1);
          const done = cp > 0.1;
          boxes[i].style.background = done ? th.accent : "transparent";
          boxes[i].style.borderColor = done ? th.accent : th.textMuted;
          rows[i].style.borderColor = done ? th.accent : th.borderSubtle;
        });
      };
    }
  });

  // DC07: Countdown Timer Bar
  E.register("DC07_countdown_timer", {
    meta: {
      category: "data_charts",
      name: "Countdown Timer Bar",
      desc: "Digital countdown card with live ticking timer and shrinking progress bar.",
      defaultSize: [1080, 290],
      defaultY: 405,
      sfx: "timer_beeps.wav"
    },
    defaults: {
      theme: "neon_cyber",
      label: "RENDERING COMPLETE IN",
      startSec: 5,
      endSec: 0
    },
    render(root, p) {
      const th = E.theme(p, "neon_cyber");
      const card = document.createElement("div");
      card.style.cssText = `
        width:880px;background:${th.surface};border:2.5px solid ${th.border};
        border-radius:24px;padding:20px 30px;color:${th.text};box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
          <div style="display:flex;align-items:center;gap:12px;">
            ${E.icon("clock", th.accent, 30)}
            <span class="pop-black" style="font-size:27px;letter-spacing:0.03em;">${E.esc(p.label)}</span>
          </div>
          <div id="tmTxt" class="mono" style="font-size:46px;font-weight:900;color:${th.accent};">00:05</div>
        </div>
        <div style="height:14px;background:${th.surfaceAlt};border-radius:99px;overflow:hidden;">
          <div id="tmBar" style="height:100%;width:100%;background:${th.accent};border-radius:99px;"></div>
        </div>
      `;
      root.appendChild(card);
      const txt = card.querySelector("#tmTxt"), bar = card.querySelector("#tmBar");
      const s0 = Number(p.startSec ?? 5), s1 = Number(p.endSec ?? 0);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const tp = E.clamp(t / Math.max(0.5, dur - 0.25), 0, 1);
        const rem = Math.max(0, Math.round(E.lerp(s0, s1, tp)));
        txt.textContent = `00:${String(rem).padStart(2, "0")}`;
        bar.style.width = `${((1 - tp) * 100).toFixed(1)}%`;
        const urgent = tp > 0.72;
        txt.style.color = urgent ? th.danger : th.accent;
        bar.style.background = urgent ? th.danger : th.accent;
      };
    }
  });
})();
