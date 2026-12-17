#!/usr/bin/env python3
"""
Creator Motion 70 — Deterministic 30fps Playwright + GSAP Motion Graphics Renderer & FFmpeg Compositor.

Commands:
  list       List all 56 animation designs (optionally sync assets/design_registry.json)
  gallery    Render sample PNGs of all 56 designs + visual contact-sheet catalog pages
  preview    Render mid-beat preview frames (optionally overlaid onto source video frames)
  render     Render transparent RGBA PNG frame sequences for every beat in beats.json
  composite  Overlay rendered PNG sequences (+ optional SFX) onto input video via FFmpeg
  build      One-shot render + composite from input video and beats.json
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
ENGINE_HTML = SKILL_DIR / "scripts" / "templates" / "engine.html"
REGISTRY_PATH = SKILL_DIR / "assets" / "design_registry.json"
DEFAULT_CATALOG_DIR = SKILL_DIR / "assets" / "catalog"

ZONE_Y_MAP = {
    "fullscreen": 0,
    "top_bar": 295,
    "upper_card": 320,
    "upper_headline_clear": 415,
    "lower_card": 1120,
    "bottom_banner": 1220,
}

CATEGORY_ORDER = [
    ("neo_brutalist", "01. Neo-Brutalist Comic Pop (NB01-NB07)"),
    ("dark_glass_ai", "02. AI & Tech UI (AI01-AI07)"),
    ("paper_editorial", "03. Paper, Editorial & Scrapbook (PE01-PE07)"),
    ("data_charts", "04. Data, Counters & Comparisons (DC01-DC07)"),
    ("social_chat", "05. Social, Chat & Notifications (SC01-SC07)"),
    ("terminal_code", "06. Terminal, Code & Dev HUD (TC01-TC07)"),
    ("kinetic_text", "07. Kinetic Typography & Hooks (KT01-KT07)"),
    ("badges_cta", "08. Badges, Lower Thirds & CTAs (BC01-BC07)"),
    ("minimal_apple", "09. Minimal Apple & Notion Light UI (ML01-ML07)"),
    ("cinema_print", "10. Cinema Noir, Finance & Retro Print (CN01-CN07)"),
    ("sound_motion", "11. Sound Motion & Audio-Reactive (SM01-SM07)"),
]

AVAILABLE_THEMES = [
    "neon_cyber",
    "clean_apple",
    "warm_editorial",
    "luxury_noir",
    "mint_ugc",
    "finance_pro",
    "sunset_pop",
    "lavender_soft",
]


def find_workspace_root() -> Path:
    for parent in [SKILL_DIR, *SKILL_DIR.parents]:
        # Check subpaths so case-insensitive Windows doesn't match skill's own 'assets/' folder
        if (parent / "Assets" / "Fonts").exists() and (parent / "Assets" / "SFX").exists():
            return parent
    return SKILL_DIR.parents[2] if len(SKILL_DIR.parents) >= 3 else Path.cwd()


def pick_existing(*paths: Path) -> Path:
    for p in paths:
        if p.exists():
            return p
    return paths[0]


WORKSPACE_ROOT = find_workspace_root()
BUNDLED_ASSETS = SKILL_DIR / "assets"
ASSETS_DIR = WORKSPACE_ROOT / "Assets"

SFX_DIR = pick_existing(BUNDLED_ASSETS / "sfx", ASSETS_DIR / "SFX")
BGM_DIR = pick_existing(BUNDLED_ASSETS / "bgm", ASSETS_DIR / "BGM")
SFX_CATALOG = pick_existing(BUNDLED_ASSETS / "sfx" / "catalog.json", ASSETS_DIR / "SFX" / "catalog.json")
GSAP_JS = pick_existing(BUNDLED_ASSETS / "vendor" / "gsap.min.js", ASSETS_DIR / "Vendor" / "gsap.min.js")
RNNOISE_MODEL = pick_existing(BUNDLED_ASSETS / "vendor" / "sh.rnnn", ASSETS_DIR / "Vendor" / "sh.rnnn")


def discover_fonts() -> dict[str, str]:
    """Return mapping of engine font-family names to file:// URIs (bundled first, workspace fallback)."""
    bf = BUNDLED_ASSETS / "fonts"
    wf = ASSETS_DIR / "Fonts"
    nf = WORKSPACE_ROOT / "Neon reel captions-0.1.0-v1" / "skills" / "neon-reel-captions" / "assets" / "fonts"
    candidates: dict[str, list[Path]] = {
        "PopBlack": [bf / "Poppins-Black.ttf", wf / "Poppins-Black.ttf"],
        "PopBold": [bf / "Poppins-Bold.ttf", nf / "Poppins-Bold.ttf", bf / "Outfit-Bold.ttf", wf / "Outfit-Bold.ttf"],
        "PopMed": [bf / "Poppins-Medium.ttf", nf / "Poppins-Medium.ttf", bf / "Outfit-Medium.ttf", wf / "Outfit-Medium.ttf"],
        "Anton": [bf / "Anton-Regular.ttf", nf / "Anton-Regular.ttf", bf / "ArchivoBlack-Regular.ttf", wf / "ArchivoBlack-Regular.ttf"],
        "Archivo": [bf / "ArchivoBlack-Regular.ttf", wf / "ArchivoBlack-Regular.ttf"],
        "Montserrat": [bf / "Montserrat-Variable.ttf", wf / "Montserrat-Variable.ttf"],
        "Outfit": [bf / "Outfit-ExtraBold.ttf", bf / "Outfit-Bold.ttf", wf / "Outfit-ExtraBold.ttf", wf / "Outfit-Bold.ttf"],
        "Kalam": [bf / "Kalam-Bold.ttf", wf / "Kalam-Bold.ttf"],
        "Rubik": [bf / "Rubik-Variable.ttf", wf / "Rubik-Variable.ttf"],
        "Rozha": [bf / "RozhaOne-Regular.ttf", wf / "RozhaOne-Regular.ttf"],
    }
    out: dict[str, str] = {}
    for fam, paths in candidates.items():
        for p in paths:
            if p.exists():
                out[fam] = p.as_uri()
                break
    return out


def pick_pil_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    bf = BUNDLED_ASSETS / "fonts"
    wf = ASSETS_DIR / "Fonts"
    nf = WORKSPACE_ROOT / "Neon reel captions-0.1.0-v1" / "skills" / "neon-reel-captions" / "assets" / "fonts"
    font_candidates = [
        bf / ("Poppins-Black.ttf" if bold else "Outfit-Medium.ttf"),
        bf / "Outfit-Bold.ttf",
        bf / "Poppins-Bold.ttf",
        wf / ("Poppins-Black.ttf" if bold else "Outfit-Medium.ttf"),
        wf / "Outfit-Bold.ttf",
        nf / "Poppins-Bold.ttf",
    ]
    for fp in font_candidates:
        if fp.exists():
            return ImageFont.truetype(str(fp), size)
    return ImageFont.load_default()


def open_engine_page(pw):
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 420}, device_scale_factor=1)
    page.goto(ENGINE_HTML.as_uri(), wait_until="load")
    font_map = discover_fonts()
    gsap_uri = GSAP_JS.as_uri() if GSAP_JS.exists() else None
    count = page.evaluate("([fm, gs]) => window.initEnvironment(fm, gs)", [font_map, gsap_uri])
    return browser, page, count


def load_registry(sync: bool = False) -> dict[str, Any]:
    if REGISTRY_PATH.exists() and not sync:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, page, _ = open_engine_page(pw)
        manifest = page.evaluate("() => window.getRegistryManifest()")
        browser.close()
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def resolve_beat_geometry(beat: dict[str, Any], design_info: dict[str, Any]) -> tuple[int, int, int, str]:
    meta = design_info.get("meta", {})
    dw, dh = meta.get("defaultSize", [1080, 380])
    w = int(beat.get("width", dw))
    h = int(beat.get("height", dh))

    if "y" in beat and beat["y"] is not None:
        y = int(beat["y"])
    elif "zone" in beat and beat["zone"] in ZONE_Y_MAP:
        y = ZONE_Y_MAP[beat["zone"]]
    else:
        y = int(meta.get("defaultY", 405))

    x_expr = str(beat.get("x", "(W-w)/2"))
    return w, h, y, x_expr


def cmd_list(args: argparse.Namespace) -> None:
    reg = load_registry(sync=args.sync_registry)
    items = list(reg.values())
    if args.category:
        items = [it for it in items if it.get("meta", {}).get("category") == args.category]

    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return

    print(f"Total designs registered: {len(reg)} (showing {len(items)})")
    print(f"Available themes (pass --theme or beat.theme): {', '.join(AVAILABLE_THEMES)}")
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        c = it.get("meta", {}).get("category", "other")
        by_cat.setdefault(c, []).append(it)

    for cat_key, cat_title in CATEGORY_ORDER:
        grp = sorted(by_cat.get(cat_key, []), key=lambda x: x["id"])
        if not grp:
            continue
        print(f"\n=== {cat_title} ===")
        for it in grp:
            m = it.get("meta", {})
            sz = m.get("defaultSize", [1080, 380])
            print(f"  {it['id']:<28} | {m.get('name',''):<24} | {sz[0]}x{sz[1]} y={m.get('defaultY',405)} | {m.get('sfx','')}")


def build_contact_sheets(card_entries: list[tuple[str, dict[str, Any], Path]], out_dir: Path) -> list[Path]:
    """Arrange rendered sample PNGs into clean 2-col x 7-row (14 cards/page) dark catalog grids."""
    cols, rows = 2, 7
    per_page = cols * rows
    cell_w, cell_h = 820, 360
    pad_x, pad_y = 48, 36
    header_h = 110
    sheet_w = pad_x * 2 + cols * cell_w + (cols - 1) * 32
    sheet_h = header_h + pad_y * 2 + rows * cell_h + (rows - 1) * 26

    title_font = pick_pil_font(50, bold=True)
    sub_font = pick_pil_font(23, bold=False)
    id_font = pick_pil_font(21, bold=True)
    meta_font = pick_pil_font(18, bold=False)

    pages: list[Path] = []
    total_pages = math.ceil(len(card_entries) / per_page)
    for page_idx in range(total_pages):
        chunk = card_entries[page_idx * per_page : (page_idx + 1) * per_page]
        canvas = Image.new("RGBA", (sheet_w, sheet_h), (11, 14, 22, 255))
        draw = ImageDraw.Draw(canvas)

        draw.text((pad_x, 22), f"CREATOR MOTION 70 VISUAL CATALOG (PAGE {page_idx + 1}/{total_pages})", fill=(212, 255, 0, 255), font=title_font)
        draw.text((pad_x, 82), "9:16 Reels Overlays • 8 Themes (Apple, Editorial, Luxury, Mint, Finance, Sunset, Neon) • IDs map to beats.json", fill=(148, 163, 184, 255), font=sub_font)

        for i, (did, info, png_path) in enumerate(chunk):
            r, c = divmod(i, cols)
            cx = pad_x + c * (cell_w + 32)
            cy = header_h + pad_y + r * (cell_h + 26)

            draw.rounded_rectangle((cx, cy, cx + cell_w, cy + cell_h), radius=20, fill=(22, 27, 38, 255), outline=(45, 55, 72, 255), width=2)
            m = info.get("meta", {})
            draw.text((cx + 22, cy + 12), f"{did}  —  {m.get('name', '')}", fill=(212, 255, 0, 255), font=id_font)
            draw.text((cx + 22, cy + 44), f"cat: {m.get('category', '')}  |  y={m.get('defaultY', 405)}  |  sfx: {m.get('sfx', '')}", fill=(148, 163, 184, 255), font=meta_font)

            with Image.open(png_path) as im:
                im_rgba = im.convert("RGBA")
                max_w, max_h = cell_w - 36, cell_h - 86
                scale = min(max_w / im_rgba.width, max_h / im_rgba.height, 1.0)
                nw, nh = max(1, int(im_rgba.width * scale)), max(1, int(im_rgba.height * scale))
                resized = im_rgba.resize((nw, nh), Image.Resampling.LANCZOS)
                px = cx + (cell_w - nw) // 2
                py = cy + 72 + (max_h - nh) // 2
                if im_rgba.height > 1000:
                    draw.rounded_rectangle((px - 3, py - 3, px + nw + 3, py + nh + 3), radius=12, fill=(10, 14, 24, 255), outline=(71, 85, 105, 255), width=2)
                canvas.alpha_composite(resized, (px, py))

        out_path = out_dir / f"catalog_page_{page_idx + 1}.png"
        canvas.convert("RGB").save(out_path)
        pages.append(out_path)
    return pages


def cmd_gallery(args: argparse.Namespace) -> None:
    from playwright.sync_api import sync_playwright

    out_dir = Path(args.out_dir)
    samples_dir = out_dir / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)

    reg = load_registry(sync=True)
    ordered_ids: list[str] = []
    for cat_key, _ in CATEGORY_ORDER:
        grp = sorted([k for k, v in reg.items() if v.get("meta", {}).get("category") == cat_key])
        ordered_ids.extend(grp)

    card_entries: list[tuple[str, dict[str, Any], Path]] = []
    cur_vp = None

    with sync_playwright() as pw:
        browser, page, count = open_engine_page(pw)
        print(f"Engine initialized with {count} designs. Rendering gallery snapshots...")
        for did in ordered_ids:
            info = reg[did]
            dw, dh = info.get("meta", {}).get("defaultSize", [1080, 380])
            if cur_vp != (dw, dh):
                page.set_viewport_size({"width": int(dw), "height": int(dh)})
                cur_vp = (dw, dh)
            page.evaluate("([id, props]) => window.mountBeat(id, props)", [did, {}])
            # For BC05 full-frame HUD, render at t=1.2s; all cards show full completed mid-beat state
            page.evaluate("([t, dur]) => window.renderAt(t, dur)", [float(args.t), 3.0])
            png_path = samples_dir / f"{did}.png"
            page.screenshot(path=str(png_path), omit_background=True)
            card_entries.append((did, info, png_path))
        browser.close()

    pages = build_contact_sheets(card_entries, out_dir)
    print(f"Rendered {len(card_entries)} sample cards into {samples_dir}")
    for p in pages:
        print(f"Catalog page: {p}")


def extract_video_frame(video_path: Path, timestamp: float, out_png: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", f"{timestamp:.3f}", "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2", str(out_png),
        ],
        check=True,
        capture_output=True,
    )


def merge_beat_props(spec: dict[str, Any], beat: dict[str, Any], cli_theme: str | None = None) -> dict[str, Any]:
    props = dict(beat.get("props") or {})
    theme = cli_theme or beat.get("theme") or spec.get("theme")
    if theme and "theme" not in props:
        props["theme"] = theme
    return props


def cmd_preview(args: argparse.Namespace) -> None:
    from playwright.sync_api import sync_playwright

    spec = json.loads(Path(args.beats).read_text(encoding="utf-8"))
    beats = spec.get("beats", [])
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = load_registry()
    video_path = Path(args.video) if args.video else None

    cur_vp = None
    with sync_playwright() as pw:
        browser, page, _ = open_engine_page(pw)
        for idx, b in enumerate(beats):
            did = b["design"]
            if did not in reg:
                raise SystemExit(f"Unknown design '{did}' in beat {b.get('id', idx)}")
            w, h, y, _ = resolve_beat_geometry(b, reg[did])
            if cur_vp != (w, h):
                page.set_viewport_size({"width": w, "height": h})
                cur_vp = (w, h)
            dur = float(b["end"]) - float(b["start"])
            sample_t = float(args.t) if args.t is not None else min(1.15, dur * 0.55)
            merged_props = merge_beat_props(spec, b, getattr(args, "theme", None))
            page.evaluate("([id, props]) => window.mountBeat(id, props)", [did, merged_props])
            page.evaluate("([t, dur]) => window.renderAt(t, dur)", [sample_t, dur])
            bid = b.get("id", f"beat_{idx + 1}")
            card_png = out_dir / f"preview_{bid}.png"
            page.screenshot(path=str(card_png), omit_background=True)

            if video_path and video_path.exists():
                bg_png = out_dir / f"_bg_{bid}.png"
                extract_video_frame(video_path, float(b["start"]) + sample_t, bg_png)
                with Image.open(bg_png) as base_im, Image.open(card_png) as card_im:
                    base_rgba = base_im.convert("RGBA")
                    card_rgba = card_im.convert("RGBA")
                    px = (base_rgba.width - card_rgba.width) // 2
                    base_rgba.alpha_composite(card_rgba, (px, y))
                    comp_out = out_dir / f"preview_on_video_{bid}.png"
                    base_rgba.convert("RGB").save(comp_out)
                bg_png.unlink(missing_ok=True)
                print(f"Previewed {bid} ({did}) on video frame -> {comp_out}")
            else:
                print(f"Previewed {bid} ({did}) -> {card_png}")
        browser.close()


def has_audio_stream(video_path: Path) -> bool:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(video_path)],
        capture_output=True, text=True,
    )
    return bool(proc.stdout.strip())


def extract_audio_envelope(video_path: Path, fps: int = 30) -> list[float] | None:
    """Compute per-frame [0..1] smoothed RMS loudness envelope from video audio via FFmpeg + numpy."""
    if not video_path.exists() or not has_audio_stream(video_path):
        return None
    import numpy as np

    sr = 16000
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video_path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "pipe:1"],
        capture_output=True,
    )
    if proc.returncode != 0 or not proc.stdout:
        return None
    pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    hop = max(1, int(round(sr / fps)))
    n_frames = max(1, int(math.ceil(len(pcm) / hop)))
    rms = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        seg = pcm[i * hop : (i + 1) * hop]
        if len(seg):
            rms[i] = float(np.sqrt(np.mean(seg * seg)))
    peak = float(np.percentile(rms, 97)) if len(rms) else 1.0
    norm = np.clip(rms / max(1e-4, peak), 0.0, 1.0)
    # Fast attack, smooth release so waveforms pulse naturally without jitter
    smoothed = np.zeros_like(norm)
    cur = 0.0
    for i, val in enumerate(norm):
        cur = val if val > cur else (cur * 0.72 + val * 0.28)
        smoothed[i] = cur
    return [round(float(x), 4) for x in smoothed]


def cmd_sfx_list(args: argparse.Namespace) -> None:
    if SFX_CATALOG.exists():
        cat = json.loads(SFX_CATALOG.read_text(encoding="utf-8"))
        print(f"Total curated SFX: {cat.get('total_sfx', 0)} ({cat.get('source', 'Mixkit')})")
        for cname, items in cat.get("categories", {}).items():
            print(f"\n=== SFX: {cname} ({len(items)}) ===")
            for it in items:
                print(f"  {it['file']:<28} | {it['duration_sec']:>4.2f}s | {it['description']}")
    if BGM_DIR.exists():
        bgms = sorted(BGM_DIR.glob("*.wav"))
        print(f"\n=== BGM Tracks ({len(bgms)}) ===")
        for b in bgms:
            print(f"  {b.name}")


def render_beats(
    spec: dict[str, Any],
    frames_root: Path,
    fps: int = 30,
    only_beat: str | None = None,
    cli_theme: str | None = None,
    audio_video: Path | None = None,
    exit_sfx: str | None = None,
) -> list[dict[str, Any]]:
    from playwright.sync_api import sync_playwright

    reg = load_registry()
    beats = spec.get("beats", [])
    frames_root.mkdir(parents=True, exist_ok=True)
    envelope = extract_audio_envelope(audio_video, fps=fps) if audio_video else None
    if envelope:
        print(f"Extracted {len(envelope)} frames of voice/audio envelope for reactive motion.")

    rendered_manifest: list[dict[str, Any]] = []
    cur_vp = None

    with sync_playwright() as pw:
        browser, page, _ = open_engine_page(pw)
        for idx, b in enumerate(beats):
            bid = b.get("id", f"beat_{idx + 1}")
            if only_beat and bid != only_beat:
                continue
            did = b["design"]
            if did not in reg:
                raise SystemExit(f"Unknown design '{did}' in beat '{bid}'")

            start = float(b["start"])
            end = float(b["end"])
            dur = max(0.2, end - start)
            n_frames = max(1, int(round(dur * fps)))

            w, h, y, x_expr = resolve_beat_geometry(b, reg[did])
            if y < 285 and (w, h) != (1080, 1920):
                print(f"[WARN] Beat '{bid}' y={y} is above IG 4:5 feed-safe crop (285px).", file=sys.stderr)
            if y + h > 1635 and (w, h) != (1080, 1920):
                print(f"[WARN] Beat '{bid}' bottom ({y + h}px) exceeds IG 4:5 safe bottom (1635px).", file=sys.stderr)

            if cur_vp != (w, h):
                page.set_viewport_size({"width": w, "height": h})
                cur_vp = (w, h)

            beat_dir = frames_root / bid
            beat_dir.mkdir(parents=True, exist_ok=True)
            merged_props = merge_beat_props(spec, b, cli_theme)
            page.evaluate("([id, props]) => window.mountBeat(id, props)", [did, merged_props])

            for f_idx in range(n_frames):
                t = f_idx / fps
                abs_frame = int(round((start + t) * fps))
                lvl = envelope[min(abs_frame, len(envelope) - 1)] if envelope else None
                page.evaluate("([t, dur, lvl]) => window.renderAt(t, dur, lvl)", [t, dur, lvl])
                out_png = beat_dir / f"frame_{f_idx + 1:04d}.png"
                page.screenshot(path=str(out_png), omit_background=True)

            meta = reg[did].get("meta", {})
            if b.get("sfx_cues"):
                cues = [dict(c) for c in b["sfx_cues"]]
            elif b.get("sfx"):
                cues = [{"offset": 0.0, "file": b["sfx"], "gain_db": float(b.get("sfx_gain_db", -10.0))}]
            elif meta.get("sfxCues"):
                cues = [dict(c) for c in meta["sfxCues"]]
            elif meta.get("sfx"):
                cues = [{"offset": 0.0, "file": meta["sfx"], "gain_db": float(b.get("sfx_gain_db", -10.0))}]
            else:
                cues = []

            ex_sfx = b.get("exit_sfx") or exit_sfx
            if ex_sfx:
                cues.append({"offset": max(0.0, dur - 0.24), "file": ex_sfx, "gain_db": -13.0})

            rendered_manifest.append({
                "id": bid,
                "design": did,
                "start": start,
                "end": end,
                "dur": dur,
                "fps": fps,
                "frames": n_frames,
                "width": w,
                "height": h,
                "x": x_expr,
                "y": y,
                "sfx": b.get("sfx") or meta.get("sfx"),
                "sfx_cues": cues,
                "sfx_gain_db": float(b.get("sfx_gain_db", -10.0)),
                "dir": str(beat_dir),
            })
            print(f"Rendered {bid} ({did}): {n_frames} frames ({start:.2f}s -> {end:.2f}s) at y={y}")
        browser.close()

    (frames_root / "manifest.json").write_text(json.dumps(rendered_manifest, indent=2), encoding="utf-8")
    return rendered_manifest


def cmd_render(args: argparse.Namespace) -> None:
    spec = json.loads(Path(args.beats).read_text(encoding="utf-8"))
    fps = int(args.fps or spec.get("fps", 30))
    audio_vid = Path(args.audio_video) if getattr(args, "audio_video", None) else None
    render_beats(
        spec,
        Path(args.out_dir),
        fps=fps,
        only_beat=args.beat,
        cli_theme=getattr(args, "theme", None),
        audio_video=audio_vid,
        exit_sfx=getattr(args, "exit_sfx", None),
    )


def resolve_asset_path(name: str, base_dir: Path, fallback_dir: Path | None = None) -> Path:
    p = Path(name)
    if p.is_absolute():
        return p
    cand = base_dir / name
    if cand.exists() or fallback_dir is None:
        return cand
    return fallback_dir / name


def composite_video(
    input_video: Path,
    manifest: list[dict[str, Any]],
    output_video: Path,
    with_sfx: bool = False,
    bgm_cfg: dict[str, Any] | str | None = None,
    voice_polish: bool = False,
) -> None:
    if not manifest:
        raise SystemExit("No beats found in manifest to composite.")

    cmd = ["ffmpeg", "-y", "-i", str(input_video)]
    v_filters: list[str] = []
    cur_v = "[0:v]"
    input_idx = 1

    for i, m in enumerate(manifest):
        seq_pattern = str(Path(m["dir"]) / "frame_%04d.png")
        start = float(m["start"])
        end = float(m["end"])
        fps = int(m.get("fps", 30))
        x_expr = m.get("x", "(W-w)/2")
        y_pos = int(m["y"])
        cmd.extend(["-framerate", str(fps), "-itsoffset", f"{start:.4f}", "-i", seq_pattern])
        out_lbl = "[vout]" if i == len(manifest) - 1 else f"[v{i}]"
        v_filters.append(
            f"{cur_v}[{input_idx}:v]overlay=x={x_expr}:y={y_pos}:eof_action=pass:enable='between(t,{start:.4f},{end:.4f})'{out_lbl}"
        )
        cur_v = out_lbl
        input_idx += 1

    base_has_audio = has_audio_stream(input_video)
    bgm_path: Path | None = None
    bgm_gain_db = -22.0
    bgm_duck = True
    if isinstance(bgm_cfg, str) and bgm_cfg:
        bgm_path = resolve_asset_path(bgm_cfg, BGM_DIR, ASSETS_DIR / "BGM")
    elif isinstance(bgm_cfg, dict) and bgm_cfg.get("file"):
        bgm_path = resolve_asset_path(str(bgm_cfg["file"]), BGM_DIR, ASSETS_DIR / "BGM")
        bgm_gain_db = float(bgm_cfg.get("gain_db", bgm_cfg.get("target_db_under_voice", -22.0)))
        bgm_duck = bool(bgm_cfg.get("duck", True))
    if bgm_path and not bgm_path.exists():
        print(f"[WARN] BGM file not found: {bgm_path}", file=sys.stderr)
        bgm_path = None

    need_audio_mix = with_sfx or (bgm_path is not None) or (voice_polish and base_has_audio)
    audio_map = "0:a?"
    a_filters: list[str] = []

    if need_audio_mix and base_has_audio:
        if voice_polish and RNNOISE_MODEL.exists():
            rnn_esc = str(RNNOISE_MODEL).replace("\\", "/").replace(":", "\\:")
            a_filters.append(f"[0:a]aresample=48000,arnndn=m='{rnn_esc}',loudnorm=I=-14:TP=-1.5:LRA=11[voice]")
        else:
            a_filters.append("[0:a]aresample=48000[voice]")

        mix_inputs: list[str] = []
        if bgm_path is not None:
            cmd.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
            if bgm_duck:
                a_filters.append("[voice]asplit=2[v_main][v_sc]")
                a_filters.append(
                    f"[{input_idx}:a]aresample=48000,volume={bgm_gain_db:.1f}dB[bgm_raw];"
                    "[bgm_raw][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=35:release=320[bgm_duck]"
                )
                mix_inputs.extend(["[v_main]", "[bgm_duck]"])
            else:
                a_filters.append(f"[{input_idx}:a]aresample=48000,volume={bgm_gain_db:.1f}dB[bgm_lvl]")
                mix_inputs.extend(["[voice]", "[bgm_lvl]"])
            input_idx += 1
        else:
            mix_inputs.append("[voice]")

        if with_sfx:
            for m in manifest:
                cues = m.get("sfx_cues") or (
                    [{"offset": 0.0, "file": m["sfx"], "gain_db": float(m.get("sfx_gain_db", -10.0))}]
                    if m.get("sfx") else []
                )
                for cue in cues:
                    sfx_name = cue.get("file")
                    if not sfx_name:
                        continue
                    sfx_path = resolve_asset_path(str(sfx_name), SFX_DIR, ASSETS_DIR / "SFX")
                    if not sfx_path.exists():
                        continue
                    cue_time = float(m["start"]) + float(cue.get("offset", 0.0))
                    delay_ms = max(0, int(round(cue_time * 1000)))
                    gain_db = float(cue.get("gain_db", m.get("sfx_gain_db", -10.0)))
                    cmd.extend(["-i", str(sfx_path)])
                    lbl = f"[sx{input_idx}]"
                    a_filters.append(
                        f"[{input_idx}:a]aresample=48000,volume={gain_db:.1f}dB,adelay={delay_ms}|{delay_ms}{lbl}"
                    )
                    mix_inputs.append(lbl)
                    input_idx += 1

        if len(mix_inputs) > 1:
            a_filters.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0[aout]")
            audio_map = "[aout]"
        else:
            audio_map = "[voice]"

    all_filters = ";".join(v_filters + a_filters)
    output_video.parent.mkdir(parents=True, exist_ok=True)
    cmd.extend(["-filter_complex", all_filters, "-map", cur_v, "-map", audio_map])
    cmd.extend(["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium"])
    if audio_map == "0:a?":
        cmd.extend(["-c:a", "copy"])
    else:
        cmd.extend(["-c:a", "aac", "-b:a", "192k"])
    cmd.extend(["-movflags", "+faststart", str(output_video)])

    print(f"Running FFmpeg composite ({len(manifest)} overlays) -> {output_video}")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(f"FFmpeg failed with exit code {proc.returncode}")
    print(f"Exported final video: {output_video}")


def cmd_composite(args: argparse.Namespace) -> None:
    frames_root = Path(args.frames_dir)
    manifest_file = frames_root / "manifest.json"
    spec = json.loads(Path(args.beats).read_text(encoding="utf-8")) if Path(args.beats).exists() else {}
    if manifest_file.exists():
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    else:
        reg = load_registry()
        manifest = []
        for idx, b in enumerate(spec.get("beats", [])):
            bid = b.get("id", f"beat_{idx + 1}")
            did = b["design"]
            meta = reg[did].get("meta", {})
            w, h, y, x_expr = resolve_beat_geometry(b, reg[did])
            manifest.append({
                "id": bid,
                "design": did,
                "start": float(b["start"]),
                "end": float(b["end"]),
                "fps": int(spec.get("fps", 30)),
                "width": w,
                "height": h,
                "x": x_expr,
                "y": y,
                "sfx": b.get("sfx") or meta.get("sfx"),
                "sfx_cues": b.get("sfx_cues") or meta.get("sfxCues"),
                "sfx_gain_db": float(b.get("sfx_gain_db", -10.0)),
                "dir": str(frames_root / bid),
            })
    bgm_cfg = getattr(args, "bgm", None) or spec.get("bgm")
    composite_video(
        Path(args.input),
        manifest,
        Path(args.output),
        with_sfx=args.with_sfx,
        bgm_cfg=bgm_cfg,
        voice_polish=getattr(args, "voice_polish", False),
    )


def cmd_build(args: argparse.Namespace) -> None:
    spec = json.loads(Path(args.beats).read_text(encoding="utf-8"))
    fps = int(args.fps or spec.get("fps", 30))
    work_dir = Path(args.work_dir) if args.work_dir else (Path(args.output).parent / "_motion_frames")
    in_path = Path(args.input)
    manifest = render_beats(
        spec,
        work_dir,
        fps=fps,
        cli_theme=getattr(args, "theme", None),
        audio_video=in_path,
        exit_sfx=getattr(args, "exit_sfx", None),
    )
    bgm_cfg = getattr(args, "bgm", None) or spec.get("bgm")
    composite_video(
        in_path,
        manifest,
        Path(args.output),
        with_sfx=args.with_sfx,
        bgm_cfg=bgm_cfg,
        voice_polish=getattr(args, "voice_polish", False),
    )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Creator Motion 70 Renderer & FFmpeg Sound Compositor")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List all 77 animation designs")
    p_list.add_argument("--category", help="Filter by category key")
    p_list.add_argument("--json", action="store_true", help="Output JSON")
    p_list.add_argument("--sync-registry", action="store_true", help="Rebuild assets/design_registry.json from JS packs")
    p_list.set_defaults(func=cmd_list)

    p_sfx = sub.add_parser("sfx-list", help="List all 66 Mixkit SFX and BGM tracks")
    p_sfx.set_defaults(func=cmd_sfx_list)

    p_gal = sub.add_parser("gallery", help="Render snapshots + visual catalog pages for all designs")
    p_gal.add_argument("--out-dir", default=str(DEFAULT_CATALOG_DIR), help="Output directory for catalog images")
    p_gal.add_argument("--t", type=float, default=1.70, help="Sample timestamp in seconds (on 3s beat)")
    p_gal.set_defaults(func=cmd_gallery)

    p_prev = sub.add_parser("preview", help="Render mid-beat preview PNGs for a beats.json spec")
    p_prev.add_argument("beats", help="Path to beats.json")
    p_prev.add_argument("--out-dir", default="motion_previews", help="Output directory")
    p_prev.add_argument("--video", help="Optional input MP4 to composite preview frame onto")
    p_prev.add_argument("--t", type=float, help="Custom timestamp offset within each beat")
    p_prev.add_argument("--theme", choices=AVAILABLE_THEMES, help="Override theme across all beats")
    p_prev.set_defaults(func=cmd_preview)

    p_ren = sub.add_parser("render", help="Render RGBA PNG sequences for beats.json")
    p_ren.add_argument("beats", help="Path to beats.json")
    p_ren.add_argument("--out-dir", required=True, help="Root output directory for beat frame folders")
    p_ren.add_argument("--fps", type=int, default=30, help="Frames per second")
    p_ren.add_argument("--beat", help="Render only a single beat ID")
    p_ren.add_argument("--theme", choices=AVAILABLE_THEMES, help="Override theme across all beats")
    p_ren.add_argument("--audio-video", help="Optional input video/audio for audio-reactive motion")
    p_ren.add_argument("--exit-sfx", help="Optional exit swoosh WAV filename (e.g. swish_fast.wav)")
    p_ren.set_defaults(func=cmd_render)

    p_comp = sub.add_parser("composite", help="Composite rendered beat frames onto video")
    p_comp.add_argument("input", help="Input base video MP4")
    p_comp.add_argument("beats", help="Path to beats.json")
    p_comp.add_argument("frames_dir", help="Root frames folder from render")
    p_comp.add_argument("output", help="Output MP4 path")
    p_comp.add_argument("--with-sfx", action="store_true", help="Mix multi-cue beat SFX from Assets/SFX")
    p_comp.add_argument("--bgm", help="Optional BGM WAV filename in Assets/BGM or full path (auto-ducked)")
    p_comp.add_argument("--voice-polish", action="store_true", help="Apply RNNoise denoise + -14 LUFS loudnorm")
    p_comp.set_defaults(func=cmd_composite)

    p_bld = sub.add_parser("build", help="Render + composite in one command (with audio-reactive envelope)")
    p_bld.add_argument("input", help="Input base video MP4")
    p_bld.add_argument("beats", help="Path to beats.json")
    p_bld.add_argument("output", help="Output MP4 path")
    p_bld.add_argument("--work-dir", help="Temp frames directory")
    p_bld.add_argument("--fps", type=int, default=30, help="Frames per second")
    p_bld.add_argument("--theme", choices=AVAILABLE_THEMES, help="Override theme across all beats")
    p_bld.add_argument("--with-sfx", action="store_true", help="Mix multi-cue beat SFX from Assets/SFX")
    p_bld.add_argument("--bgm", help="Optional BGM WAV filename in Assets/BGM or full path (auto-ducked)")
    p_bld.add_argument("--exit-sfx", help="Optional exit swoosh WAV filename (e.g. swish_fast.wav)")
    p_bld.add_argument("--voice-polish", action="store_true", help="Apply RNNoise denoise + -14 LUFS loudnorm")
    p_bld.set_defaults(func=cmd_build)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
