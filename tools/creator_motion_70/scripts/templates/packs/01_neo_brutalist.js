/* Category 1: Neo-Brutalist Comic Pop (NB01 - NB07) */
(function () {
  const E = window.EngineCore;

  // NB01: Comic Pop Hook (Bold #D4FF00 block, 4px black border, 10px offset shadow, pill tags)
  E.register("NB01_comic_pop_hook", {
    meta: {
      category: "neo_brutalist",
      name: "Comic Pop Hook",
      desc: "High-contrast neo-brutalist card with thick 4px border, hard shadow, eyebrow pill and pop tags.",
      defaultSize: [1080, 380],
      defaultY: 410,
      sfx: "pop_crisp.wav"
    },
    defaults: {
      eyebrow: "RUK JAO • SECRET",
      badge: "AI WORKFLOW",
      title: "Cartoon Video Banana Hai?",
      tags: ["2D & 3D Animation", "100% FREE Trick"],
      bg: "#D4FF00",
      secondary: "#FF5E8A",
      icon: "bolt"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width: 920px; background: ${E.esc(p.bg)}; border: 5px solid #000;
        border-radius: 26px; padding: 26px 32px;
        box-shadow: 12px 12px 0 #000; color: #000; position: relative;
      `;
      const tags = (p.tags || []).slice(0, 3);
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <div style="display:inline-flex;align-items:center;gap:8px;background:#000;color:${E.esc(p.bg)};
               padding:8px 18px;border-radius:999px;font-size:19px;font-weight:800;letter-spacing:0.05em;">
            ${E.icon(p.icon || "bolt", p.bg, 20)} <span>${E.esc(p.eyebrow)}</span>
          </div>
          <div style="background:#FFF;border:4px solid #000;box-shadow:4px 4px 0 #000;
               padding:7px 18px;border-radius:14px;font-size:18px;font-weight:900;">
            ${E.esc(p.badge)}
          </div>
        </div>
        <div class="pop-black" style="font-size:42px;line-height:1.12;letter-spacing:-0.02em;margin-bottom:16px;">
          ${E.esc(p.title)}
        </div>
        <div style="display:flex;gap:14px;flex-wrap:wrap;">
          ${tags.map((t, i) => `
            <div class="nb-tag" style="background:${i === 1 ? E.esc(p.secondary) : "#FFF"};
                 color:${i === 1 ? "#FFF" : "#000"};border:4px solid #000;box-shadow:5px 5px 0 #000;
                 padding:9px 22px;border-radius:999px;font-size:21px;font-weight:800;opacity:0;">
              ${E.esc(t)}
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const tagEls = card.querySelectorAll(".nb-tag");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 44, fromScale: 0.82, fromRot: -2.5, overshoot: 1.8 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        tagEls.forEach((el, idx) => {
          const pTag = E.easeOutBack(E.prog(t, 0.22 + idx * 0.14, 0.28), 2.1);
          el.style.opacity = E.clamp(pTag * 2, 0, 1);
          el.style.transform = `translateY(${(1 - pTag) * 16}px) scale(${0.85 + pTag * 0.15})`;
        });
      };
    }
  });

  // NB02: Brutal Split VS (Two colliding neo-brutalist cards with lightning VS badge)
  E.register("NB02_brutal_split_vs", {
    meta: {
      category: "neo_brutalist",
      name: "Brutal Split VS",
      desc: "Two colliding high-contrast comic blocks separated by an energetic popping VS badge.",
      defaultSize: [1080, 340],
      defaultY: 410,
      sfx: "punch_hit.wav"
    },
    defaults: {
      leftLabel: "OLD WAY",
      leftText: "5 Ghante Editing",
      rightLabel: "AI SKILL",
      rightText: "5 Min Mein Ready",
      vsText: "VS",
      leftBg: "#FFFFFF",
      rightBg: "#D4FF00",
      badgeBg: "#FF5E8A"
    },
    render(root, p) {
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:940px;display:flex;align-items:center;justify-content:space-between;position:relative;gap:24px;`;
      wrap.innerHTML = `
        <div id="nbL" style="flex:1;background:${E.esc(p.leftBg)};border:5px solid #000;border-radius:24px;
             box-shadow:10px 10px 0 #000;padding:24px 26px;color:#000;">
          <div style="display:inline-block;background:#000;color:#FFF;padding:5px 14px;border-radius:8px;font-size:17px;font-weight:800;margin-bottom:10px;">${E.esc(p.leftLabel)}</div>
          <div class="pop-black" style="font-size:32px;line-height:1.15;">${E.esc(p.leftText)}</div>
        </div>
        <div id="nbR" style="flex:1;background:${E.esc(p.rightBg)};border:5px solid #000;border-radius:24px;
             box-shadow:10px 10px 0 #000;padding:24px 26px;color:#000;text-align:right;">
          <div style="display:inline-block;background:#000;color:${E.esc(p.rightBg)};padding:5px 14px;border-radius:8px;font-size:17px;font-weight:800;margin-bottom:10px;">${E.esc(p.rightLabel)}</div>
          <div class="pop-black" style="font-size:32px;line-height:1.15;">${E.esc(p.rightText)}</div>
        </div>
        <div id="nbVS" class="pop-black" style="position:absolute;left:50%;top:50%;
             background:${E.esc(p.badgeBg)};color:#FFF;border:5px solid #000;box-shadow:6px 6px 0 #000;
             width:82px;height:82px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:30px;">
          ${E.esc(p.vsText)}
        </div>
      `;
      root.appendChild(wrap);
      const L = wrap.querySelector("#nbL"), R = wrap.querySelector("#nbR"), VS = wrap.querySelector("#nbVS");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 0, fromScale: 0.94, inDur: 0.3 });
        const pL = E.easeOutBack(E.prog(t, 0.0, 0.34), 1.4);
        const pR = E.easeOutBack(E.prog(t, 0.08, 0.34), 1.4);
        const pV = E.easeOutBack(E.prog(t, 0.24, 0.32), 2.4);
        wrap.style.opacity = m.op;
        wrap.style.transform = `scale(${m.sc})`;
        L.style.transform = `translateX(${(1 - pL) * -90}px) rotate(-1.5deg)`;
        R.style.transform = `translateX(${(1 - pR) * 90}px) rotate(1.5deg)`;
        VS.style.transform = `translate(-50%, -50%) scale(${pV}) rotate(${(1 - pV) * -35 - 6}deg)`;
        VS.style.opacity = E.clamp(pV * 2, 0, 1);
      };
    }
  });

  // NB03: Sticker Stack 3 (3 cascading comic pills slapping down sequentially)
  E.register("NB03_sticker_stack_3", {
    meta: {
      category: "neo_brutalist",
      name: "Sticker Stack 3",
      desc: "Three stacked tilted neo-brutalist sticker strips slapping down sequentially for 3-point lists.",
      defaultSize: [1080, 400],
      defaultY: 400,
      sfx: "pop_dry.wav"
    },
    defaults: {
      items: [
        { num: "01", text: "Auto Silence Cut", tag: "FAST", bg: "#D4FF00" },
        { num: "02", text: "Word-Lock Captions", tag: "SYNC", bg: "#FFFFFF" },
        { num: "03", text: "50+ Motion Designs", tag: "PRO", bg: "#FF5E8A", darkText: false }
      ]
    },
    render(root, p) {
      const col = document.createElement("div");
      col.style.cssText = `width:880px;display:flex;flex-direction:column;gap:14px;`;
      const items = (p.items || []).slice(0, 3);
      const rots = [-1.4, 1.1, -0.9];
      col.innerHTML = items.map((it, idx) => {
        const bg = it.bg || (idx === 0 ? "#D4FF00" : idx === 1 ? "#FFFFFF" : "#FF5E8A");
        const fg = bg === "#FF5E8A" && it.darkText === false ? "#FFFFFF" : "#000000";
        return `
          <div class="stk-row" style="background:${E.esc(bg)};color:${fg};border:4.5px solid #000;
               border-radius:20px;box-shadow:8px 8px 0 #000;padding:16px 24px;
               display:flex;align-items:center;justify-content:space-between;opacity:0;">
            <div style="display:flex;align-items:center;gap:18px;">
              <span class="pop-black" style="background:#000;color:${E.esc(bg)};padding:6px 14px;border-radius:12px;font-size:24px;">${E.esc(it.num || "0" + (idx + 1))}</span>
              <span class="pop-black" style="font-size:31px;">${E.esc(it.text)}</span>
            </div>
            <span style="background:#000;color:#FFF;padding:6px 16px;border-radius:999px;font-size:18px;font-weight:800;">${E.esc(it.tag || "")}</span>
          </div>
        `;
      }).join("");
      root.appendChild(col);
      const rows = col.querySelectorAll(".stk-row");
      return (t, dur) => {
        const exitP = t >= dur - 0.22 ? E.easeInCubic(E.prog(t, dur - 0.22, 0.22)) : 0;
        rows.forEach((r, i) => {
          const pIn = E.easeOutBack(E.prog(t, i * 0.22, 0.30), 2.0);
          const sc = (0.78 + 0.22 * pIn) * (1 - exitP * 0.14);
          const ty = (1 - pIn) * -32 - exitP * 20;
          r.style.opacity = E.clamp(pIn * 2.5, 0, 1) * (1 - exitP);
          r.style.transform = `translateY(${ty}px) rotate(${rots[i]}deg) scale(${sc})`;
        });
      };
    }
  });

  // NB04: Brutal Alert Banner (Hazard-striped warning frame with pulse icon)
  E.register("NB04_brutal_alert_banner", {
    meta: {
      category: "neo_brutalist",
      name: "Brutal Alert Banner",
      desc: "Black-and-lime hazard striped frame for warnings, common mistakes, and stop hooks.",
      defaultSize: [1080, 320],
      defaultY: 400,
      sfx: "error_short.wav"
    },
    defaults: {
      label: "COMMON MISTAKE",
      title: "Ye Galti Mat Karna!",
      sub: "Tokens jaldi khatam ho jayenge",
      accent: "#D4FF00",
      danger: "#FF3B5C"
    },
    render(root, p) {
      const outer = document.createElement("div");
      outer.style.cssText = `
        width: 920px; border: 5px solid #000; border-radius: 24px; padding: 12px;
        background: repeating-linear-gradient(-45deg, ${E.esc(p.accent)}, ${E.esc(p.accent)} 18px, #000 18px, #000 36px);
        box-shadow: 12px 12px 0 #000;
      `;
      outer.innerHTML = `
        <div style="background:#FFF;border:4px solid #000;border-radius:16px;padding:20px 26px;display:flex;align-items:center;gap:22px;color:#000;">
          <div id="warnBox" style="width:78px;height:78px;flex-shrink:0;background:${E.esc(p.danger)};border:4px solid #000;
               border-radius:18px;box-shadow:5px 5px 0 #000;display:flex;align-items:center;justify-content:center;">
            ${E.icon("warning", "#FFF", 42)}
          </div>
          <div style="flex:1;">
            <div style="display:inline-block;background:${E.esc(p.danger)};color:#FFF;padding:4px 14px;border-radius:8px;
                 font-size:17px;font-weight:900;letter-spacing:0.06em;margin-bottom:8px;">${E.esc(p.label)}</div>
            <div class="pop-black" style="font-size:38px;line-height:1.1;">${E.esc(p.title)}</div>
            <div class="pop-bold" style="font-size:22px;color:#333;margin-top:4px;">${E.esc(p.sub)}</div>
          </div>
        </div>
      `;
      root.appendChild(outer);
      const wb = outer.querySelector("#warnBox");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -40, fromScale: 0.84, overshoot: 1.9 });
        outer.style.transform = m.transform;
        outer.style.opacity = m.op;
        const pulse = 1 + 0.08 * Math.sin(t * 10);
        const shake = t < 0.7 ? Math.sin(t * 42) * 5 * (1 - t / 0.7) : 0;
        wb.style.transform = `scale(${pulse.toFixed(3)}) rotate(${shake.toFixed(2)}deg)`;
      };
    }
  });

  // NB05: Comic Speech Bubble (Vector tail bubble + halftone dots + reaction pill)
  E.register("NB05_comic_speech_bubble", {
    meta: {
      category: "neo_brutalist",
      name: "Comic Speech Bubble",
      desc: "Comic vector speech bubble with tail, halftone corner accents, and reacting pill.",
      defaultSize: [1080, 370],
      defaultY: 400,
      sfx: "pop_bubble.wav"
    },
    defaults: {
      speaker: "CLIENT BOLTA HAI:",
      quote: "Bhai 10 min mein edit chahiye!",
      reaction: "SOLVED WITH AI",
      bg: "#FFFFFF",
      accent: "#D4FF00"
    },
    render(root, p) {
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:900px;position:relative;padding-bottom:32px;`;
      wrap.innerHTML = `
        <div style="background:${E.esc(p.bg)};border:5px solid #000;border-radius:28px;
             box-shadow:12px 12px 0 #000;padding:24px 32px;color:#000;position:relative;overflow:hidden;">
          <div style="position:absolute;right:0;top:0;width:150px;height:150px;opacity:0.22;
               background-image:radial-gradient(#000 2.5px,transparent 2.5px);background-size:12px 12px;"></div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;position:relative;">
            <span style="background:#000;color:${E.esc(p.accent)};padding:5px 16px;border-radius:999px;font-size:17px;font-weight:800;">${E.esc(p.speaker)}</span>
            <span id="reactBadge" style="background:${E.esc(p.accent)};border:3.5px solid #000;padding:5px 16px;border-radius:999px;font-size:17px;font-weight:900;opacity:0;">${E.esc(p.reaction)}</span>
          </div>
          <div class="pop-black" style="font-size:38px;line-height:1.16;position:relative;">“${E.esc(p.quote)}”</div>
        </div>
        <svg width="64" height="42" viewBox="0 0 64 42" style="position:absolute;left:110px;bottom:0;">
          <polygon points="8,0 52,0 14,36" fill="#000"/>
          <polygon points="14,-4 44,-4 17,27" fill="${E.esc(p.bg)}"/>
        </svg>
      `;
      root.appendChild(wrap);
      const rb = wrap.querySelector("#reactBadge");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.78, fromRot: -3, overshoot: 2.0 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const rP = E.easeOutBack(E.prog(t, 0.35, 0.32), 2.2);
        rb.style.opacity = E.clamp(rP * 2, 0, 1);
        rb.style.transform = `scale(${0.7 + 0.3 * rP}) rotate(${(1 - rP) * 12}deg)`;
      };
    }
  });

  // NB06: Brutal Step Pill (Numbered step block with bottom sliding progress bar)
  E.register("NB06_brutal_step_pill", {
    meta: {
      category: "neo_brutalist",
      name: "Brutal Step Card",
      desc: "Numbered bold tutorial step card with animated step progress ribbon.",
      defaultSize: [1080, 310],
      defaultY: 410,
      sfx: "click_mech.wav"
    },
    defaults: {
      step: "STEP 01",
      total: "OF 03",
      title: "Silence Trim + 9:16 Prep",
      sub: "Auto-Editor se zero A/V drift cuts",
      progress: 0.35,
      bg: "#FFFFFF",
      accent: "#D4FF00"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width: 920px; background:${E.esc(p.bg)}; border:5px solid #000; border-radius:24px;
        box-shadow:11px 11px 0 #000; overflow:hidden; color:#000;
      `;
      card.innerHTML = `
        <div style="padding:22px 28px;display:flex;align-items:center;gap:22px;">
          <div style="background:${E.esc(p.accent)};border:4.5px solid #000;box-shadow:5px 5px 0 #000;
               border-radius:18px;padding:14px 22px;text-align:center;flex-shrink:0;">
            <div class="pop-black" style="font-size:30px;line-height:1;">${E.esc(p.step)}</div>
            <div style="font-size:15px;font-weight:800;margin-top:3px;">${E.esc(p.total)}</div>
          </div>
          <div style="flex:1;">
            <div class="pop-black" style="font-size:35px;line-height:1.12;">${E.esc(p.title)}</div>
            <div class="pop-bold" style="font-size:21px;color:#3F3F46;margin-top:6px;">${E.esc(p.sub)}</div>
          </div>
        </div>
        <div style="height:14px;background:#E4E4E7;border-top:4px solid #000;">
          <div id="stepBar" style="height:100%;width:0%;background:${E.esc(p.accent)};border-right:4px solid #000;"></div>
        </div>
      `;
      root.appendChild(card);
      const bar = card.querySelector("#stepBar");
      const targetPct = E.clamp(Number(p.progress ?? 0.5), 0.05, 1) * 100;
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.88 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const bp = E.easeOutCubic(E.prog(t, 0.25, 0.55));
        bar.style.width = `${(targetPct * bp).toFixed(1)}%`;
      };
    }
  });

  // NB07: Price / Value Slash (Old value slashed by animated red diagonal bar -> New FREE/deal badge)
  E.register("NB07_price_drop_slash", {
    meta: {
      category: "neo_brutalist",
      name: "Price Drop Slash",
      desc: "Animated diagonal slash crossing out old price/cost and popping the new value.",
      defaultSize: [1080, 320],
      defaultY: 410,
      sfx: "coin_win.wav",
      sfxCues: [
        { offset: 0.28, file: "swoosh_whip.wav", gain_db: -11 },
        { offset: 0.52, file: "coin_win.wav", gain_db: -8 }
      ]
    },
    defaults: {
      eyebrow: "COST COMPARISON",
      oldPrice: "₹9,999/mo",
      newPrice: "₹0 FREE",
      note: "Local Offline Setup",
      bg: "#FFFFFF",
      accent: "#D4FF00"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${E.esc(p.bg)};border:5px solid #000;border-radius:24px;
        box-shadow:12px 12px 0 #000;padding:24px 32px;color:#000;
      `;
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <span style="background:#000;color:#FFF;padding:5px 14px;border-radius:8px;font-size:17px;font-weight:800;">${E.esc(p.eyebrow)}</span>
          <span style="font-size:19px;font-weight:800;color:#444;">${E.esc(p.note)}</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:24px;">
          <div style="position:relative;display:inline-block;padding:6px 12px;">
            <span class="pop-black" style="font-size:48px;color:#71717A;">${E.esc(p.oldPrice)}</span>
            <div id="slashLine" style="position:absolute;left:0;top:50%;height:9px;width:0%;background:#EF4444;
                 border:2px solid #000;border-radius:99px;transform:translateY(-50%) rotate(-8deg);"></div>
          </div>
          <div>${E.icon("arrowRight", "#000", 40)}</div>
          <div id="newPill" class="pop-black" style="background:${E.esc(p.accent)};border:4.5px solid #000;
               box-shadow:7px 7px 0 #000;border-radius:20px;padding:12px 30px;font-size:48px;opacity:0;">
            ${E.esc(p.newPrice)}
          </div>
        </div>
      `;
      root.appendChild(card);
      const slash = card.querySelector("#slashLine"), np = card.querySelector("#newPill");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.85 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const sp = E.easeOutCubic(E.prog(t, 0.28, 0.30));
        slash.style.width = `${(sp * 105).toFixed(1)}%`;
        const npP = E.easeOutBack(E.prog(t, 0.50, 0.35), 2.2);
        np.style.opacity = E.clamp(npP * 2.5, 0, 1);
        np.style.transform = `scale(${0.65 + 0.35 * npP}) rotate(${(1 - npP) * -8}deg)`;
      };
    }
  });
})();
