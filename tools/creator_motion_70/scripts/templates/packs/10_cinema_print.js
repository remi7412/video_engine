/* Category 10: Cinema Noir, Finance & Retro Print (CN01 - CN07) */
(function () {
  const E = window.EngineCore;

  // CN01: Luxury Gold Title Card
  E.register("CN01_luxury_gold_title", {
    meta: {
      category: "cinema_print",
      name: "Luxury Gold Title",
      desc: "Deep obsidian cinema card with champagne gold double-border and expanding serif title.",
      defaultSize: [1080, 320],
      defaultY: 405,
      sfx: "whoosh_cinematic.wav"
    },
    defaults: {
      theme: "luxury_noir",
      eyebrow: "CHAPTER ONE",
      title: "THE QUIET EDGE",
      sub: "Cinema Aesthetics • Zero Clutter"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const outer = document.createElement("div");
      outer.style.cssText = `
        width:900px;background:#09090B;border:2px solid ${th.accent};border-radius:16px;
        padding:8px;box-shadow:0 28px 65px rgba(0,0,0,0.8);
      `;
      outer.innerHTML = `
        <div style="border:1px solid ${E.hexAlpha(th.accent, 0.45)};border-radius:10px;padding:24px 32px;text-align:center;">
          <div class="mono" style="font-size:16px;letter-spacing:0.25em;color:${th.accent};margin-bottom:8px;">${E.esc(p.eyebrow)}</div>
          <div id="lgTitle" class="rozha" style="font-size:58px;color:#FAF7F0;line-height:1.05;letter-spacing:0.04em;">${E.esc(p.title)}</div>
          <div style="font-size:18px;color:#A8A29E;margin-top:8px;letter-spacing:0.12em;">${E.esc(p.sub)}</div>
        </div>
      `;
      root.appendChild(outer);
      const title = outer.querySelector("#lgTitle");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 22, fromScale: 0.94, overshoot: 1.0 });
        outer.style.transform = m.transform;
        outer.style.opacity = m.op;
        const track = E.easeOutCubic(E.prog(t, 0.10, 0.85));
        title.style.letterSpacing = `${(0.02 + track * 0.08).toFixed(3)}em`;
      };
    }
  });

  // CN02: Stock / Finance Ticker Card
  E.register("CN02_stock_ticker_card", {
    meta: {
      category: "cinema_print",
      name: "Finance Ticker Card",
      desc: "Wall Street navy finance card with green/red change badge and live candlestick bars.",
      defaultSize: [1080, 320],
      defaultY: 405,
      sfx: "coin_win.wav"
    },
    defaults: {
      theme: "finance_pro",
      symbol: "CREATOR ROI",
      price: "₹1,45,000",
      change: "▲ +24.8%",
      up: true
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const badgeCol = p.up === false ? "#EF4444" : "#22C55E";
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:#0B192C;border:2px solid rgba(56,189,248,0.38);border-radius:24px;
        padding:24px 32px;color:#F8FAFC;box-shadow:${th.shadow};
        display:flex;align-items:center;justify-content:space-between;gap:24px;
      `;
      const heights = [36, 52, 44, 68, 58, 86, 98];
      card.innerHTML = `
        <div>
          <div class="mono" style="font-size:17px;color:#94A3B8;letter-spacing:0.12em;margin-bottom:6px;">${E.esc(p.symbol)}</div>
          <div style="display:flex;align-items:center;gap:18px;">
            <span class="outfit" style="font-size:52px;font-weight:900;">${E.esc(p.price)}</span>
            <span style="background:${E.hexAlpha(badgeCol, 0.18)};border:2px solid ${badgeCol};color:${badgeCol};
                  padding:7px 18px;border-radius:999px;font-size:21px;font-weight:900;">${E.esc(p.change)}</span>
          </div>
        </div>
        <div style="display:flex;align-items:flex-end;gap:10px;height:104px;padding:8px 14px;background:rgba(255,255,255,0.04);border-radius:16px;">
          ${heights.map((h, i) => `
            <div class="stBar" data-h="${h}" style="width:18px;height:0px;border-radius:6px;background:${i >= 5 ? badgeCol : "#38BDF8"};"></div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const bars = card.querySelectorAll(".stBar");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        bars.forEach((b, i) => {
          const bp = E.easeOutCubic(E.prog(t, 0.16 + i * 0.08, 0.35));
          b.style.height = `${(Number(b.dataset.h) * bp).toFixed(1)}px`;
        });
      };
    }
  });

  // CN03: Cinema Letterbox Quote
  E.register("CN03_cinema_letterbox_quote", {
    meta: {
      category: "cinema_print",
      name: "Cinema Noir Quote",
      desc: "Moody widescreen film quote card with warm amber spotlight glow and serif type.",
      defaultSize: [1080, 320],
      defaultY: 1140,
      sfx: "sub_impact.wav"
    },
    defaults: {
      theme: "luxury_noir",
      quote: "Raat bhar baith ke edit mat karo — system banao.",
      tag: "CINEMA CUT // 01"
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:940px;background:radial-gradient(circle at 50% 0%, rgba(245,158,11,0.22), rgba(9,9,11,0.96) 72%);
        border-top:2px solid rgba(245,196,81,0.6);border-bottom:2px solid rgba(245,196,81,0.6);
        padding:26px 40px;color:#FAF7F0;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,0.85);
      `;
      card.innerHTML = `
        <div class="mono" style="font-size:15px;letter-spacing:0.22em;color:#F5C451;margin-bottom:10px;">${E.esc(p.tag)}</div>
        <div class="rozha" style="font-size:40px;line-height:1.22;">“${E.esc(p.quote)}”</div>
      `;
      root.appendChild(card);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 20, fromScale: 0.96, overshoot: 1.0 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
      };
    }
  });

  // CN04: Retro Thermal Receipt Slip
  E.register("CN04_retro_receipt_slip", {
    meta: {
      category: "cinema_print",
      name: "Thermal Paper Receipt",
      desc: "Printed thermal paper receipt with serrated edges, itemized lines, and bold total.",
      defaultSize: [1080, 400],
      defaultY: 400,
      sfx: "paper_flip.wav"
    },
    defaults: {
      theme: "warm_editorial",
      store: "AI STUDIO RECEIPT",
      items: [
        { name: "SILENCE CUT + DENOISE", price: "₹0" },
        { name: "NEON CAPTIONS", price: "₹0" },
        { name: "70 MOTION PRESETS", price: "₹0" }
      ],
      total: "FREE / LOCAL"
    },
    render(root, p) {
      const wrap = document.createElement("div");
      wrap.style.cssText = `
        width:780px;background:#FBF9F2;color:#1C1917;padding:26px 34px;
        box-shadow:0 22px 50px rgba(0,0,0,0.48);border-radius:6px;
        border-top:6px dashed #D6CBB3;border-bottom:6px dashed #D6CBB3;
      `;
      const items = (p.items || []).slice(0, 3);
      wrap.innerHTML = `
        <div class="mono" style="text-align:center;font-size:21px;font-weight:900;letter-spacing:0.12em;border-bottom:2px dashed #A8A29E;padding-bottom:10px;margin-bottom:12px;">
          ${E.esc(p.store)}
        </div>
        <div class="mono" style="display:flex;flex-direction:column;gap:8px;font-size:21px;font-weight:700;">
          ${items.map((it) => `
            <div class="rcRow" style="display:flex;justify-content:space-between;opacity:0;">
              <span>${E.esc(it.name)}</span><span>${E.esc(it.price)}</span>
            </div>
          `).join("")}
        </div>
        <div class="mono" style="display:flex;justify-content:space-between;align-items:center;border-top:2px solid #1C1917;margin-top:14px;padding-top:12px;font-size:25px;font-weight:900;">
          <span>TOTAL COST</span>
          <span style="background:#D97706;color:#FFF;padding:4px 14px;border-radius:6px;">${E.esc(p.total)}</span>
        </div>
      `;
      root.appendChild(wrap);
      const rows = wrap.querySelectorAll(".rcRow");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -45, fromScale: 0.92, baseRot: -1.0 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        rows.forEach((r, i) => {
          r.style.opacity = E.clamp(E.prog(t, 0.18 + i * 0.2, 0.2) * 2, 0, 1);
        });
      };
    }
  });

  // CN05: Podcast Studio Waveform (Warm Espresso & Gold)
  E.register("CN05_podcast_waveform_gold", {
    meta: {
      category: "cinema_print",
      name: "Podcast Gold Waveform",
      desc: "Warm luxury espresso-and-gold podcast quote card with live oscillating voice wave.",
      defaultSize: [1080, 320],
      defaultY: 1140,
      sfx: "ui_chime_rise.wav"
    },
    defaults: {
      theme: "luxury_noir",
      show: "CREATOR PODCAST • EP 14",
      quote: "Consistency beats viral luck."
    },
    render(root, p) {
      const card = document.createElement("div");
      card.style.cssText = `
        width:920px;background:linear-gradient(145deg,#1C140D,#0F0B08);
        border:2px solid rgba(245,196,81,0.5);border-radius:26px;padding:22px 30px;color:#FAF7F0;
        box-shadow:0 24px 55px rgba(0,0,0,0.72);
      `;
      const bars = Array.from({ length: 24 }, () => `<div class="pwBar" style="flex:1;height:10px;background:#F5C451;border-radius:99px;"></div>`).join("");
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
          <span class="mono" style="font-size:15px;font-weight:800;color:#F5C451;letter-spacing:0.1em;">${E.esc(p.show)}</span>
          <span style="display:inline-flex;align-items:center;gap:6px;font-size:15px;color:#D6D3D1;">${E.icon("mic", "#F5C451", 18)} LIVE CLIP</span>
        </div>
        <div class="pop-black" style="font-size:33px;margin-bottom:14px;">“${E.esc(p.quote)}”</div>
        <div style="height:44px;display:flex;align-items:center;gap:7px;">${bars}</div>
      `;
      root.appendChild(card);
      const pwBars = card.querySelectorAll(".pwBar");
      return (t, dur, lvl = 0.5) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const amp = 0.35 + lvl * 0.85;
        pwBars.forEach((b, i) => {
          const w = 0.5 + 0.5 * Math.sin(t * 10 + i * 0.65) * Math.sin(t * 3.7 + i * 0.25);
          b.style.height = `${Math.min(42, 6 + w * 34 * amp).toFixed(1)}px`;
        });
      };
    }
  });

  // CN06: Vintage Ticket Stub
  E.register("CN06_vintage_ticket_stub", {
    meta: {
      category: "cinema_print",
      name: "Vintage Ticket Stub",
      desc: "Perforated retro ticket pass with dashed tear seam and crisp admission tag.",
      defaultSize: [1080, 310],
      defaultY: 405,
      sfx: "paper_flick.wav"
    },
    defaults: {
      theme: "warm_editorial",
      pass: "ALL ACCESS PASS",
      title: "70+ MOTION TEMPLATES",
      serial: "NO. 0070"
    },
    render(root, p) {
      const th = E.theme(p, "warm_editorial");
      const stub = document.createElement("div");
      stub.style.cssText = `
        width:900px;background:#FAF5E8;border:3px solid #1C1917;border-radius:20px;color:#1C1917;
        display:flex;align-items:stretch;overflow:hidden;box-shadow:0 22px 48px rgba(0,0,0,0.45);
      `;
      stub.innerHTML = `
        <div style="flex:1;padding:22px 30px;">
          <div class="mono" style="font-size:16px;font-weight:900;letter-spacing:0.14em;color:#C2410C;margin-bottom:6px;">${E.esc(p.pass)}</div>
          <div class="pop-black" style="font-size:38px;line-height:1.1;">${E.esc(p.title)}</div>
        </div>
        <div style="width:220px;background:#C2410C;color:#FAF5E8;border-left:4px dashed #1C1917;padding:20px;
             display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;">
          ${E.icon("star", "#FEF3C7", 34)}
          <div class="mono" style="font-size:21px;font-weight:900;margin-top:8px;">${E.esc(p.serial)}</div>
        </div>
      `;
      root.appendChild(stub);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.88, baseRot: -1.4, fromRot: -4 });
        stub.style.transform = m.transform;
        stub.style.opacity = m.op;
      };
    }
  });

  // CN07: Soft 3D Clay Pill
  E.register("CN07_3d_clay_pill", {
    meta: {
      category: "cinema_print",
      name: "3D Pastel Clay Card",
      desc: "Puffy 3D claymorphic pastel card with soft inner highlights and friendly rounded typography.",
      defaultSize: [1080, 320],
      defaultY: 405,
      sfx: "pop_bubble.wav"
    },
    defaults: {
      theme: "lavender_soft",
      badge: "SOFT CLAY UI",
      title: "Fun & Friendly Explainable Cards!",
      sub: "Perfect for EdTech, Lifestyle & Creators"
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const clay = document.createElement("div");
      clay.style.cssText = `
        width:900px;background:linear-gradient(145deg,#F3E8FF,#E9D5FF);border-radius:36px;padding:26px 34px;
        color:#3B0764;display:flex;align-items:center;justify-content:space-between;gap:24px;
        box-shadow:0 24px 48px rgba(59,7,100,0.28), inset 0 8px 14px rgba(255,255,255,0.85), inset 0 -10px 18px rgba(126,34,206,0.18);
      `;
      clay.innerHTML = `
        <div>
          <span style="display:inline-block;background:#7C3AED;color:#FFF;padding:6px 18px;border-radius:999px;font-size:16px;font-weight:900;
                box-shadow:0 6px 14px rgba(124,58,237,0.35);margin-bottom:10px;">${E.esc(p.badge)}</span>
          <div style="font-family:'Rubik',sans-serif;font-size:36px;font-weight:800;line-height:1.15;">${E.esc(p.title)}</div>
          <div style="font-family:'Rubik',sans-serif;font-size:21px;color:#6B21A8;font-weight:600;margin-top:6px;">${E.esc(p.sub)}</div>
        </div>
        <div id="clayStar" style="width:86px;height:86px;border-radius:26px;background:linear-gradient(145deg,#F472B6,#EC4899);
             display:flex;align-items:center;justify-content:center;flex-shrink:0;
             box-shadow:0 12px 24px rgba(236,72,153,0.38), inset 0 6px 10px rgba(255,255,255,0.5);">
          ${E.icon("star", "#FFF", 42)}
        </div>
      `;
      root.appendChild(clay);
      const star = clay.querySelector("#clayStar");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.82, overshoot: 1.8 });
        clay.style.transform = m.transform;
        clay.style.opacity = m.op;
        star.style.transform = `rotate(${(Math.sin(t * 3.5) * 10).toFixed(1)}deg) scale(${(1 + 0.06 * Math.sin(t * 5)).toFixed(3)})`;
      };
    }
  });
})();
