/* Category 5: Social, Chat & Notifications (SC01 - SC07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // SC01: WhatsApp Chat Duo
  E.register("SC01_whatsapp_chat_duo", {
    meta: {
      category: "social_chat",
      name: "WhatsApp Chat Duo",
      desc: "Two-message chat bubble exchange popping sequentially with animated read ticks.",
      defaultSize: [1080, 340],
      defaultY: 405,
      sfx: "notify_message.wav"
    },
    defaults: {
      theme: "mint_ugc",
      inText: "Bhai, ye animation skill kaise banayi?",
      outText: "Sirf 1 command + 70 presets ready!",
      time: "11:42 PM"
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const box = document.createElement("div");
      box.style.cssText = `width:880px;display:flex;flex-direction:column;gap:14px;`;
      const inBg = th.isDark ? "#1F2937" : "#FFFFFF";
      const inFg = th.isDark ? "#F8FAFC" : "#0F172A";
      box.innerHTML = `
        <div id="waIn" style="align-self:flex-start;max-width:740px;background:${inBg};color:${inFg};
             border:2px solid ${th.borderSubtle};border-radius:22px 22px 22px 4px;
             padding:18px 26px;box-shadow:0 16px 36px rgba(0,0,0,0.22);opacity:0;">
          <div class="pop-bold" style="font-size:28px;line-height:1.22;">${E.esc(p.inText)}</div>
        </div>
        <div id="waOut" style="align-self:flex-end;max-width:740px;background:${th.accent};color:${th.accentText};
             border:2px solid rgba(0,0,0,0.12);border-radius:22px 22px 4px 22px;
             padding:18px 26px;box-shadow:0 16px 36px rgba(0,0,0,0.22);opacity:0;">
          <div class="pop-black" style="font-size:29px;line-height:1.22;">${E.esc(p.outText)}</div>
          <div style="display:flex;justify-content:flex-end;align-items:center;gap:6px;margin-top:6px;font-size:15px;font-weight:800;">
            <span>${E.esc(p.time)}</span>
            <span id="waTicks" style="color:#0284C7;font-weight:900;opacity:0;">✓✓</span>
          </div>
        </div>
      `;
      root.appendChild(box);
      const inB = box.querySelector("#waIn"), outB = box.querySelector("#waOut"), ticks = box.querySelector("#waTicks");
      return (t, dur) => {
        const exitP = t >= dur - 0.22 ? E.easeInCubic(E.prog(t, dur - 0.22, 0.22)) : 0;
        const p1 = E.easeOutBack(E.prog(t, 0.0, 0.30), 1.6);
        const p2 = E.easeOutBack(E.prog(t, 0.42, 0.32), 1.7);
        inB.style.opacity = E.clamp(p1 * 2.5, 0, 1) * (1 - exitP);
        inB.style.transform = `translateX(${(1 - p1) * -45}px) scale(${0.9 + 0.1 * p1 - exitP * 0.1})`;
        outB.style.opacity = E.clamp(p2 * 2.5, 0, 1) * (1 - exitP);
        outB.style.transform = `translateX(${(1 - p2) * 45}px) scale(${0.9 + 0.1 * p2 - exitP * 0.1})`;
        ticks.style.opacity = t > 0.85 ? "1" : "0.35";
      };
    }
  });

  // SC02: IG DM Notification
  E.register("SC02_ig_dm_notification", {
    meta: {
      category: "social_chat",
      name: "IG DM Notification",
      desc: "iOS/Instagram push notification banner sliding in with unread badge.",
      defaultSize: [1080, 260],
      defaultY: 315,
      sfx: "notify_double_ping.wav"
    },
    defaults: {
      theme: "clean_apple",
      app: "INSTAGRAM DM",
      sender: "client_agency",
      message: "Link bhejo bhai, setup karwana hai!",
      time: "now"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:930px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:18px 26px;color:${th.text};display:flex;align-items:center;gap:20px;
        box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="width:66px;height:66px;border-radius:18px;background:linear-gradient(135deg, #F59E0B, #EC4899, #8B5CF6);
             display:flex;align-items:center;justify-content:center;flex-shrink:0;">
          ${E.icon("send", "#FFF", 30)}
        </div>
        <div style="flex:1;min-width:0;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
            <span style="font-size:15px;font-weight:800;letter-spacing:0.08em;color:${th.accent};">${E.esc(p.app)} • ${E.esc(p.sender)}</span>
            <span style="font-size:15px;color:${th.textMuted};font-weight:700;">${E.esc(p.time)}</span>
          </div>
          <div class="pop-bold" style="font-size:27px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${E.esc(p.message)}</div>
        </div>
        <div id="unreadDot" style="width:16px;height:16px;border-radius:50%;background:${th.accent};flex-shrink:0;"></div>
      `;
      root.appendChild(card);
      const dot = card.querySelector("#unreadDot");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: -55, fromScale: 0.94, exitY: -45 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        dot.style.transform = `scale(${(1 + 0.25 * Math.sin(t * 9)).toFixed(2)})`;
      };
    }
  });

  // SC03: YouTube Subscribe Pill
  E.register("SC03_yt_subscribe_pill", {
    meta: {
      category: "social_chat",
      name: "Subscribe & Bell Click",
      desc: "Creator channel bar with animated pointer clicking SUBSCRIBE into SUBSCRIBED + bell ring.",
      defaultSize: [1080, 290],
      defaultY: 1180,
      sfx: "click_mouse.wav",
      sfxCues: [
        { offset: 0.0, file: "swish_fast.wav", gain_db: -12 },
        { offset: 0.85, file: "click_mouse.wav", gain_db: -8 },
        { offset: 0.98, file: "notify_bell_bright.wav", gain_db: -11 }
      ]
    },
    defaults: {
      theme: "clean_apple",
      channel: "akshayjoshi",
      subs: "120K+ Creators",
      beforeBtn: "SUBSCRIBE",
      afterBtn: "SUBSCRIBED"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};
        border-radius:999px;padding:16px 26px;color:${th.text};position:relative;
        display:flex;align-items:center;justify-content:space-between;box-shadow:${th.shadow};
      `;
      const init = (p.channel || "C")[0].toUpperCase();
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:16px;">
          <div style="width:66px;height:66px;border-radius:50%;background:${th.accent};color:${th.accentText};
               display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;">${E.esc(init)}</div>
          <div>
            <div class="pop-black" style="font-size:29px;">${E.esc(p.channel)}</div>
            <div style="font-size:18px;color:${th.textMuted};font-weight:700;">${E.esc(p.subs)}</div>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:12px;position:relative;">
          <div id="subBtn" style="background:#EF4444;color:#FFF;padding:14px 28px;border-radius:999px;font-size:21px;font-weight:900;">
            ${E.esc(p.beforeBtn)}
          </div>
          <div id="bell" style="width:52px;height:52px;border-radius:50%;background:${th.surfaceAlt};
               display:flex;align-items:center;justify-content:center;opacity:0.4;">
            ${E.icon("bell", th.text, 26)}
          </div>
          <div id="cur" style="position:absolute;right:85px;bottom:-18px;pointer-events:none;">
            ${E.icon("cursor", "#FFF", 36)}
          </div>
        </div>
      `;
      root.appendChild(card);
      const btn = card.querySelector("#subBtn"), bell = card.querySelector("#bell"), cur = card.querySelector("#cur");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const clickAt = Math.min(0.85, dur * 0.45);
        const moveP = E.easeOutCubic(E.prog(t, 0.15, clickAt - 0.15));
        const clicked = t >= clickAt;
        const press = (t >= clickAt && t <= clickAt + 0.14) ? 0.88 : 1.0;
        cur.style.transform = `translate(${((1 - moveP) * 55).toFixed(1)}px, ${((1 - moveP) * 32).toFixed(1)}px) scale(${press})`;
        cur.style.opacity = E.clamp(1 - E.prog(t, clickAt + 0.65, 0.25), 0, 1);
        btn.style.background = clicked ? th.surfaceAlt : "#EF4444";
        btn.style.color = clicked ? th.accent : "#FFF";
        btn.style.border = clicked ? `2px solid ${th.accent}` : "2px solid transparent";
        btn.textContent = clicked ? p.afterBtn : p.beforeBtn;
        btn.style.transform = `scale(${press})`;
        bell.style.opacity = clicked ? "1" : "0.35";
        const ring = clicked && t < clickAt + 0.7 ? Math.sin((t - clickAt) * 36) * 20 * (1 - (t - clickAt) / 0.7) : 0;
        bell.style.transform = `rotate(${ring.toFixed(1)}deg)`;
      };
    }
  });

  // SC04: IG Comment Pop
  E.register("SC04_ig_comment_pop", {
    meta: {
      category: "social_chat",
      name: "IG Comment Card",
      desc: "Instagram comment popup with profile ring, comment text, and bouncing heart like.",
      defaultSize: [1080, 310],
      defaultY: 410,
      sfx: "pop_crisp.wav"
    },
    defaults: {
      theme: "sunset_pop",
      user: "@rahul_edits",
      comment: "Bhai ye preset pack link dedo pls!",
      likes: "2.4K"
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};
        border-radius:24px;padding:20px 28px;color:${th.text};display:flex;align-items:center;justify-content:space-between;gap:20px;
        box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:18px;flex:1;">
          <div style="width:66px;height:66px;border-radius:50%;padding:3px;background:linear-gradient(45deg,#F59E0B,#EC4899);flex-shrink:0;">
            <div style="width:100%;height:100%;border-radius:50%;background:#111827;color:#FFF;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:900;">
              ${E.esc((p.user || "@U").replace("@", "")[0].toUpperCase())}
            </div>
          </div>
          <div>
            <div style="font-size:19px;font-weight:800;color:${th.accent};margin-bottom:4px;">${E.esc(p.user)}</div>
            <div class="pop-bold" style="font-size:28px;line-height:1.2;">${E.esc(p.comment)}</div>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex-shrink:0;">
          <div id="igHeart">${E.icon("heart", "#FF2E63", 42)}</div>
          <span style="font-size:16px;font-weight:800;color:${th.textMuted};">${E.esc(p.likes)}</span>
        </div>
      `;
      root.appendChild(card);
      const heart = card.querySelector("#igHeart");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const hp = E.easeOutBack(E.prog(t, 0.35, 0.32), 2.8);
        heart.style.transform = `scale(${(0.5 + 0.5 * hp + 0.08 * Math.sin(t * 7)).toFixed(3)})`;
      };
    }
  });

  // SC05: Like / Save / Share Engagement Bar
  E.register("SC05_like_save_bar", {
    meta: {
      category: "social_chat",
      name: "Engagement Metric Bar",
      desc: "Floating social analytics pill with Likes, Comments, Shares, and Saves counting up live.",
      defaultSize: [1080, 270],
      defaultY: 410,
      sfx: "coin_unlock.wav"
    },
    defaults: {
      theme: "lavender_soft",
      likes: 48200,
      comments: 1940,
      shares: 12500,
      saves: 31800
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const bar = document.createElement("div");
      bar.style.cssText = `
        width:920px;background:${th.surface};border:2px solid ${th.border};
        border-radius:26px;padding:22px 26px;color:${th.text};display:grid;grid-template-columns:repeat(4,1fr);gap:14px;
        box-shadow:${th.shadow};
      `;
      const items = [
        { key: "likes", icon: "heart", color: "#FF3B5C", label: "LIKES", target: Number(p.likes ?? 48200) },
        { key: "comments", icon: "comment", color: "#0EA5E9", label: "COMMENTS", target: Number(p.comments ?? 1940) },
        { key: "shares", icon: "share", color: th.accent, label: "SHARES", target: Number(p.shares ?? 12500) },
        { key: "saves", icon: "bookmark", color: th.secondary, label: "SAVES", target: Number(p.saves ?? 31800) }
      ];
      bar.innerHTML = items.map((it, idx) => `
        <div style="background:${th.surfaceAlt};border-radius:18px;padding:14px 10px;text-align:center;">
          <div style="display:flex;justify-content:center;margin-bottom:6px;">${E.icon(it.icon, it.color, 30)}</div>
          <div class="scval pop-black" data-idx="${idx}" style="font-size:31px;">0</div>
          <div style="font-size:14px;font-weight:800;color:${th.textMuted};letter-spacing:0.08em;">${it.label}</div>
        </div>
      `).join("");
      root.appendChild(bar);
      const valEls = bar.querySelectorAll(".scval");
      const fmtK = (n) => n >= 1000 ? `${(n / 1000).toFixed(1)}K` : String(Math.round(n));
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        bar.style.transform = m.transform;
        bar.style.opacity = m.op;
        const cp = E.easeOutExpo(E.prog(t, 0.16, Math.min(1.4, dur * 0.6)));
        valEls.forEach((el, idx) => { el.textContent = fmtK(items[idx].target * cp); });
      };
    }
  });

  // SC06: Search Autocomplete
  E.register("SC06_search_autocomplete", {
    meta: {
      category: "social_chat",
      name: "Search Bar Autocomplete",
      desc: "Clean search bar typing a query live and revealing top 2 autocomplete pills.",
      defaultSize: [1080, 380],
      defaultY: 400,
      sfx: "keyboard_typing.wav"
    },
    defaults: {
      theme: "clean_apple",
      query: "best ai reel editing skill",
      suggestions: ["creator_motion_70 (70 presets ready)", "neon-reel-captions (word sync)"]
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const wrap = document.createElement("div");
      wrap.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};border-radius:26px;
        box-shadow:${th.shadow};padding:18px 26px;color:${th.text};
      `;
      const sugs = (p.suggestions || []).slice(0, 2);
      wrap.innerHTML = `
        <div style="display:flex;align-items:center;gap:16px;padding-bottom:14px;border-bottom:2px solid ${th.borderSubtle};">
          ${E.icon("search", th.accent, 30)}
          <div class="pop-bold" style="font-size:29px;flex:1;">
            <span id="sqTxt"></span><span id="sqCur" style="display:inline-block;width:3px;height:28px;background:${th.accent};vertical-align:-4px;margin-left:3px;"></span>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:10px;padding-top:14px;">
          ${sugs.map((s, i) => `
            <div class="ssug" style="display:flex;align-items:center;gap:12px;padding:10px 16px;border-radius:14px;
                 background:${i === 0 ? th.accent : th.surfaceAlt};color:${i === 0 ? th.accentText : th.text};
                 border:1.5px solid ${th.borderSubtle};font-size:22px;font-weight:800;opacity:0;">
              ${E.icon("spark", i === 0 ? th.accentText : th.accent, 20)} <span>${E.esc(s)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(wrap);
      const qEl = wrap.querySelector("#sqTxt"), cur = wrap.querySelector("#sqCur"), sugEls = wrap.querySelectorAll(".ssug");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        qEl.textContent = E.typeSlice(p.query, E.prog(t, 0.14, 0.75));
        cur.style.opacity = E.blink(t, 2.2) ? "1" : "0";
        sugEls.forEach((el, idx) => {
          const sp = E.easeOutBack(E.prog(t, 0.65 + idx * 0.22, 0.28), 1.5);
          el.style.opacity = E.clamp(sp * 2, 0, 1);
          el.style.transform = `translateY(${(1 - sp) * 14}px)`;
        });
      };
    }
  });

  // SC07: Story Poll Card
  E.register("SC07_story_poll_card", {
    meta: {
      category: "social_chat",
      name: "IG Story Poll Sticker",
      desc: "Interactive Story poll card with animated filling percentage bars.",
      defaultSize: [1080, 360],
      defaultY: 405,
      sfx: "pop_bubble.wav"
    },
    defaults: {
      theme: "sunset_pop",
      question: "YE SKILL CHAHIYE?",
      optA: "HAAN BHAI! 🔥",
      pctA: 92,
      optB: "ABHI NAHI",
      pctB: 8
    },
    render(root, p) {
      const th = E.theme(p, "sunset_pop");
      const card = document.createElement("div");
      card.style.cssText = `
        width:860px;background:#FFFFFF;border-radius:26px;overflow:hidden;
        box-shadow:${th.shadow};border:2px solid ${th.borderSubtle};
      `;
      card.innerHTML = `
        <div class="pop-black" style="background:#0F172A;color:#FFF;padding:18px 28px;text-align:center;font-size:28px;letter-spacing:0.04em;">
          ${E.esc(p.question)}
        </div>
        <div style="padding:20px 26px;display:flex;flex-direction:column;gap:14px;">
          <div style="position:relative;height:66px;border-radius:16px;background:#F1F5F9;border:2px solid rgba(15,23,42,0.12);overflow:hidden;display:flex;align-items:center;justify-content:space-between;padding:0 22px;">
            <div id="barA" style="position:absolute;left:0;top:0;bottom:0;width:0%;background:${th.accent};"></div>
            <span class="pop-black" style="position:relative;font-size:24px;color:${th.accentText};">${E.esc(p.optA)}</span>
            <span id="txtA" class="pop-black" style="position:relative;font-size:21px;color:#0F172A;background:rgba(255,255,255,0.92);padding:4px 12px;border-radius:999px;">0%</span>
          </div>
          <div style="position:relative;height:66px;border-radius:16px;background:#F1F5F9;border:2px solid rgba(15,23,42,0.12);overflow:hidden;display:flex;align-items:center;justify-content:space-between;padding:0 22px;">
            <div id="barB" style="position:absolute;left:0;top:0;bottom:0;width:0%;background:#CBD5E1;"></div>
            <span class="pop-bold" style="position:relative;font-size:22px;color:#334155;">${E.esc(p.optB)}</span>
            <span id="txtB" class="pop-bold" style="position:relative;font-size:22px;color:#334155;">0%</span>
          </div>
        </div>
      `;
      root.appendChild(card);
      const bA = card.querySelector("#barA"), bB = card.querySelector("#barB"), tA = card.querySelector("#txtA"), tB = card.querySelector("#txtB");
      const pA = Number(p.pctA ?? 92), pB = Number(p.pctB ?? 8);
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 36, fromScale: 0.88 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const fp = E.easeOutCubic(E.prog(t, 0.35, 0.65));
        bA.style.width = `${(pA * fp).toFixed(1)}%`;
        bB.style.width = `${(pB * fp).toFixed(1)}%`;
        tA.textContent = `${Math.round(pA * fp)}%`;
        tB.textContent = `${Math.round(pB * fp)}%`;
      };
    }
  });
})();
