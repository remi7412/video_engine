/* Category 7: Kinetic Typography & Hooks (KT01 - KT07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // KT01: Kinetic Word Slam
  E.register("KT01_kinetic_word_slam", {
    meta: {
      category: "kinetic_text",
      name: "Kinetic Word Slam",
      desc: "Giant impact word slamming in with subtle overshoot and glowing underline bar.",
      defaultSize: [1080, 320],
      defaultY: 390,
      sfx: "impact_big.wav"
    },
    defaults: {
      theme: "sunset_pop",
      eyebrow: "WATCH THIS TRICK",
      word: "GAME CHANGER!"
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const box = document.createElement("div");
      box.style.cssText = `text-align:center;width:960px;padding:10px 20px;`;
      box.innerHTML = `
        <div id="ktEye" style="display:inline-block;background:rgba(15,23,42,0.88);color:#FFF;padding:6px 20px;border-radius:999px;
             font-size:21px;font-weight:800;letter-spacing:0.12em;margin-bottom:10px;border:2px solid rgba(255,255,255,0.22);opacity:0;">
          ${E.esc(p.eyebrow)}
        </div>
        <div id="ktMain" class="anton" style="font-size:108px;line-height:0.96;color:${th.accent};
             text-shadow:0 10px 28px rgba(0,0,0,0.85), 0 4px 0 #000;letter-spacing:0.02em;text-transform:uppercase;">
          ${E.esc(p.word)}
        </div>
        <div id="ktBar" style="height:10px;width:0%;max-width:620px;margin:12px auto 0;background:#FFF;
             border-radius:99px;box-shadow:0 4px 16px rgba(0,0,0,0.65);"></div>
      `;
      root.appendChild(box);
      const eye = box.querySelector("#ktEye"), main = box.querySelector("#ktMain"), bar = box.querySelector("#ktBar");
      return (t, dur) => {
        const exitP = t >= dur - 0.22 ? E.easeInCubic(E.prog(t, dur - 0.22, 0.22)) : 0;
        const slam = E.easeOutBack(E.prog(t, 0.0, 0.28), 2.1);
        const sc = (1.55 - 0.55 * slam) * (1 - exitP * 0.14);
        main.style.transform = `scale(${sc.toFixed(4)})`;
        main.style.opacity = (E.clamp(t / 0.10, 0, 1) * (1 - exitP)).toFixed(2);
        const ep = E.easeOutCubic(E.prog(t, 0.14, 0.24));
        eye.style.opacity = (ep * (1 - exitP)).toFixed(2);
        eye.style.transform = `translateY(${((1 - ep) * 14).toFixed(1)}px)`;
        bar.style.width = `${(E.easeOutExpo(E.prog(t, 0.16, 0.36)) * 100).toFixed(1)}%`;
        bar.style.opacity = (1 - exitP).toFixed(2);
      };
    }
  });

  // KT02: Highlighter Phrase
  E.register("KT02_highlighter_phrase", {
    meta: {
      category: "kinetic_text",
      name: "Highlighter Phrase",
      desc: "Bold headline block where a sweeping highlight brush reveals the punch words.",
      defaultSize: [1080, 310],
      defaultY: 395,
      sfx: "swish_fast.wav"
    },
    defaults: {
      theme: "clean_apple",
      lead: "AI VIDEO EDITING AB",
      punch: "10X FAST HO GAYI"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const box = document.createElement("div");
      box.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:24px;padding:24px 32px;text-align:center;box-shadow:${th.shadow};
      `;
      box.innerHTML = `
        <div class="pop-black" style="font-size:34px;color:${th.text};margin-bottom:10px;letter-spacing:0.02em;">${E.esc(p.lead)}</div>
        <div style="position:relative;display:inline-block;padding:6px 24px;z-index:1;">
          <div id="hlBg" style="position:absolute;left:0;top:0;bottom:0;width:0%;background:${th.accent};border-radius:14px;z-index:-1;"></div>
          <span id="hlTxt" class="pop-black" style="font-size:50px;color:${th.text};position:relative;">${E.esc(p.punch)}</span>
        </div>
      `;
      root.appendChild(box);
      const bg = box.querySelector("#hlBg"), txt = box.querySelector("#hlTxt");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 30, fromScale: 0.9 });
        box.style.transform = m.transform;
        box.style.opacity = m.op;
        const hp = E.easeOutCubic(E.prog(t, 0.24, 0.42));
        bg.style.width = `${(hp * 100).toFixed(1)}%`;
        txt.style.color = hp > 0.45 ? th.accentText : th.text;
      };
    }
  });

  // KT03: Masked Slide Up
  E.register("KT03_masked_slide_up", {
    meta: {
      category: "kinetic_text",
      name: "Masked Slide-Up Reveal",
      desc: "Editorial two-line typography gliding smoothly out of hidden horizontal masks.",
      defaultSize: [1080, 300],
      defaultY: 390,
      sfx: "whoosh_cinematic.wav"
    },
    defaults: {
      theme: "luxury_noir",
      line1: "SMART CREATORS DON'T",
      line2: "EDIT MANUALLY"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const box = document.createElement("div");
      box.style.cssText = `
        width:940px;background:${th.surface};border:1.5px solid ${th.border};
        border-radius:22px;padding:22px 32px;text-align:center;box-shadow:${th.shadow};
      `;
      box.innerHTML = `
        <div style="overflow:hidden;margin-bottom:4px;">
          <div id="mL1" class="pop-bold" style="font-size:33px;color:${th.text};letter-spacing:0.05em;">${E.esc(p.line1)}</div>
        </div>
        <div style="overflow:hidden;">
          <div id="mL2" class="anton" style="font-size:84px;line-height:1.0;color:${th.accent};letter-spacing:0.02em;">${E.esc(p.line2)}</div>
        </div>
      `;
      root.appendChild(box);
      const l1 = box.querySelector("#mL1"), l2 = box.querySelector("#mL2");
      return (t, dur) => {
        const exitP = t >= dur - 0.22 ? E.easeInCubic(E.prog(t, dur - 0.22, 0.22)) : 0;
        const p1 = E.easeOutExpo(E.prog(t, 0.04, 0.42));
        const p2 = E.easeOutExpo(E.prog(t, 0.16, 0.45));
        box.style.opacity = (E.clamp(t / 0.15, 0, 1) * (1 - exitP)).toFixed(2);
        l1.style.transform = `translateY(${((1 - p1) * 110).toFixed(1)}%)`;
        l2.style.transform = `translateY(${((1 - p2) * 115).toFixed(1)}%)`;
      };
    }
  });

  // KT04: Glitch Cyber Title
  E.register("KT04_glitch_cyber_title", {
    meta: {
      category: "kinetic_text",
      name: "Cyber Glitch Title",
      desc: "Chromatic RGB aberration glitch text snapping sharply into crisp focus.",
      defaultSize: [1080, 300],
      defaultY: 395,
      sfx: "glitch_snap.wav"
    },
    defaults: {
      theme: "neon_cyber",
      sub: "SYSTEM OVERRIDE // AI",
      title: "SECRET UNLOCKED"
    },
    render(root, p) {
      const th = E.theme(p, "neon_cyber");
      const wrap = document.createElement("div");
      wrap.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:20px;padding:24px 32px;text-align:center;position:relative;overflow:hidden;box-shadow:${th.shadow};
      `;
      wrap.innerHTML = `
        <div class="mono" style="font-size:18px;letter-spacing:0.16em;color:${th.secondary};margin-bottom:6px;">${E.esc(p.sub)}</div>
        <div style="position:relative;display:inline-block;">
          <div id="gRed" class="archivo" style="position:absolute;inset:0;font-size:66px;color:#FF2A6D;opacity:0.75;">${E.esc(p.title)}</div>
          <div id="gCyn" class="archivo" style="position:absolute;inset:0;font-size:66px;color:#05D9E8;opacity:0.75;">${E.esc(p.title)}</div>
          <div id="gMain" class="archivo" style="position:relative;font-size:66px;color:${th.accent};">${E.esc(p.title)}</div>
        </div>
      `;
      root.appendChild(wrap);
      const r = wrap.querySelector("#gRed"), c = wrap.querySelector("#gCyn");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 18, fromScale: 0.94, inDur: 0.22 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        const decay = t < 0.55 ? (1 - t / 0.55) : (t > dur - 0.45 ? 0.5 : 0);
        const dx = Math.sin(t * 95) * 14 * decay;
        const dy = Math.cos(t * 70) * 4 * decay;
        r.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
        c.style.transform = `translate(${(-dx).toFixed(1)}px, ${(-dy).toFixed(1)}px)`;
        r.style.opacity = decay > 0.05 ? "0.75" : "0";
        c.style.opacity = decay > 0.05 ? "0.75" : "0";
      };
    }
  });

  // KT05: Breaking News Ticker
  E.register("KT05_breaking_ticker", {
    meta: {
      category: "kinetic_text",
      name: "Breaking News Ticker",
      desc: "Broadcast news ticker strip with flashing BREAKING badge and sliding headline.",
      defaultSize: [1080, 230],
      defaultY: 1210,
      sfx: "ui_scifi_beep.wav"
    },
    defaults: {
      theme: "clean_apple",
      tag: "BREAKING",
      headline: "AI AB KHUD REELS EDIT KAREGA — 100% LOCAL!"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const bar = document.createElement("div");
      bar.style.cssText = `
        width:960px;background:#FFF;border:3px solid #0F172A;border-radius:18px;overflow:hidden;
        display:flex;align-items:stretch;box-shadow:${th.shadow};
      `;
      bar.innerHTML = `
        <div id="bkBadge" style="background:#EF4444;color:#FFF;padding:18px 24px;display:flex;align-items:center;gap:10px;flex-shrink:0;">
          <span id="bkDot" style="width:12px;height:12px;border-radius:50%;background:#FFF;"></span>
          <span class="pop-black" style="font-size:22px;letter-spacing:0.06em;">${E.esc(p.tag)}</span>
        </div>
        <div style="flex:1;padding:18px 24px;overflow:hidden;display:flex;align-items:center;background:#FFF;color:#0F172A;">
          <div id="bkTxt" class="pop-black" style="font-size:26px;white-space:nowrap;">${E.esc(p.headline)}</div>
        </div>
      `;
      root.appendChild(bar);
      const dot = bar.querySelector("#bkDot"), txt = bar.querySelector("#bkTxt");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 42, fromScale: 0.94 });
        bar.style.transform = m.transform;
        bar.style.opacity = m.op;
        dot.style.opacity = E.blink(t, 2.5) ? "1" : "0.25";
        const slide = E.easeOutCubic(E.prog(t, 0.15, 0.45));
        txt.style.transform = `translateX(${((1 - slide) * 90).toFixed(1)}px)`;
      };
    }
  });

  // KT06: Quote Callout
  E.register("KT06_quote_callout", {
    meta: {
      category: "kinetic_text",
      name: "Giant Quote Callout",
      desc: "Oversized quotation marks springing apart to frame a bold creator takeaway.",
      defaultSize: [1080, 350],
      defaultY: 405,
      sfx: "pop_crisp.wav"
    },
    defaults: {
      theme: "warm_editorial",
      quote: "Quality content + tight hooks = unstoppable growth.",
      author: "CREATOR RULE #1"
    },
    render(root, p) {
      const th = E.theme(p, "warm_editorial");
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:28px 46px;color:${th.text};position:relative;box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div id="qOpen" class="archivo" style="position:absolute;left:20px;top:6px;font-size:90px;line-height:1;color:${th.accent};">“</div>
        <div id="qClose" class="archivo" style="position:absolute;right:20px;bottom:-22px;font-size:90px;line-height:1;color:${th.accent};">”</div>
        <div class="pop-bold" style="font-size:33px;line-height:1.28;text-align:center;padding:8px 24px;">${E.esc(p.quote)}</div>
        <div style="text-align:center;margin-top:12px;font-size:17px;font-weight:800;letter-spacing:0.12em;color:${th.accent};">— ${E.esc(p.author)}</div>
      `;
      root.appendChild(card);
      const qo = card.querySelector("#qOpen"), qc = card.querySelector("#qClose");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const qp = E.easeOutBack(E.prog(t, 0.16, 0.35), 2.0);
        qo.style.transform = `translate(${((1 - qp) * 40).toFixed(1)}px, ${((1 - qp) * 16).toFixed(1)}px)`;
        qc.style.transform = `translate(${((1 - qp) * -40).toFixed(1)}px, ${((1 - qp) * -16).toFixed(1)}px)`;
      };
    }
  });

  // KT07: Split Word Reveal
  E.register("KT07_split_word_reveal", {
    meta: {
      category: "kinetic_text",
      name: "Split Word Collision",
      desc: "Two contrasting keywords sliding into alignment on either side of a glowing divider.",
      defaultSize: [1080, 290],
      defaultY: 405,
      sfx: "swoosh_whip.wav"
    },
    defaults: {
      theme: "finance_pro",
      left: "ZERO DRIFT",
      right: "100% SYNC",
      sub: "AUTO-EDITOR + WHISPER"
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const box = document.createElement("div");
      box.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:24px;padding:24px 30px;text-align:center;color:${th.text};box-shadow:${th.shadow};
      `;
      box.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:center;gap:28px;margin-bottom:10px;">
          <div id="swL" class="anton" style="font-size:66px;color:${th.text};letter-spacing:0.03em;">${E.esc(p.left)}</div>
          <div id="swDiv" style="width:8px;height:74px;background:${th.accent};border-radius:99px;box-shadow:0 0 18px ${th.accent};"></div>
          <div id="swR" class="anton" style="font-size:66px;color:${th.accent};letter-spacing:0.03em;">${E.esc(p.right)}</div>
        </div>
        <div style="font-size:17px;font-weight:800;letter-spacing:0.14em;color:${th.textMuted};">${E.esc(p.sub)}</div>
      `;
      root.appendChild(box);
      const l = box.querySelector("#swL"), r = box.querySelector("#swR"), d = box.querySelector("#swDiv");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 20, fromScale: 0.92 });
        box.style.transform = m.transform;
        box.style.opacity = m.op;
        const p1 = E.easeOutExpo(E.prog(t, 0.10, 0.42));
        l.style.transform = `translateX(${((1 - p1) * -70).toFixed(1)}px)`;
        r.style.transform = `translateX(${((1 - p1) * 70).toFixed(1)}px)`;
        d.style.transform = `scaleY(${E.easeOutBack(E.prog(t, 0.05, 0.35), 1.6).toFixed(3)})`;
      };
    }
  });
})();
