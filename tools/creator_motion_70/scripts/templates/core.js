/* Shared Core Engine & Utilities for Creator Motion 70 (Multi-Theme) */
(function () {
  window.DESIGNS = {};

  const THEMES = {
    neon_cyber: {
      isDark: true,
      surface: "rgba(13,17,26,0.95)",
      surfaceAlt: "rgba(255,255,255,0.06)",
      text: "#F8FAFC",
      textMuted: "#94A3B8",
      border: "rgba(212,255,0,0.48)",
      borderSubtle: "rgba(255,255,255,0.16)",
      accent: "#D4FF00",
      accentText: "#000000",
      secondary: "#38BDF8",
      danger: "#FF3B5C",
      shadow: "0 24px 55px rgba(0,0,0,0.65)",
      brutalBg: "#D4FF00",
      brutalSecondary: "#FF5E8A"
    },
    clean_apple: {
      isDark: false,
      surface: "rgba(255,255,255,0.97)",
      surfaceAlt: "#F1F5F9",
      text: "#0F172A",
      textMuted: "#64748B",
      border: "rgba(15,23,42,0.12)",
      borderSubtle: "rgba(15,23,42,0.08)",
      accent: "#007AFF",
      accentText: "#FFFFFF",
      secondary: "#5856D6",
      danger: "#FF3B30",
      shadow: "0 24px 60px rgba(15,23,42,0.18), 0 2px 10px rgba(15,23,42,0.08)",
      brutalBg: "#FFFFFF",
      brutalSecondary: "#007AFF"
    },
    warm_editorial: {
      isDark: false,
      surface: "#FAF5E8",
      surfaceAlt: "#EFE6D0",
      text: "#1C1917",
      textMuted: "#57534E",
      border: "#D6CBB3",
      borderSubtle: "rgba(28,25,23,0.14)",
      accent: "#D97706",
      accentText: "#FFFFFF",
      secondary: "#C2410C",
      danger: "#DC2626",
      shadow: "0 22px 48px rgba(28,25,23,0.28)",
      brutalBg: "#FEF3C7",
      brutalSecondary: "#EA580C"
    },
    luxury_noir: {
      isDark: true,
      surface: "rgba(10,10,12,0.96)",
      surfaceAlt: "rgba(245,196,81,0.09)",
      text: "#FAF7F0",
      textMuted: "#A8A29E",
      border: "rgba(245,196,81,0.52)",
      borderSubtle: "rgba(255,255,255,0.14)",
      accent: "#F5C451",
      accentText: "#09090B",
      secondary: "#E7E5E4",
      danger: "#EF4444",
      shadow: "0 26px 60px rgba(0,0,0,0.75)",
      brutalBg: "#F5C451",
      brutalSecondary: "#FFFFFF"
    },
    mint_ugc: {
      isDark: false,
      surface: "#FFFFFF",
      surfaceAlt: "#ECFDF5",
      text: "#064E3B",
      textMuted: "#475569",
      border: "rgba(16,185,129,0.40)",
      borderSubtle: "rgba(6,78,59,0.12)",
      accent: "#10B981",
      accentText: "#FFFFFF",
      secondary: "#0EA5E9",
      danger: "#F43F5E",
      shadow: "0 22px 50px rgba(6,78,59,0.18)",
      brutalBg: "#6EE7B7",
      brutalSecondary: "#0EA5E9"
    },
    finance_pro: {
      isDark: true,
      surface: "#0B192C",
      surfaceAlt: "rgba(255,255,255,0.07)",
      text: "#F8FAFC",
      textMuted: "#94A3B8",
      border: "rgba(34,197,94,0.48)",
      borderSubtle: "rgba(255,255,255,0.15)",
      accent: "#22C55E",
      accentText: "#052E16",
      secondary: "#38BDF8",
      danger: "#EF4444",
      shadow: "0 24px 55px rgba(2,6,23,0.72)",
      brutalBg: "#22C55E",
      brutalSecondary: "#38BDF8"
    },
    sunset_pop: {
      isDark: false,
      surface: "#FFF7ED",
      surfaceAlt: "#FFEDD5",
      text: "#1E1B4B",
      textMuted: "#6B7280",
      border: "rgba(255,77,109,0.45)",
      borderSubtle: "rgba(30,27,75,0.12)",
      accent: "#FF4D6D",
      accentText: "#FFFFFF",
      secondary: "#FF9E00",
      danger: "#DC2626",
      shadow: "0 24px 52px rgba(30,27,75,0.22)",
      brutalBg: "#FF9E00",
      brutalSecondary: "#FF4D6D"
    },
    lavender_soft: {
      isDark: false,
      surface: "#FAF5FF",
      surfaceAlt: "#F3E8FF",
      text: "#2E1065",
      textMuted: "#6B21A8",
      border: "rgba(124,58,237,0.38)",
      borderSubtle: "rgba(46,16,101,0.12)",
      accent: "#7C3AED",
      accentText: "#FFFFFF",
      secondary: "#EC4899",
      danger: "#E11D48",
      shadow: "0 22px 50px rgba(46,16,101,0.20)",
      brutalBg: "#DDD6FE",
      brutalSecondary: "#EC4899"
    }
  };

  const E = {
    THEMES,
    theme(p = {}, fallbackName = "neon_cyber") {
      const name = p.theme || fallbackName;
      const base = THEMES[name] || THEMES.neon_cyber;
      return {
        ...base,
        name,
        accent: p.accent || base.accent,
        secondary: p.secondary || base.secondary,
        surface: p.surface || base.surface,
        text: p.textColor || base.text,
        accentText: p.accentText || base.accentText
      };
    },
    clamp(x, a, b) { return Math.max(a, Math.min(b, x)); },
    lerp(a, b, p) { return a + (b - a) * p; },
    invLerp(a, b, v) { return a === b ? 0 : E.clamp((v - a) / (b - a), 0, 1); },
    easeOutCubic(x) { x = E.clamp(x, 0, 1); return 1 - Math.pow(1 - x, 3); },
    easeInCubic(x) { x = E.clamp(x, 0, 1); return x * x * x; },
    easeInOutCubic(x) {
      x = E.clamp(x, 0, 1);
      return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
    },
    easeOutExpo(x) { x = E.clamp(x, 0, 1); return x === 1 ? 1 : 1 - Math.pow(2, -10 * x); },
    easeOutBack(x, s = 1.70158) {
      x = E.clamp(x, 0, 1);
      const c3 = s + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
    },
    easeOutElastic(x) {
      x = E.clamp(x, 0, 1);
      if (x === 0 || x === 1) return x;
      const c4 = (2 * Math.PI) / 3;
      return Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * c4) + 1;
    },
    spring(x, damping = 0.68, freq = 14) {
      x = E.clamp(x, 0, 1);
      if (x === 0 || x === 1) return x;
      return 1 - Math.exp(-damping * 10 * x) * Math.cos(freq * x);
    },
    prog(t, start, dur) {
      return E.clamp((t - start) / Math.max(0.001, dur), 0, 1);
    },
    entryExit(t, dur, opts = {}) {
      const inDur = opts.inDur ?? 0.34;
      const outDur = opts.outDur ?? 0.22;
      const fromY = opts.fromY ?? 38;
      const fromScale = opts.fromScale ?? 0.86;
      const fromRot = opts.fromRot ?? 0;
      const exitY = opts.exitY ?? -22;
      const baseRot = opts.baseRot ?? 0;

      const inP = E.clamp(t / inDur, 0, 1);
      const outStart = Math.max(inDur, dur - outDur);
      const outP = t >= outStart ? E.clamp((t - outStart) / outDur, 0, 1) : 0;

      let tx = 0, ty = 0, sc = 1, rot = baseRot, op = 1;
      if (inP < 1) {
        const e = opts.elastic ? E.easeOutElastic(inP) : E.easeOutBack(inP, opts.overshoot ?? 1.5);
        ty = (1 - e) * fromY;
        sc = fromScale + e * (1 - fromScale);
        rot = baseRot + (1 - e) * fromRot;
        op = E.clamp(inP * 3.2, 0, 1);
      } else if (outP > 0) {
        const e = E.easeInCubic(outP);
        ty = e * exitY;
        sc = 1 - e * 0.12;
        rot = baseRot + e * (opts.exitRot ?? 0);
        op = 1 - e;
      }
      return {
        tx, ty, sc, rot, op,
        transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)})`
      };
    },
    typeSlice(text, p) {
      const str = String(text || "");
      const n = Math.floor(E.clamp(p, 0, 1) * str.length + 0.001);
      return str.slice(0, n);
    },
    blink(t, hz = 2.0) {
      return Math.floor(t * hz * 2) % 2 === 0;
    },
    esc(str) {
      return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    },
    fmtInt(n) {
      return Math.round(n).toLocaleString("en-IN");
    },
    hexAlpha(hex, a) {
      const h = String(hex || "#D4FF00").replace("#", "");
      if (h.length !== 6) return hex;
      const r = parseInt(h.slice(0, 2), 16);
      const g = parseInt(h.slice(2, 4), 16);
      const b = parseInt(h.slice(4, 6), 16);
      return `rgba(${r},${g},${b},${a})`;
    }
  };

  const ICONS = {
    bolt: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M13 2L4 14h7l-1 8 10-12h-7l0-8z"/></svg>`,
    spark: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M12 2l2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4z"/></svg>`,
    check: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`,
    x: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="3.2" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
    fire: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M12 2s4 4.2 4 8.2c0 1.4-.5 2.6-1.4 3.4.3-.9.2-2-.4-2.8-1 2.2-3.3 3.2-4.4 5.2-1 1.7-.4 4.2 1.6 5.2-3.4-.5-6.4-3.3-6.4-7.2 0-3.4 2.4-6.3 4.4-8.3.4 1.3 1.2 2.2 2 2.6-.2-2 .1-4.1.6-6.3z"/></svg>`,
    terminal: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>`,
    code: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>`,
    cpu: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>`,
    mic: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.3" stroke-linecap="round"><rect x="9" y="2" width="6" height="11" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><line x1="12" y1="17" x2="12" y2="22"/></svg>`,
    play: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><polygon points="6 4 20 12 6 20 6 4"/></svg>`,
    heart: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>`,
    bookmark: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1z"/></svg>`,
    share: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><polyline points="16 6 12 2 8 6"/><line x1="12" y1="2" x2="12" y2="15"/></svg>`,
    bell: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 0 1-3.46 0"/></svg>`,
    verified: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M22.5 12.5c0-1.58-.875-2.95-2.148-3.6.154-.435.238-.905.238-1.4 0-2.21-1.71-3.998-3.818-3.998-.47 0-.92.084-1.336.25C14.818 2.415 13.51 1.5 12 1.5s-2.816.917-3.437 2.25c-.415-.165-.866-.25-1.336-.25-2.11 0-3.818 1.79-3.818 4 0 .494.083.964.237 1.4-1.272.65-2.147 2.018-2.147 3.6 0 1.495.782 2.798 1.942 3.486-.02.17-.032.34-.032.514 0 2.21 1.708 4 3.818 4 .47 0 .92-.086 1.335-.25.62 1.334 1.926 2.25 3.437 2.25 1.512 0 2.818-.916 3.437-2.25.415.163.865.248 1.336.248 2.11 0 3.818-1.79 3.818-4 0-.174-.012-.344-.033-.513 1.158-.687 1.943-1.99 1.943-3.484z"/><path d="M10.4 15.8l-3.4-3.4 1.5-1.5 1.9 1.9 4.7-4.7 1.5 1.5z" fill="#fff"/></svg>`,
    arrowRight: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>`,
    arrowUpRight: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>`,
    star: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`,
    clock: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>`,
    search: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`,
    send: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>`,
    warning: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M12 2L1 21h22L12 2zm1 15h-2v-2h2v2zm0-4h-2V9h2v4z"/></svg>`,
    comment: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>`,
    cursor: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}" stroke="#000" stroke-width="1.5"><path d="M4 3l14 7-6 2.5L9.5 19z"/></svg>`,
    bulb: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.7.6 1 1.3 1 2.3h6c0-1 .3-1.7 1-2.3A7 7 0 0 0 12 2z"/></svg>`,
    trendUp: (c, s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>`
  };

  E.icon = function (name, color = "#D4FF00", size = 24) {
    const fn = ICONS[name] || ICONS.spark;
    return fn(color, size);
  };

  E.register = function (id, def) {
    window.DESIGNS[id] = def;
  };

  window.EngineCore = E;
})();
