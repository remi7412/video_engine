/* Category 3: Paper, Editorial & Scrapbook (PE01 - PE07) */
(function () {
  const E = window.EngineCore;

  // PE01: Viral Tweet / Article Highlighter (White card, X mark, verified badge, neon marker wipe)
  E.register("PE01_viral_tweet_highlight", {
    meta: {
      category: "paper_editorial",
      name: "Viral Tweet Highlighter",
      desc: "Clean white X/Article card with verified badge and animated neon-lime marker brush wipe.",
      defaultSize: [1080, 380],
      defaultY: 405,
      sfx: "pop_crisp.wav"
    },
    defaults: {
      author: "Tech Insider AI",
      handle: "@techinsider_in",
      prefix: "Creators jo AI workflows use karte hain wo ",
      highlight: "3X FASTER",
      suffix: " viral Reels nikalte hain!",
      accent: "#D4FF00"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:#FFFFFF;border-radius:26px;padding:24px 30px;color:#0F172A;
        box-shadow:0 24px 55px rgba(0,0,0,0.45);border:2px solid #E2E8F0;
      `;
      const initials = (p.author || "AI").split(" ").map(w => w[0]).join("").slice(0, 2).toUpperCase();
      card.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
          <div style="display:flex;align-items:center;gap:14px;">
            <div style="width:52px;height:52px;border-radius:50%;background:#0F172A;color:${E.esc(p.accent)};
                 display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:900;">${E.esc(initials)}</div>
            <div>
              <div style="display:flex;align-items:center;gap:7px;font-size:22px;font-weight:900;">
                <span>${E.esc(p.author)}</span>${E.icon("verified", "#1D9BF0", 22)}
              </div>
              <div style="font-size:17px;color:#64748B;font-weight:600;">${E.esc(p.handle)}</div>
            </div>
          </div>
          <div class="pop-black" style="font-size:28px;color:#0F172A;">𝕏</div>
        </div>
        <div class="pop-bold" style="font-size:31px;line-height:1.34;color:#0F172A;">
          <span>${E.esc(p.prefix)}</span>
          <span style="position:relative;display:inline-block;padding:2px 8px;z-index:1;">
            <span id="peHl" style="position:absolute;left:0;bottom:3px;height:84%;width:0%;background:${E.esc(p.accent)};border-radius:7px;z-index:-1;"></span>
            <span class="pop-black" style="position:relative;">${E.esc(p.highlight)}</span>
          </span>
          <span>${E.esc(p.suffix)}</span>
        </div>
      `;
      root.appendChild(card);
      const hl = card.querySelector("#peHl");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.88 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const hp = E.easeOutCubic(E.prog(t, 0.34, 0.50));
        hl.style.width = `${(hp * 100).toFixed(1)}%`;
      };
    }
  });

  // PE02: Torn Ruled Note (Torn paper edges, masking tape, highlighter + red ink underline)
  E.register("PE02_torn_ruled_note", {
    meta: {
      category: "paper_editorial",
      name: "Torn Ruled Note",
      desc: "Scrapbook cream ruled paper with masking tape, jagged edges, highlighter sweep and red ink stroke.",
      defaultSize: [1080, 410],
      defaultY: 400,
      sfx: "paper_flick.wav"
    },
    defaults: {
      eyebrow: "SECRET NOTE",
      badge: "PRO TIP",
      h1: "SIRF PROMPT NAHI,",
      h2: "REAL WORKFLOW!",
      sub: "56 reusable motion templates",
      accent: "#FFE548"
    },
    render(root, p) {
      const wrap = document.createElement("div");
      wrap.style.cssText = `width:880px;position:relative;filter:drop-shadow(0 20px 30px rgba(0,0,0,0.45));padding-top:18px;`;
      wrap.innerHTML = `
        <div style="position:absolute;top:0;left:50%;transform:translateX(-50%) rotate(-1.6deg);width:150px;height:36px;
             background:rgba(242,232,198,0.88);border-left:2px dashed rgba(130,115,80,0.35);
             border-right:2px dashed rgba(130,115,80,0.35);box-shadow:0 3px 8px rgba(0,0,0,0.18);z-index:5;"></div>
        <div style="padding:32px 36px 28px;color:#161920;
             background:repeating-linear-gradient(to bottom,transparent 0,transparent 35px,rgba(162,152,126,0.22) 35px,rgba(162,152,126,0.22) 37px),
                        linear-gradient(155deg,#FAF5E6 0%,#F0E4C8 100%);
             clip-path:polygon(0% 1.2%,8% 0.2%,17% 1.4%,28% 0.3%,41% 1.1%,54% 0.1%,67% 1.3%,81% 0.4%,93% 1.2%,100% 0.3%,
             99.3% 18%,100% 42%,99.4% 70%,100% 98.5%,91% 99.7%,79% 98.4%,66% 99.6%,52% 98.5%,37% 99.7%,22% 98.5%,10% 99.5%,0.4% 98.6%,0.8% 72%,0.1% 45%,0.7% 19%);">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <div style="display:flex;align-items:center;gap:8px;font-size:17px;font-weight:900;color:#C42B1C;letter-spacing:0.08em;">
              <span style="width:10px;height:10px;border-radius:50%;background:#C42B1C;"></span>${E.esc(p.eyebrow)}
            </div>
            <div style="background:#171A21;color:#FAF5E6;padding:6px 18px;border-radius:999px;font-size:15px;font-weight:800;">${E.esc(p.badge)}</div>
          </div>
          <div class="pop-black" style="font-size:44px;line-height:1.08;">
            <div>${E.esc(p.h1)}</div>
            <span style="position:relative;display:inline-block;padding:2px 10px 0 4px;z-index:1;">
              <span id="pe2Hl" style="position:absolute;left:-2px;bottom:4px;height:82%;width:0%;background:${E.esc(p.accent)};border-radius:6px;transform:rotate(-0.8deg);z-index:-1;"></span>
              <span>${E.esc(p.h2)}</span>
            </span>
          </div>
          <div class="pop-bold" style="font-size:22px;color:#353B47;margin-top:10px;margin-bottom:8px;">${E.esc(p.sub)}</div>
          <svg width="310" height="12" viewBox="0 0 310 12" fill="none">
            <path id="pe2Ink" d="M 3 7 Q 100 2, 200 6 T 306 5" stroke="#D13624" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="320" stroke-dashoffset="320"/>
          </svg>
        </div>
      `;
      root.appendChild(wrap);
      const hl = wrap.querySelector("#pe2Hl"), ink = wrap.querySelector("#pe2Ink");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -36, fromScale: 0.84, baseRot: -1.3, fromRot: -4.5, exitRot: 2.8 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        hl.style.width = `${(E.easeOutCubic(E.prog(t, 0.22, 0.44)) * 102).toFixed(1)}%`;
        ink.style.strokeDashoffset = (320 * (1 - E.easeOutCubic(E.prog(t, 0.40, 0.42)))).toFixed(1);
      };
    }
  });

  // PE03: Sticky Post-It Pop (Tilted sticky note with pushpin drop & handwritten Kalam text)
  E.register("PE03_sticky_postit_pop", {
    meta: {
      category: "paper_editorial",
      name: "Sticky Post-It Note",
      desc: "Tilted yellow/lime post-it note with pushpin drop-in and handwritten Kalam typography.",
      defaultSize: [1080, 360],
      defaultY: 405,
      sfx: "pop_dry.wav"
    },
    defaults: {
      tag: "REMINDER",
      note: "Pehle Audio Clean Karo, Phir Captions!",
      author: "— Editor Rule #1",
      bg: "#FEF08A",
      pinColor: "#EF4444"
    },
    render(root, p) {
      const note = document.createElement("div");
      note.style.cssText = `
        width:760px;background:linear-gradient(145deg, ${E.esc(p.bg)} 0%, #FDE047 100%);
        padding:34px 38px 28px;color:#18181B;position:relative;border-radius:4px 4px 28px 4px;
        box-shadow:0 22px 45px rgba(0,0,0,0.42), inset 0 -18px 26px rgba(0,0,0,0.06);
      `;
      note.innerHTML = `
        <div id="pin" style="position:absolute;top:-14px;left:50%;transform:translateX(-50%);
             width:32px;height:32px;border-radius:50%;background:radial-gradient(circle at 35% 30%, #FCA5A5, ${E.esc(p.pinColor)});
             border:3px solid #7F1D1D;box-shadow:0 6px 10px rgba(0,0,0,0.35);"></div>
        <div style="font-size:17px;font-weight:900;letter-spacing:0.12em;color:#B91C1C;margin-bottom:8px;">${E.esc(p.tag)}</div>
        <div class="kalam" style="font-size:40px;line-height:1.18;font-weight:700;">${E.esc(p.note)}</div>
        <div class="kalam" style="font-size:24px;color:#52525B;text-align:right;margin-top:8px;">${E.esc(p.author)}</div>
      `;
      root.appendChild(note);
      const pin = note.querySelector("#pin");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -45, fromScale: 0.85, baseRot: -2.2, fromRot: -6 });
        note.style.transform = m.transform;
        note.style.opacity = m.op;
        const pPin = E.easeOutBack(E.prog(t, 0.14, 0.25), 2.2);
        pin.style.transform = `translateX(-50%) scale(${0.5 + 0.5 * pPin}) translateY(${(1 - pPin) * -24}px)`;
      };
    }
  });

  // PE04: Polaroid Flash Card (Polaroid frame tilting in with camera flash brightness burst)
  E.register("PE04_polaroid_frame", {
    meta: {
      category: "paper_editorial",
      name: "Polaroid Flash Cutout",
      desc: "Instant Polaroid frame with dark matte inner screen, Kalam caption and camera flash pulse.",
      defaultSize: [1080, 410],
      defaultY: 400,
      sfx: "camera_shutter.wav"
    },
    defaults: {
      headline: "DAY 01 -> DAY 30",
      stat: "+1.2M VIEWS",
      caption: "Sirf 1 consistent format...",
      accent: "#D4FF00"
    },
    render(root, p) {
      const pol = document.createElement("div");
      pol.style.cssText = `
        width:740px;background:#F8FAFC;padding:22px 22px 26px;border-radius:10px;
        box-shadow:0 26px 55px rgba(0,0,0,0.55);color:#0F172A;position:relative;
      `;
      pol.innerHTML = `
        <div style="background:#0F172A;border-radius:6px;padding:26px 28px;color:#FFF;position:relative;overflow:hidden;">
          <div style="font-size:18px;font-weight:800;letter-spacing:0.1em;color:#94A3B8;margin-bottom:6px;">${E.esc(p.headline)}</div>
          <div class="pop-black" style="font-size:52px;color:${E.esc(p.accent)};line-height:1.05;">${E.esc(p.stat)}</div>
          <div id="flash" style="position:absolute;inset:0;background:#FFF;opacity:0;pointer-events:none;"></div>
        </div>
        <div class="kalam" style="font-size:32px;color:#1E293B;text-align:center;margin-top:16px;">${E.esc(p.caption)}</div>
      `;
      root.appendChild(pol);
      const flash = pol.querySelector("#flash");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 42, fromScale: 0.85, baseRot: 2.0, fromRot: -5 });
        pol.style.transform = m.transform;
        pol.style.opacity = m.op;
        const fl = E.clamp(1 - Math.abs(t - 0.18) / 0.18, 0, 1);
        flash.style.opacity = (fl * 0.85).toFixed(2);
      };
    }
  });

  // PE05: Red Ink Stamp (Editorial card where bold ink stamp slams down with micro-shake)
  E.register("PE05_red_ink_stamp", {
    meta: {
      category: "paper_editorial",
      name: "Red Ink Stamp",
      desc: "Editorial kraft/cream card where a bold rotated ink stamp slams down mid-beat.",
      defaultSize: [1080, 350],
      defaultY: 405,
      sfx: "sub_impact.wav",
      sfxCues: [
        { offset: 0.0, file: "paper_flick.wav", gain_db: -11 },
        { offset: 0.38, file: "sub_impact.wav", gain_db: -7 }
      ]
    },
    defaults: {
      title: "Copy-Paste AI Prompts",
      sub: "Bina customization ke quality gir jaati hai",
      stamp: "REJECTED",
      stampColor: "#DC2626",
      stampAt: 0.38
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:#FAF5E6;border:3px solid #D6CBB3;border-radius:18px;
        padding:28px 34px;color:#18181B;position:relative;box-shadow:0 22px 48px rgba(0,0,0,0.45);
      `;
      card.innerHTML = `
        <div style="max-width:620px;">
          <div style="font-size:16px;font-weight:900;letter-spacing:0.12em;color:#78716C;margin-bottom:8px;">AUDIT VERDICT</div>
          <div class="pop-black" style="font-size:38px;line-height:1.12;">${E.esc(p.title)}</div>
          <div class="pop-bold" style="font-size:22px;color:#57534E;margin-top:8px;">${E.esc(p.sub)}</div>
        </div>
        <div id="stamp" class="archivo" style="position:absolute;right:34px;top:50%;
             border:6px solid ${E.esc(p.stampColor)};color:${E.esc(p.stampColor)};
             padding:10px 24px;border-radius:14px;font-size:36px;letter-spacing:0.06em;opacity:0;
             background:rgba(250,245,230,0.85);">
          ${E.esc(p.stamp)}
        </div>
      `;
      root.appendChild(card);
      const st = card.querySelector("#stamp");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 28, fromScale: 0.9 });
        const slamT = Number(p.stampAt ?? 0.38);
        const sp = E.prog(t, slamT, 0.20);
        const shake = (t >= slamT + 0.12 && t <= slamT + 0.36) ? Math.sin((t - slamT) * 70) * 6 * (1 - (t - slamT - 0.12) / 0.24) : 0;
        card.style.transform = `${m.transform} translate(${shake.toFixed(1)}px, ${(shake * 0.5).toFixed(1)}px)`;
        card.style.opacity = m.op;
        const sc = 2.4 - 1.4 * E.easeOutExpo(sp);
        st.style.opacity = sp > 0 ? E.clamp(sp * 3, 0, 0.95) : 0;
        st.style.transform = `translateY(-50%) rotate(-12deg) scale(${sc.toFixed(3)})`;
      };
    }
  });

  // PE06: News Clipping (Newspaper editorial box with RozhaOne serif headline + lime highlight)
  E.register("PE06_news_clipping", {
    meta: {
      category: "paper_editorial",
      name: "News Article Clipping",
      desc: "Editorial newspaper/magazine cutout with bold headline and animated underline.",
      defaultSize: [1080, 360],
      defaultY: 405,
      sfx: "paper_flip.wav"
    },
    defaults: {
      masthead: "THE AI CHRONICLE • 2026",
      headline: "Short-Form Creators Shift to Local Pipelines",
      stat: "ZERO WATERMARK • 4K READY",
      accent: "#D4FF00"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:#F4F1EA;border:3px solid #1C1917;padding:24px 32px;color:#1C1917;
        box-shadow:10px 10px 0 rgba(0,0,0,0.65);border-radius:10px;
      `;
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #1C1917;padding-bottom:10px;margin-bottom:14px;">
          <span class="mono" style="font-size:17px;font-weight:800;letter-spacing:0.1em;">${E.esc(p.masthead)}</span>
          <span style="background:#1C1917;color:#F4F1EA;padding:4px 12px;font-size:14px;font-weight:800;">EXCLUSIVE</span>
        </div>
        <div class="pop-black" style="font-size:38px;line-height:1.15;margin-bottom:12px;">${E.esc(p.headline)}</div>
        <div style="position:relative;display:inline-block;padding:4px 10px;z-index:1;">
          <div id="ncBar" style="position:absolute;inset:0;width:0%;background:${E.esc(p.accent)};z-index:-1;"></div>
          <span class="mono" style="font-size:20px;font-weight:900;">${E.esc(p.stat)}</span>
        </div>
      `;
      root.appendChild(card);
      const bar = card.querySelector("#ncBar");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 34, fromScale: 0.88, baseRot: 0.7 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        bar.style.width = `${(E.easeOutCubic(E.prog(t, 0.30, 0.45)) * 100).toFixed(1)}%`;
      };
    }
  });

  // PE07: Blueprint Sketch (Engineering blueprint grid card with self-drawing SVG frame & dimension callout)
  E.register("PE07_blueprint_sketch", {
    meta: {
      category: "paper_editorial",
      name: "Blueprint Schematic",
      desc: "Technical blueprint grid card with dashed dimension lines and animated outline.",
      defaultSize: [1080, 340],
      defaultY: 405,
      sfx: "ui_tone.wav"
    },
    defaults: {
      code: "FIG 2.4 // ARCHITECTURE",
      title: "1080x1920 SAFE LAYOUT",
      dim: "Y: 285px — 1635px",
      accent: "#D4FF00"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background-color:#0B2545;
        background-image:linear-gradient(rgba(255,255,255,0.12) 1px, transparent 1px),
                         linear-gradient(90deg, rgba(255,255,255,0.12) 1px, transparent 1px);
        background-size:26px 26px;border:3px solid #7DD3FC;border-radius:14px;
        padding:26px 32px;color:#FFF;box-shadow:0 22px 50px rgba(0,0,0,0.55);position:relative;
      `;
      card.innerHTML = `
        <div class="mono" style="font-size:17px;color:#7DD3FC;letter-spacing:0.1em;margin-bottom:8px;">${E.esc(p.code)}</div>
        <div class="pop-black" style="font-size:38px;margin-bottom:14px;">${E.esc(p.title)}</div>
        <div style="display:flex;align-items:center;gap:16px;">
          <div id="bpLine" style="height:3px;width:0%;background:${E.esc(p.accent)};position:relative;"></div>
          <div class="mono" style="font-size:20px;font-weight:800;color:${E.esc(p.accent)};white-space:nowrap;">${E.esc(p.dim)}</div>
        </div>
      `;
      root.appendChild(card);
      const line = card.querySelector("#bpLine");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 30, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        line.style.width = `${(E.easeOutCubic(E.prog(t, 0.25, 0.45)) * 58).toFixed(1)}%`;
      };
    }
  });
})();
