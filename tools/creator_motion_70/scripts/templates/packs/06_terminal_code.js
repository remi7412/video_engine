/* Category 6: Terminal, Code & Dev HUD (TC01 - TC07) — Multi-Theme */
(function () {
  const E = window.EngineCore;

  // TC01: macOS Terminal Command
  E.register("TC01_mac_terminal_cmd", {
    meta: {
      category: "terminal_code",
      name: "macOS Terminal CLI",
      desc: "Terminal window typing a CLI command with live success output lines.",
      defaultSize: [1080, 370],
      defaultY: 405,
      sfx: "typewriter_typing.wav"
    },
    defaults: {
      theme: "finance_pro",
      title: "zsh — render_motion.py",
      cmd: "python render_motion.py build beats.json",
      out1: "[OK] Loaded 70 animation presets",
      out2: "[DONE] Exported final_complete_reel.mp4"
    },
    render(root, p) {
      const th = E.theme(p, "finance_pro");
      const win = document.createElement("div");
      win.style.cssText = `
        width:940px;background:#0B0F17;border:2px solid ${th.border};border-radius:22px;
        overflow:hidden;box-shadow:${th.shadow};color:#E2E8F0;
      `;
      win.innerHTML = `
        <div style="background:#161B26;padding:12px 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(255,255,255,0.1);">
          <div style="display:flex;gap:9px;">
            <span style="width:14px;height:14px;border-radius:50%;background:#FF5F56;"></span>
            <span style="width:14px;height:14px;border-radius:50%;background:#FFBD2E;"></span>
            <span style="width:14px;height:14px;border-radius:50%;background:#27C93F;"></span>
          </div>
          <span class="mono" style="font-size:15px;color:#94A3B8;">${E.esc(p.title)}</span>
          <span style="width:45px;"></span>
        </div>
        <div class="mono" style="padding:22px 26px;font-size:23px;line-height:1.55;">
          <div>
            <span style="color:${th.accent};font-weight:800;">$</span>
            <span id="tcCmd" style="color:#FFF;margin-left:8px;"></span><span id="tcCur" style="display:inline-block;width:11px;height:22px;background:${th.accent};vertical-align:-4px;margin-left:4px;"></span>
          </div>
          <div id="tcO1" style="color:${th.secondary};margin-top:10px;opacity:0;">${E.esc(p.out1)}</div>
          <div id="tcO2" style="color:${th.accent};font-weight:800;margin-top:4px;opacity:0;">${E.esc(p.out2)}</div>
        </div>
      `;
      root.appendChild(win);
      const cmd = win.querySelector("#tcCmd"), cur = win.querySelector("#tcCur"), o1 = win.querySelector("#tcO1"), o2 = win.querySelector("#tcO2");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        win.style.transform = m.transform;
        win.style.opacity = m.op;
        const tp = E.prog(t, 0.14, Math.min(0.95, dur * 0.4));
        cmd.textContent = E.typeSlice(p.cmd, tp);
        cur.style.opacity = E.blink(t, 2.2) ? "1" : "0";
        o1.style.opacity = E.clamp(E.prog(t, 1.05, 0.15) * 2, 0, 1);
        o2.style.opacity = E.clamp(E.prog(t, 1.35, 0.15) * 2, 0, 1);
      };
    }
  });

  // TC02: Code Diff Card
  E.register("TC02_code_diff_card", {
    meta: {
      category: "terminal_code",
      name: "Code Diff Highlight",
      desc: "Git diff snippet showing old red line replaced by new highlighted line.",
      defaultSize: [1080, 320],
      defaultY: 405,
      sfx: "ui_tone.wav"
    },
    defaults: {
      theme: "clean_apple",
      file: "pipeline_config.py",
      oldLine: "- render_manual_keyframes(slow=True)",
      newLine: "+ render_motion(theme='clean_apple', fps=30)"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const card = document.createElement("div");
      card.style.cssText = `
        width:940px;background:${th.surface};border:2px solid ${th.border};border-radius:22px;
        overflow:hidden;box-shadow:${th.shadow};color:${th.text};
      `;
      card.innerHTML = `
        <div class="mono" style="background:${th.surfaceAlt};padding:10px 22px;font-size:16px;color:${th.textMuted};border-bottom:1px solid ${th.borderSubtle};display:flex;justify-content:space-between;">
          <span>${E.esc(p.file)}</span><span style="color:${th.accent};font-weight:800;">DIFF +1 / -1</span>
        </div>
        <div class="mono" style="padding:18px 20px;font-size:21px;display:flex;flex-direction:column;gap:10px;">
          <div id="dOld" style="background:rgba(239,68,68,0.14);border-left:5px solid #EF4444;color:#DC2626;padding:12px 16px;border-radius:8px;text-decoration:line-through;">
            ${E.esc(p.oldLine)}
          </div>
          <div id="dNew" style="background:${E.hexAlpha(th.accent, 0.14)};border-left:5px solid ${th.accent};color:${th.isDark ? th.accent : th.text};padding:12px 16px;border-radius:8px;font-weight:800;opacity:0;">
            ${E.esc(p.newLine)}
          </div>
        </div>
      `;
      root.appendChild(card);
      const dOld = card.querySelector("#dOld"), dNew = card.querySelector("#dNew");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const p2 = E.easeOutCubic(E.prog(t, 0.42, 0.35));
        dOld.style.opacity = (1 - p2 * 0.4).toFixed(2);
        dNew.style.opacity = p2.toFixed(2);
        dNew.style.transform = `translateX(${((1 - p2) * 28).toFixed(1)}px)`;
      };
    }
  });

  // TC03: JSON Spec Card
  E.register("TC03_json_spec_card", {
    meta: {
      category: "terminal_code",
      name: "JSON Config Spotlight",
      desc: "Syntax-highlighted JSON card with spotlight bar stepping across keys.",
      defaultSize: [1080, 360],
      defaultY: 405,
      sfx: "click_mech.wav"
    },
    defaults: {
      theme: "lavender_soft",
      title: "SKILL_SPEC.JSON",
      lines: [
        { k: '"design"', v: '"ML01_apple_bento_stat"' },
        { k: '"theme"', v: '"clean_apple"' },
        { k: '"safe_zone"', v: '"IG_4_5_FEED"' }
      ]
    },
    render(root, p) {
      const th = E.theme(p, "lavender_soft");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.border};border-radius:22px;
        padding:20px 26px;color:${th.text};box-shadow:${th.shadow};
      `;
      const lines = (p.lines || []).slice(0, 4);
      card.innerHTML = `
        <div class="mono" style="font-size:15px;color:${th.textMuted};margin-bottom:12px;">{ ${E.esc(p.title)} }</div>
        <div style="display:flex;flex-direction:column;gap:8px;">
          ${lines.map((ln) => `
            <div class="jrow mono" style="padding:10px 16px;border-radius:10px;font-size:23px;border-left:4px solid transparent;">
              <span style="color:${th.secondary};font-weight:700;">${E.esc(ln.k)}</span>: <span style="color:${th.accent};font-weight:800;">${E.esc(ln.v)}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const rows = card.querySelectorAll(".jrow");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const active = Math.floor(t / 0.55) % Math.max(1, rows.length);
        rows.forEach((r, i) => {
          const hot = i === active;
          r.style.background = hot ? E.hexAlpha(th.accent, 0.14) : th.surfaceAlt;
          r.style.borderLeftColor = hot ? th.accent : "transparent";
        });
      };
    }
  });

  // TC04: API Request Flow
  E.register("TC04_api_request_flow", {
    meta: {
      category: "terminal_code",
      name: "API Request Flow",
      desc: "Animated POST endpoint sending a flying signal dot into a 200 OK response pill.",
      defaultSize: [1080, 290],
      defaultY: 410,
      sfx: "ping_notify.wav"
    },
    defaults: {
      theme: "luxury_noir",
      method: "POST",
      endpoint: "/v1/animate",
      status: "200 OK",
      latency: "42ms"
    },
    render(root, p) {
      const th = E.theme(p, "luxury_noir");
      const card = document.createElement("div");
      card.style.cssText = `
        width:940px;background:${th.surface};border:2px solid ${th.border};border-radius:24px;
        padding:24px 28px;color:${th.text};display:flex;align-items:center;justify-content:space-between;gap:18px;
        box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div class="mono" style="display:flex;align-items:center;gap:12px;background:${th.surfaceAlt};
             border:1.5px solid ${th.borderSubtle};padding:14px 20px;border-radius:16px;">
          <span style="background:${th.secondary};color:#000;padding:4px 12px;border-radius:8px;font-weight:900;font-size:18px;">${E.esc(p.method)}</span>
          <span style="font-size:22px;font-weight:700;">${E.esc(p.endpoint)}</span>
        </div>
        <div style="flex:1;height:6px;background:${th.borderSubtle};border-radius:99px;position:relative;">
          <div id="pkt" style="position:absolute;top:50%;left:0%;width:18px;height:18px;border-radius:50%;
               background:${th.accent};box-shadow:0 0 18px ${th.accent};transform:translate(-50%,-50%);"></div>
        </div>
        <div id="resPill" class="mono" style="display:flex;align-items:center;gap:12px;background:${E.hexAlpha(th.accent, 0.14)};
             border:2px solid ${th.accent};padding:14px 20px;border-radius:16px;color:${th.accent};">
          <span style="font-size:22px;font-weight:900;">${E.esc(p.status)}</span>
          <span style="font-size:16px;color:${th.textMuted};">${E.esc(p.latency)}</span>
        </div>
      `;
      root.appendChild(card);
      const pkt = card.querySelector("#pkt"), res = card.querySelector("#resPill");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        const cycle = (t % 0.9) / 0.9;
        pkt.style.left = `${(cycle * 100).toFixed(1)}%`;
        const hit = cycle > 0.82;
        res.style.transform = `scale(${hit ? 1.07 : 1.0})`;
      };
    }
  });

  // TC05: Keyboard Shortcut
  E.register("TC05_keyboard_shortcut", {
    meta: {
      category: "terminal_code",
      name: "3D Keycap Shortcut",
      desc: "Tactile 3D keyboard shortcut keys pressing down sequentially.",
      defaultSize: [1080, 310],
      defaultY: 410,
      sfx: "click_mech.wav"
    },
    defaults: {
      theme: "clean_apple",
      keys: ["CTRL", "SHIFT", "AI"],
      caption: "INSTANT REEL WORKFLOW"
    },
    render(root, p) {
      const th = E.theme(p, "clean_apple");
      const wrap = document.createElement("div");
      wrap.style.cssText = `
        background:${th.surface};border:2px solid ${th.border};border-radius:26px;
        padding:24px 36px;color:${th.text};display:inline-flex;flex-direction:column;align-items:center;gap:16px;
        box-shadow:${th.shadow};
      `;
      const keys = (p.keys || ["CTRL", "K"]).slice(0, 4);
      const capBg = th.isDark ? "#1E293B" : "#F8FAFC";
      const capBase = th.isDark ? "#020617" : "#CBD5E1";
      wrap.innerHTML = `
        <div style="display:flex;align-items:center;gap:16px;">
          ${keys.map((k, i) => `
            <div class="kcap pop-black" style="background:${capBg};color:${th.text};border:3px solid ${th.borderSubtle};
                 box-shadow:0 10px 0 ${capBase};border-radius:16px;padding:16px 30px;font-size:34px;min-width:96px;text-align:center;">
              ${E.esc(k)}
            </div>
            ${i < keys.length - 1 ? `<span class="pop-black" style="font-size:32px;color:${th.textMuted};">+</span>` : ""}
          `).join("")}
        </div>
        <div style="font-size:18px;font-weight:800;letter-spacing:0.12em;color:${th.accent};">${E.esc(p.caption)}</div>
      `;
      root.appendChild(wrap);
      const caps = wrap.querySelectorAll(".kcap");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        wrap.style.transform = m.transform;
        wrap.style.opacity = m.op;
        caps.forEach((c, i) => {
          const hitAt = 0.25 + i * 0.22;
          const down = t >= hitAt;
          const pressAmt = down ? 6 : 0;
          c.style.transform = `translateY(${pressAmt}px)`;
          c.style.boxShadow = down ? `0 4px 0 ${capBase}, 0 0 18px ${E.hexAlpha(th.accent, 0.38)}` : `0 10px 0 ${capBase}`;
          c.style.borderColor = down ? th.accent : th.borderSubtle;
          c.style.color = down ? th.accent : th.text;
        });
      };
    }
  });

  // TC06: Error To Fixed Badge
  E.register("TC06_error_to_fixed", {
    meta: {
      category: "terminal_code",
      name: "Error To Fixed Flip",
      desc: "Red error alert card morphing cleanly into a verified FIXED state.",
      defaultSize: [1080, 300],
      defaultY: 410,
      sfx: "success_chime.wav",
      sfxCues: [
        { offset: 0.0, file: "error_short.wav", gain_db: -10 },
        { offset: 0.85, file: "success_chime.wav", gain_db: -8 }
      ]
    },
    defaults: {
      theme: "mint_ugc",
      errTitle: "ERROR: A/V DRIFT DETECTED",
      errSub: "FFmpeg frame timing mismatch",
      okTitle: "FIXED: 0ms PERFECT SYNC",
      okSub: "Frame-locked 30 fps output",
      flipAt: 0.85
    },
    render(root, p) {
      const th = E.theme(p, "mint_ugc");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:#FEF2F2;border:3px solid #EF4444;border-radius:24px;
        padding:22px 30px;color:#0F172A;display:flex;align-items:center;justify-content:space-between;gap:20px;
        box-shadow:${th.shadow};
      `;
      card.innerHTML = `
        <div style="display:flex;align-items:center;gap:18px;">
          <div id="efIco" style="width:62px;height:62px;border-radius:16px;background:#EF4444;display:flex;align-items:center;justify-content:center;">
            ${E.icon("x", "#FFF", 32)}
          </div>
          <div>
            <div id="efTitle" class="mono" style="font-size:29px;font-weight:900;color:#DC2626;">${E.esc(p.errTitle)}</div>
            <div id="efSub" style="font-size:20px;color:#475569;margin-top:4px;font-weight:600;">${E.esc(p.errSub)}</div>
          </div>
        </div>
        <div id="efTag" class="mono" style="background:#EF4444;color:#FFF;padding:8px 18px;border-radius:999px;font-size:17px;font-weight:900;">FAIL</div>
      `;
      root.appendChild(card);
      const ico = card.querySelector("#efIco"), title = card.querySelector("#efTitle"), sub = card.querySelector("#efSub"), tag = card.querySelector("#efTag");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        const flipAt = Math.min(Number(p.flipAt ?? 0.85), dur * 0.55);
        const fixed = t >= flipAt;
        const shake = !fixed && t > 0.2 ? Math.sin(t * 48) * 4 : 0;
        card.style.transform = `${m.transform} translateX(${shake.toFixed(1)}px)`;
        card.style.opacity = m.op;
        if (fixed) {
          card.style.background = th.surface;
          card.style.borderColor = th.accent;
          ico.style.background = th.accent;
          ico.innerHTML = E.icon("check", th.accentText, 34);
          title.style.color = th.accent;
          title.textContent = p.okTitle;
          sub.style.color = th.textMuted;
          sub.textContent = p.okSub;
          tag.style.background = th.accent;
          tag.style.color = th.accentText;
          tag.textContent = "PASS";
        } else {
          card.style.background = th.isDark ? "#180A0F" : "#FEF2F2";
          card.style.borderColor = "#EF4444";
          ico.style.background = "#EF4444";
          ico.innerHTML = E.icon("x", "#FFF", 32);
          title.style.color = th.isDark ? "#FCA5A5" : "#DC2626";
          title.textContent = p.errTitle;
          sub.style.color = th.isDark ? "#CBD5E1" : "#475569";
          sub.textContent = p.errSub;
          tag.style.background = "#EF4444";
          tag.style.color = "#FFF";
          tag.textContent = "FAIL";
        }
      };
    }
  });

  // TC07: File Tree Reveal
  E.register("TC07_file_tree_reveal", {
    meta: {
      category: "terminal_code",
      name: "Project Tree Reveal",
      desc: "Compact project directory tree expanding branch-by-branch with glowing active file.",
      defaultSize: [1080, 370],
      defaultY: 405,
      sfx: "pop_dry.wav"
    },
    defaults: {
      theme: "neon_cyber",
      rootName: ".agents/skills/creator_motion_70/",
      entries: [
        { name: "├── SKILL.md", note: "Lean trigger" },
        { name: "├── scripts/render_motion.py", note: "70 presets", active: true },
        { name: "└── references/catalog.md", note: "On-demand docs" }
      ]
    },
    render(root, p) {
      const th = E.theme(p, "neon_cyber");
      const card = document.createElement("div");
      card.style.cssText = `
        width:900px;background:${th.surface};border:2px solid ${th.borderSubtle};border-radius:22px;
        padding:22px 28px;color:${th.text};box-shadow:${th.shadow};
      `;
      const entries = (p.entries || []).slice(0, 4);
      card.innerHTML = `
        <div class="mono" style="font-size:21px;font-weight:900;color:${th.secondary};margin-bottom:14px;">📁 ${E.esc(p.rootName)}</div>
        <div style="display:flex;flex-direction:column;gap:10px;">
          ${entries.map((en) => `
            <div class="ftrow mono" style="display:flex;justify-content:space-between;align-items:center;
                 padding:10px 16px;border-radius:12px;background:${en.active ? E.hexAlpha(th.accent, 0.14) : th.surfaceAlt};
                 border:1.5px solid ${en.active ? th.accent : th.borderSubtle};opacity:0;">
              <span style="font-size:21px;font-weight:800;color:${en.active ? th.accent : th.text};">${E.esc(en.name)}</span>
              <span style="font-size:16px;color:${th.textMuted};">${E.esc(en.note || "")}</span>
            </div>
          `).join("")}
        </div>
      `;
      root.appendChild(card);
      const rows = card.querySelectorAll(".ftrow");
      return (t, dur) => {
        const m = E.entryExit(t, dur, { fromY: 32, fromScale: 0.9 });
        card.style.transform = m.transform;
        card.style.opacity = m.op;
        rows.forEach((r, i) => {
          const rp = E.easeOutCubic(E.prog(t, 0.18 + i * 0.22, 0.25));
          r.style.opacity = rp.toFixed(2);
          r.style.transform = `translateX(${((1 - rp) * -22).toFixed(1)}px)`;
        });
      };
    }
  });
})();
