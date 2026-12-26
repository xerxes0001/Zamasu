#!/usr/bin/env python3
"""Generate the ZAMASU visual identity and every gallery image used in README.md/docs.

All 3-D images are software-rendered from the repository's real CadQuery
geometry (printed parts) and reference envelopes (purchased parts).  The 2-D
sheets and ZAMASU brand assets are drawn with Pillow from values in
``cad/params.py`` and ``verification.json``.  No stock photos or external
rendering services are used.

Usage (from repo root):
    python3 tools/render_gallery.py                 # render everything
    python3 tools/render_gallery.py --only brand hero power
    python3 tools/render_gallery.py --list
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(ROOT / "tools"))

import params as P
import parts_base as B
import parts_motion as M
import parts_ref as R
import render_lib as RL
from render_lib import (Mesh, arrow, circle_badge, draw_multiline, draw_text,
                        draw_tracked_text, font, rgb, tracked_text_width)

OUT = ROOT / "docs" / "images"
PARTS_OUT = OUT / "parts"

# ---------------------------------------------------------------------------
# Palette and project data
# ---------------------------------------------------------------------------
# ZAMASU visual identity: obsidian base, jade/teal structure, violet/amber/rose accents.
BRAND = {
    "void": "#040807",
    "obsidian": "#08110e",
    "panel": "#0c1915",
    "jade": "#34d399",
    "jade_dark": "#047857",
    "mint": "#a7f3d0",
    "teal": "#2dd4bf",
    "violet": "#8b5cf6",
    "violet_dark": "#6d28d9",
    "amber": "#fbbf24",
    "rose": "#fb7185",
    "cloud": "#f8fafc",
    "slate": "#94a3b8",
}

PALETTE = {
    "base_bottom_plate": "#0d9488",
    "base_shell": "#14b8a6",
    "top_deck": "#5eead4",
    "pan_servo_bracket": "#22d3ee",
    "turntable": "#34d399",
    "yoke": "#8b5cf6",
    "pivot_spacer": "#fde047",
    "cradle_frame": "#fb923c",
    "camera_platform": "#fb7185",
    "foot": "#64748b",
}

BUILDERS = {
    "foot": B.foot,
    "base_bottom_plate": B.base_bottom_plate,
    "base_shell": B.base_shell,
    "top_deck": B.top_deck,
    "pan_servo_bracket": B.pan_servo_bracket,
    "turntable": B.turntable,
    "yoke": M.yoke,
    "pivot_spacer": M.pivot_spacer,
    "cradle_frame": M.cradle_frame,
    "camera_platform": M.camera_platform,
}

# name: (builder, ghost color, ghost alpha, moves with tilt)
REF_META = {
    "blaster": (R.ref_blaster, "#93c5fd", 0.090, True),
    "webcam": (R.ref_webcam, "#bfdbfe", 0.19, True),
    "pan_servo": (R.ref_servo_pan, "#c4b5fd", 0.15, False),
    "pan_horn": (R.ref_horn_pan, "#ddd6fe", 0.17, False),
    "tilt_servo": (R.ref_servo_tilt, "#c4b5fd", 0.17, False),
    "tilt_horn": (R.ref_horn_tilt, "#ddd6fe", 0.20, True),
    "lazy_susan": (R.ref_lazy_susan, "#94a3b8", 0.16, False),
    "bearing": (R.ref_608zz, "#e2e8f0", 0.19, False),
    "pivot_bolt": (R.ref_pivot_bolt, "#e2e8f0", 0.20, False),
    "lipo": (R.ref_lipo, "#86efac", 0.12, False),
    "adapter": (R.ref_adapter, "#f0abfc", 0.12, False),
    "esp32": (R.ref_esp32, "#67e8f9", 0.14, False),
    "alarm": (R.ref_alarm, "#fca5a5", 0.12, False),
    "fuse": (R.ref_fuse_holder, "#fdba74", 0.12, False),
    "estop": (R.ref_estop, "#f87171", 0.18, False),
    "rocker": (R.ref_rocker, "#fca5a5", 0.14, False),
    "trigger_servo": (R.ref_trigger_servo, "#fde68a", 0.36, True),
    "fire_module": (R.ref_fire_module, "#f0abfc", 0.14, False),
}

EXTERNAL_REFS = ["blaster", "webcam", "pan_servo", "pan_horn", "tilt_servo",
                 "tilt_horn", "bearing", "trigger_servo"]

VERIFY = json.loads((ROOT / "verification.json").read_text())

DARK_BG = dict(top="#040807", bottom="#0b1915", glow="#0f766e",
               glow_center=(0.50, 0.43), glow_radius=0.66, vignette=0.46,
               dots=True)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
PAPER = (246, 249, 253)
CYAN = (94, 234, 212)
AMBER = (251, 191, 36)
WHITE = (248, 250, 252)
ROSE = (251, 113, 133)
GREEN = (52, 211, 153)
JADE = (52, 211, 153)
VIOLET = (139, 92, 246)


# ---------------------------------------------------------------------------
# ZAMASU brand primitives
# ---------------------------------------------------------------------------
_MARK_CACHE: dict[tuple[int, bool], Image.Image] = {}


def zamasu_mark_image(size: int, tile: bool = True) -> Image.Image:
    """Reticle-Z monogram: segmented target ring, cardinal ticks and geometric Z."""
    key = (int(size), bool(tile))
    if key in _MARK_CACHE:
        return _MARK_CACHE[key]
    ss = 4
    S = int(size) * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tile:
        d.rounded_rectangle([2 * ss, 2 * ss, S - 2 * ss, S - 2 * ss],
                            radius=int(0.22 * S), fill=rgb(BRAND["obsidian"]) + (255,),
                            outline=rgb("#1d4238") + (255,), width=max(2, int(0.012 * S)))
        d.rounded_rectangle([int(0.05 * S), int(0.05 * S), int(0.95 * S), int(0.95 * S)],
                            radius=int(0.18 * S), outline=rgb("#12312a") + (255,),
                            width=max(1, int(0.005 * S)))
    cx = cy = S / 2.0
    r = 0.365 * S
    ring_w = max(2, int(0.028 * S))
    box = [cx - r, cy - r, cx + r, cy + r]
    for a0, a1, col in [(12, 78, BRAND["jade"]), (102, 168, BRAND["mint"]),
                        (192, 258, BRAND["violet"]), (282, 348, BRAND["jade"])]:
        d.arc(box, a0, a1, fill=rgb(col) + (255,), width=ring_w)
    # cardinal reticle ticks
    tick_col = rgb("#5eead4") + (215,)
    tick_in, tick_out = 0.405 * S, 0.455 * S
    tw = max(2, int(0.013 * S))
    d.line([(cx, cy - tick_in), (cx, cy - tick_out)], fill=tick_col, width=tw)
    d.line([(cx, cy + tick_in), (cx, cy + tick_out)], fill=tick_col, width=tw)
    d.line([(cx - tick_in, cy), (cx - tick_out, cy)], fill=tick_col, width=tw)
    d.line([(cx + tick_in, cy), (cx + tick_out, cy)], fill=tick_col, width=tw)
    # geometric Z: jade diagonal between white bars
    x0, x1 = 0.305 * S, 0.695 * S
    y0, y1 = 0.305 * S, 0.695 * S
    t = 0.098 * S
    d.line([(x1 - t * 0.70, y0 + t * 0.54), (x0 + t * 0.70, y1 - t * 0.54)],
           fill=rgb(BRAND["jade"]) + (255,), width=int(t * 1.03))
    rad = int(t * 0.26)
    d.rounded_rectangle([x0, y0, x1, y0 + t], radius=rad,
                        fill=rgb(BRAND["cloud"]) + (255,))
    d.rounded_rectangle([x0, y1 - t, x1, y1], radius=rad,
                        fill=rgb(BRAND["cloud"]) + (255,))
    out = im.resize((int(size), int(size)), Image.Resampling.LANCZOS)
    _MARK_CACHE[key] = out
    return out


def draw_zamasu_wordmark(draw: ImageDraw.ImageDraw, xy, size=64, fill=WHITE,
                         tracking=None, anchor="la") -> float:
    tracking = size * 0.15 if tracking is None else tracking
    return draw_tracked_text(draw, xy, "ZAMASU", size=size, fill=fill, bold=True,
                             tracking=tracking, anchor=anchor)


def draw_brand_header(canvas: Image.Image, d: ImageDraw.ImageDraw, x: int, y: int,
                      section: str, *, size: int = 40, mark_size: int = 60,
                      light: bool = False) -> tuple[int, int]:
    """Paste mark + tracked ZAMASU // SECTION title; returns (text_x, bottom_y)."""
    mark = zamasu_mark_image(mark_size)
    canvas.paste(mark, (int(x), int(y)), mark)
    tx = x + mark_size + 16
    ty = y + (mark_size - size) / 2 - 2
    brand_fill = BRAND["jade_dark"] if light else BRAND["jade"]
    w = draw_zamasu_wordmark(d, (tx, ty), size=size, fill=rgb(brand_fill))
    draw_text(d, (tx + w + 18, ty + 1), f"// {section}", size=size - 3,
              fill=INK if light else WHITE, bold=True)
    return tx, y + mark_size


def brand_rule(d, p0, p1, light: bool = False, width: int = 2):
    d.line([p0, p1], fill=(16, 185, 129) if light else (52, 211, 153),
           width=width)


# ---------------------------------------------------------------------------
# Geometry loading
# ---------------------------------------------------------------------------
_PART_CACHE: dict[str, Mesh] = {}
_REF_CACHE: dict[str, Mesh] = {}


def printed_parts(tol=0.22) -> dict[str, Mesh]:
    if not _PART_CACHE:
        for name, fn in BUILDERS.items():
            _PART_CACHE[name] = RL.mesh_from_shape(
                fn(), PALETTE[name], name=name, tol=tol, ang=0.30, specular=0.055)
    return _PART_CACHE


def reference_mesh(key: str, alpha: float | None = None, color: str | None = None,
                   tint: str | None = None, ghost: bool = True) -> Mesh:
    ckey = f"{key}:{alpha}:{color}:{tint}:{ghost}"
    if ckey not in _REF_CACHE:
        fn, col, al, _moving = REF_META[key]
        m = RL.mesh_from_shape(fn(), color or (tint if tint else col), name=key,
                               tol=0.24, ang=0.34, ghost=ghost,
                               alpha=al if alpha is None else alpha, specular=0.0)
        _REF_CACHE[ckey] = m
    return _REF_CACHE[ckey]


def ref_transformed(key, tilt=0.0, pan=0.0, offset_z=0.0) -> Mesh:
    _fn, _col, _alpha, moves = REF_META[key]
    m = reference_mesh(key)
    if moves and tilt:
        m = m.rotated_x_at(P.TILT_AXIS_Z, tilt)
    if tilt == 0.0 and pan == 0.0 and offset_z == 0.0:
        return m
    V = m.V.copy()
    if pan:
        a = math.radians(pan)
        c, s = math.cos(a), math.sin(a)
        x, y = V[:, 0].copy(), V[:, 1].copy()
        V[:, 0] = x * c - y * s
        V[:, 1] = x * s + y * c
    if offset_z:
        V[:, 2] += offset_z
    return Mesh(V, m.F, m.color, m.name, m.alpha, m.ghost, m.specular, m.shade, m.edges)


def part_transformed(name: str, tilt=0.0, pan=0.0, offset_z=0.0) -> Mesh:
    m = printed_parts()[name]
    if name in ("cradle_frame", "camera_platform") and tilt:
        m = m.rotated_x_at(P.TILT_AXIS_Z, tilt)
    V = m.V.copy()
    if pan and name not in ("foot", "base_bottom_plate", "base_shell", "top_deck",
                            "pan_servo_bracket"):
        a = math.radians(pan)
        c, s = math.cos(a), math.sin(a)
        x, y = V[:, 0].copy(), V[:, 1].copy()
        V[:, 0] = x * c - y * s
        V[:, 1] = x * s + y * c
    if offset_z:
        V[:, 2] += offset_z
    return Mesh(V, m.F, m.color, m.name, m.alpha, False, m.specular, m.shade, m.edges)


def add_feet(objects: list[Mesh], offset_z=0.0):
    for sx in (-1, 1):
        for sy in (-1, 1):
            objects.append(part_transformed("foot", offset_z=offset_z).translated(
                (sx * P.FOOT_XY, sy * P.FOOT_XY, 0)))


def assembly_objects(tilt=0.0, refs=EXTERNAL_REFS, ghost_alpha_scale=1.0,
                     include_parts=True, printed_ghost=False) -> list[Mesh]:
    objs: list[Mesh] = []
    if include_parts:
        add_feet(objs)
        for name in BUILDERS:
            if name == "foot":
                continue
            objs.append(part_transformed(name, tilt=tilt))
    for key in refs:
        m = ref_transformed(key, tilt=tilt)
        if ghost_alpha_scale != 1.0:
            m = Mesh(m.V, m.F, m.color, m.name, m.alpha * ghost_alpha_scale,
                     m.ghost, m.specular, m.shade, m.edges)
        objs.append(m)
    return objs


# ---------------------------------------------------------------------------
# Small drawing helpers
# ---------------------------------------------------------------------------
def dashed_line(draw, pts, fill, width=2, dash=10, gap=7):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 1e-6:
            continue
        ux, uy = dx / ln, dy / ln
        t = 0.0
        while t < ln:
            t2 = min(ln, t + dash)
            draw.line([(x0 + ux * t, y0 + uy * t), (x0 + ux * t2, y0 + uy * t2)],
                      fill=fill, width=width)
            t += dash + gap


def dashed_rect(draw, box, fill, width=2, dash=10, gap=7):
    x0, y0, x1, y1 = box
    dashed_line(draw, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)],
                fill, width=width, dash=dash, gap=gap)


def rounded_chip(draw, xy, text, text_size=18, fill=(30, 41, 59), text_fill=WHITE,
                 outline=None, pad_x=12, pad_y=7, bold=True, radius=10):
    f = font(text_size, bold=bold)
    x, y = xy
    tw = draw.textlength(text, font=f)
    box = [x, y, x + tw + 2 * pad_x, y + text_size + 2 * pad_y]
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2 if outline else 0)
    draw.text((x + pad_x, y + pad_y - 1), text, font=f, fill=text_fill)
    return box


def leader_line(draw, p0, p1, color=(100, 116, 139), width=2):
    draw.line([tuple(p0), tuple(p1)], fill=color, width=width)
    r = 4
    x, y = p0
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def paste_round(canvas: Image.Image, card: Image.Image, xy, radius=18, shadow=True):
    x, y = xy
    w, h = card.size
    if shadow:
        sh = Image.new("RGBA", (w + 28, h + 28), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([14, 18, 14 + w, 18 + h], radius=radius, fill=(15, 23, 42, 65))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        canvas.alpha_composite(sh, (x - 14, y - 14))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    card_rgba = card.convert("RGBA")
    card_rgba.putalpha(mask)
    canvas.alpha_composite(card_rgba, (x, y))


# ---------------------------------------------------------------------------
# 1. Hero render
# ---------------------------------------------------------------------------
def make_hero():
    objs = assembly_objects(refs=EXTERNAL_REFS)
    img, view = RL.render_scene(
        objs, 1800, 1260, az=37, el=24, box_px=(45, 25, 1755, 1215), ss=2,
        zoom=0.95, bg=DARK_BG, shadow=True, shadow_strength=0.55,
        shadow_blur=19)
    canvas = img.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    # subtle reticle corner brackets framing the render
    for cx, cy, sx, sy in [(36, 36, 1, 1), (1764, 36, -1, 1),
                           (36, 1224, 1, -1), (1764, 1224, -1, -1)]:
        d.line([(cx, cy), (cx + 34 * sx, cy)], fill=rgb(BRAND["jade"]) + (150,), width=3)
        d.line([(cx, cy), (cx, cy + 34 * sy)], fill=rgb(BRAND["jade"]) + (150,), width=3)

    # left: ZAMASU vertical brand lockup
    mark = zamasu_mark_image(118)
    canvas.paste(mark, (74, 112), mark)
    draw_zamasu_wordmark(d, (74, 250), size=64, fill=WHITE, tracking=10.5)
    d.line([(78, 342), (132, 342)], fill=rgb(BRAND["jade"]), width=4)
    draw_tracked_text(d, (76, 358), "CAMERA-GUIDED", size=17, fill=rgb(BRAND["jade"]),
                      bold=True, tracking=2.7)
    draw_tracked_text(d, (76, 388), "12 V AUTO-FIRE", size=18, fill=WHITE,
                      bold=True, tracking=2.2)
    draw_tracked_text(d, (76, 416), "FOAM-DART TURRET", size=18, fill=WHITE,
                      bold=True, tracking=2.2)
    draw_text(d, (76, 470), "DESIGN PACKAGE  /  01", size=14,
              fill=rgb(BRAND["mint"]), bold=True, mono=True)
    draw_text(d, (76, 497), "Editable CAD, ESP32 firmware,", size=15, fill=(148, 163, 184))
    draw_text(d, (76, 519), "vision host + safety architecture.", size=15, fill=(148, 163, 184))
    draw_text(d, (76, 559), "CAD-DERIVED VISUAL  ·  NOT A PHOTO", size=12,
              fill=(100, 116, 139), bold=True, mono=True)

    # right: system snapshot
    rx = 1726
    draw_tracked_text(d, (rx, 116), "SYSTEM SNAPSHOT", size=14, fill=rgb(BRAND["jade"]),
                      bold=True, tracking=2.4, anchor="ra")
    d.line([(1504, 142), (rx, 142)], fill=rgb("#1f4b40"), width=2)
    rows = [
        ("ENVELOPE LIMIT", "250 × 250 × 300 mm"),
        ("PRINTED PARTS", "10 unique · 13 instances"),
        ("MOTION ENVELOPE", "Pan ±120° · Tilt ±10°"),
        ("AUTO-FIRE TRIGGER", "MG90S + 2 mm Bowden*"),
        ("HARDWARE INTERLOCK", "E-stop contactor + fire-enable"),
    ]
    y = 164
    for label, value in rows:
        draw_tracked_text(d, (rx, y), label, size=12, fill=(100, 116, 139),
                          bold=True, tracking=1.7, anchor="ra")
        draw_text(d, (rx, y + 19), value, size=17, fill=WHITE, bold=True, anchor="ra")
        d.line([(1532, y + 51), (rx, y + 51)], fill=(30, 65, 55, 180), width=1)
        y += 68
    draw_text(d, (rx, y + 4), "*Bowden / trigger linkage not modeled", size=12,
              fill=rgb(BRAND["rose"]), anchor="ra")
    draw_text(d, (rx, y + 23), "Firmware + physical interlocks unverified", size=12,
              fill=rgb(BRAND["rose"]), anchor="ra")

    box = rounded_chip(
        d, (34, 1198),
        "ZAMASU  ·  CAD-derived render  ·  10 printed parts / 13 instances  ·  ghost = purchased reference envelope",
        text_size=17, fill=(6, 13, 11), text_fill=(148, 163, 184),
        outline=rgb("#1f4b40"), pad_x=14, pad_y=7, bold=False)
    RL.save_image(canvas.convert("RGB"), OUT / "hero_turret.png")
    return canvas.convert("RGB"), view


# ---------------------------------------------------------------------------
# 2. Annotated overview
# ---------------------------------------------------------------------------
def make_annotated_overview():
    W, H = 1920, 1280
    objs = assembly_objects(refs=EXTERNAL_REFS)
    img, view = RL.render_scene(
        objs, W, H, az=37, el=24, box_px=(30, 125, 1385, 1235), ss=2,
        zoom=0.94, bg=DARK_BG, shadow=True, shadow_strength=0.55,
        shadow_blur=18)
    canvas = img.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")
    tx, _ = draw_brand_header(canvas, d, 54, 30, "ASSEMBLY OVERVIEW", size=40, mark_size=62)
    draw_text(d, (tx, 102),
              "Camera-guided 12 V auto-fire foam-dart turret  ·  actual CAD geometry + ghosted reference envelopes",
              size=20, fill=(148, 163, 184))

    # anchors: number, world point, title, detail, colour
    callouts = [
        ("1", (90, 45, 35), "Base stack", "200 × 200 × 56 mm  ·  shell + deck + floor", PALETTE["base_shell"]),
        ("2", (52, 15, 68), "Turntable", "Ø176 mm  ·  4 in lazy-Susan stack", PALETTE["turntable"]),
        ("3", (29, -20, 200), "Tilt yoke", "69 × 104 × 156 mm  ·  ±10° cradle axis", PALETTE["yoke"]),
        ("4", (36, -53, 158), "Cradle + trigger bracket", "integrated MG90S shelf/cutout", PALETTE["cradle_frame"]),
        ("5", (35, -25, 264), "Camera platform", "100 × 100 × 4 mm  ·  Z 261.5–265.5", PALETTE["camera_platform"]),
        ("6", (39.5, -51.25, 150), "MG90S trigger servo", "ghost  ·  body 22.8 × 12.4 × 28.5 mm", "#fde68a"),
        ("7", (-5, 70, 224), "Blaster envelope", "ghost  ·  220 × 165 × 40 mm reference", "#93c5fd"),
        ("8", (0, -5, 282), "1080p USB webcam", "ghost  ·  94 × 24 × 29 mm envelope", "#bfdbfe"),
    ]
    panel_box = (1416, 148, 1884, 1234)
    d.rounded_rectangle(panel_box, radius=22, fill=(6, 13, 11, 230),
                        outline=(31, 75, 64), width=2)
    draw_text(d, (1444, 172), "COMPONENT KEY", size=22, fill=rgb(BRAND["mint"]), bold=True)
    y = 218
    for num, p, title, detail, col in callouts:
        sx, sy = view.project([p])[0]
        # badge + halo at the actual 3D feature
        d.ellipse([sx - 23, sy - 23, sx + 23, sy + 23], fill=(6, 13, 11, 228),
                  outline=rgb(col), width=3)
        d.text((sx, sy - 1), num, font=font(22, bold=True), fill=WHITE, anchor="mm")
        # matching legend row
        cb = rgb(col)
        d.rounded_rectangle([1443, y + 4, 1464, y + 25], radius=5, fill=cb)
        draw_text(d, (1478, y), title, size=23, fill=WHITE, bold=True)
        draw_text(d, (1478, y + 31), detail, size=18, fill=(148, 163, 184))
        y += 92
    draw_text(d, (1444, y + 8), "Printed parts are opaque; purchased items", size=18,
              fill=(100, 116, 139))
    draw_text(d, (1444, y + 34), "are reference envelopes, not manufacturing CAD.", size=18,
              fill=(100, 116, 139))
    draw_text(d, (1444, y + 80), "Internal electronics are omitted here —", size=18,
              fill=(100, 116, 139))
    draw_text(d, (1444, y + 106), "see power_interlock.png and BOM.md.", size=18,
              fill=(100, 116, 139))
    RL.save_image(canvas.convert("RGB"), OUT / "annotated_overview.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 3. Exploded printed-parts view
# ---------------------------------------------------------------------------
EXPLODE_OFFSETS = {
    "foot": 0,
    "base_bottom_plate": 58,
    "pan_servo_bracket": 75,
    "base_shell": 168,
    "top_deck": 278,
    "turntable": 372,
    "yoke": 512,
    "cradle_frame": 675,
    "trigger_servo": 675,
    "camera_platform": 900,
}


def make_exploded():
    W, H = 1840, 1460
    bg = dict(top="#f7fcfb", bottom="#e2f0eb", glow="#ffffff",
              glow_center=(0.42, 0.40), glow_radius=1.0, vignette=0.04, dots=False)
    objs: list[Mesh] = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(part_transformed("foot").translated((sx * P.FOOT_XY, sy * P.FOOT_XY, 0)))
    for name in ["base_bottom_plate", "pan_servo_bracket", "base_shell", "top_deck",
                 "turntable", "yoke", "cradle_frame", "camera_platform"]:
        objs.append(part_transformed(name, offset_z=EXPLODE_OFFSETS[name]))
    # ghost trigger servo sits in its bracket for context
    objs.append(ref_transformed("trigger_servo", offset_z=EXPLODE_OFFSETS["trigger_servo"]))

    img, view = RL.render_scene(
        objs, W, H, az=35, el=17, box_px=(490, 160, 1350, 1360), ss=2,
        zoom=0.99, bg=bg, shadow=True, shadow_strength=0.26,
        shadow_blur=14)
    canvas = img.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")
    tx, _ = draw_brand_header(canvas, d, 64, 30, "EXPLODED ASSEMBLY", size=42, mark_size=60, light=True)
    draw_text(d, (tx, 100),
              "10 unique printable STLs  ·  13 printed instances  ·  986 cm³ solid PETG ≈ 1.25 kg  ·  exaggerated Z gaps",
              size=22, fill=MUTED)
    d.line([(64, 138), (W - 64, 138)], fill=(188, 214, 205), width=2)

    rows = [
        ("foot", "Foot  ×4", "22.1 × 22.1 × 10.0 mm  ·  3.8 cm³", "TPU or PETG feet, 10 mm stack", PALETTE["foot"]),
        ("base_bottom_plate", "Base bottom plate", "200.1 × 200.1 × 18.0 mm  ·  167.5 cm³", "electronics bay + pan servo bracket", PALETTE["base_bottom_plate"]),
        ("pan_servo_bracket", "Pan servo bracket", "53.0 × 48.0 × 4.0 mm  ·  7.3 cm³", "STS3215 pan servo mount", PALETTE["pan_servo_bracket"]),
        ("base_shell", "Base shell", "200.1 × 200.1 × 38.0 mm  ·  115.0 cm³", "R24 corners; E-stop/rocker/vent features", PALETTE["base_shell"]),
        ("top_deck", "Top deck", "200.1 × 200.1 × 4.0 mm  ·  145.2 cm³", "pan bearing seat + fastening ring", PALETTE["top_deck"]),
        ("turntable", "Turntable", "176.0 × 175.5 × 17.4 mm  ·  157.4 cm³", "pan stage, ±120° soft-limited", PALETTE["turntable"]),
        ("yoke", "Tilt yoke", "69.4 × 104.0 × 156.0 mm  ·  180.9 cm³", "cradle pivot bearings + tilt servo", PALETTE["yoke"]),
        ("cradle_frame", "Cradle + trigger bracket", "87.4 × 188.0 × 175.0 mm  ·  158.3 cm³", "integrated MG90S shelf, cutout + ears", PALETTE["cradle_frame"]),
        ("camera_platform", "Camera platform", "100.0 × 100.0 × 4.0 mm  ·  39.4 cm³", "Z 261.5–265.5; 6.0 mm above blaster top", PALETTE["camera_platform"]),
    ]
    # world-frame anchors (explode offsets are applied once below)
    anchors = {
        "foot": (P.FOOT_XY, P.FOOT_XY, 5),
        "base_bottom_plate": (80, -40, 18),
        "pan_servo_bracket": (-10, 20, 16),
        "base_shell": (-68, -40, 35),
        "top_deck": (65, 30, 54),
        "turntable": (-55, -45, 63),
        "yoke": (28, -45, 150),
        "cradle_frame": (40, -50, 158),
        "camera_platform": (35, 30, 264),
    }
    sides = {"foot": "L", "base_bottom_plate": "R", "pan_servo_bracket": "L",
             "base_shell": "R", "top_deck": "L", "turntable": "R",
             "yoke": "L", "cradle_frame": "R", "camera_platform": "L"}
    # project anchors, then assign collision-free vertical slots from top to bottom
    proj = {}
    for key in anchors:
        ax, ay, az = anchors[key]
        proj[key] = tuple(float(v) for v in view.project(
            [(ax, ay, az + EXPLODE_OFFSETS.get(key, 0))])[0])
    side_items = {"L": [], "R": []}
    for key, title, spec, note, col in rows:
        side_items[sides[key]].append((key, title, spec, note, col))
    label_layout = {}
    BOX_W, BOX_H, GAP = 448, 96, 20
    for side, items in side_items.items():
        arr = sorted(items, key=lambda it: proj[it[0]][1])
        y_prev = 180 - GAP
        for it in arr:
            desired = proj[it[0]][1] - BOX_H / 2
            y = max(desired, y_prev + GAP + BOX_H)
            label_layout[it[0]] = y
            y_prev = y
        overflow = (y_prev + GAP) - (H - 84)
        if overflow > 0:
            shift = overflow / max(len(arr), 1)
            for it in arr:
                label_layout[it[0]] = max(170, label_layout[it[0]] - shift)

    for idx, (key, title, spec, note, col) in enumerate(rows, start=1):
        px, py = proj[key]
        side = sides[key]
        by = label_layout[key]
        if side == "L":
            lx = 40
            box = [lx, by, lx + BOX_W, by + BOX_H]
            leader_end = (lx + BOX_W, by + BOX_H / 2)
        else:
            lx = W - 40 - BOX_W
            box = [lx, by, lx + BOX_W, by + BOX_H]
            leader_end = (lx, by + BOX_H / 2)
        d.rounded_rectangle(box, radius=14, fill=(255, 255, 255, 238),
                            outline=(188, 214, 205), width=2)
        d.rounded_rectangle([lx + 12, by + 14, lx + 19, by + BOX_H - 14],
                            radius=4, fill=rgb(col))
        draw_text(d, (lx + 32, by + 11), title, size=23, fill=INK, bold=True)
        draw_text(d, (lx + 32, by + 45), spec, size=16, fill=(30, 41, 59), bold=True, mono=True)
        draw_text(d, (lx + 32, by + 69), note, size=16, fill=MUTED)
        # leader line: stops cleanly at the label box edge
        mid = (leader_end[0], by + BOX_H / 2)
        leader_line(d, (px, py), mid, color=(100, 116, 139), width=2)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=rgb(col),
                  outline=(255, 255, 255), width=3)
        d.text((px, py - 1), str(idx), font=font(18, bold=True), fill=WHITE, anchor="mm")
    draw_text(d, (64, H - 44),
              "ZAMASU  ·  exploded along Z for legibility only  ·  ghost yellow = MG90S trigger servo reference envelope (not printed)  ·  CAD render — not a photo.",
              size=18, fill=MUTED)
    RL.save_image(canvas.convert("RGB"), OUT / "turret_exploded.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 4. Printed-parts gallery and individual cards
# ---------------------------------------------------------------------------
PART_CARD_META = [
    ("base_bottom_plate", "Base bottom plate", 34, 34, "200.1 × 200.1 × 18.0 mm"),
    ("base_shell", "Base shell", 34, 26, "200.1 × 200.1 × 38.0 mm"),
    ("top_deck", "Top deck", 34, 38, "200.1 × 200.1 × 4.0 mm"),
    ("pan_servo_bracket", "Pan servo bracket", 34, 36, "53.0 × 48.0 × 4.0 mm"),
    ("turntable", "Turntable", 34, 28, "176.0 × 175.5 × 17.4 mm"),
    ("yoke", "Tilt yoke", 34, 20, "69.4 × 104.0 × 156.0 mm"),
    ("pivot_spacer", "Pivot spacer", 34, 30, "12.0 × 12.0 × 4.0 mm"),
    ("cradle_frame", "Cradle + trigger bracket", 28, 20, "87.4 × 188.0 × 175.0 mm"),
    ("camera_platform", "Camera platform", 34, 34, "100.0 × 100.0 × 4.0 mm"),
    ("foot", "Foot (×4)", 34, 30, "22.1 × 22.1 × 10.0 mm"),
]


def make_parts_gallery():
    light_bg = dict(top="#f8fcfa", bottom="#e2f0eb", glow="#ffffff", glow_center=(0.5, 0.38),
                    glow_radius=0.95, vignette=0.05, dots=False)
    raw_cards = []
    for name, title, az, el, dims in PART_CARD_META:
        stl = ROOT / "stl" / f"{name}.stl"
        m = RL.mesh_from_stl(stl, PALETTE[name], name=name, specular=0.045)
        raw, view = RL.render_scene(
            [m], 640, 450, az=az, el=el, box_px=(70, 45, 570, 400), ss=2,
            zoom=0.96, bg=light_bg, shadow=True, shadow_strength=0.22,
            shadow_blur=10)
        raw_cards.append((name, title, dims, raw, m))

        # individual card file (720 x 610)
        CW, CH = 720, 610
        card = RL.background_gradient(CW, CH, **light_bg).convert("RGBA")
        cd = ImageDraw.Draw(card, "RGBA")
        cd.rounded_rectangle([22, 22, CW - 22, CH - 22], radius=24,
                             fill=(255, 255, 255, 192), outline=(188, 214, 205), width=2)
        cd.rounded_rectangle([46, 48, 58, 340], radius=5, fill=rgb(PALETTE[name]))
        card.alpha_composite(raw.convert("RGBA"), (40, 42))
        cd = ImageDraw.Draw(card, "RGBA")
        draw_text(cd, (48, 492), title, size=34, fill=INK, bold=True)
        draw_text(cd, (48, 537), dims, size=23, fill=(51, 65, 85), bold=True, mono=True)
        v = VERIFY["parts"][name]
        vol_cm3 = v["volume_mm3"] / 1000.0
        inst = 4 if name == "foot" else 1
        draw_text(cd, (48, 572), f"{vol_cm3:.2f} cm³  ·  {inst}× instance{'s' if inst > 1 else ''}  ·  watertight STL", size=19, fill=MUTED)
        bw = tracked_text_width(cd, "ZAMASU", size=16, bold=True, tracking=2.4)
        draw_tracked_text(cd, (CW - 46, 575), "ZAMASU", size=16, fill=rgb(BRAND["jade_dark"]),
                          bold=True, tracking=2.4, anchor="ra")
        bm = zamasu_mark_image(28)
        card.paste(bm, (int(CW - 46 - bw - 10 - 28), 558), bm)
        RL.save_image(card.convert("RGB"), PARTS_OUT / f"{name}.png")

    # contact sheet
    SW, SH = 2260, 1120
    sheet = RL.background_gradient(SW, SH, **light_bg).convert("RGBA")
    d = ImageDraw.Draw(sheet, "RGBA")
    tx, _ = draw_brand_header(sheet, d, 64, 30, "PRINTED PARTS ATLAS", size=42, mark_size=60, light=True)
    draw_text(d, (tx, 100),
              "10 unique parts  ·  13 printed instances  ·  print-oriented STL meshes at true proportions  ·  220 × 220 mm-class bed",
              size=22, fill=MUTED)
    d.line([(64, 142), (SW - 64, 142)], fill=(188, 214, 205), width=2)
    cols, rows = 5, 2
    gap_x, gap_y = 26, 34
    cell_w = (SW - 128 - (cols - 1) * gap_x) // cols
    img_h = 260
    top_y = 172
    for i, (name, title, dims, raw, mesh) in enumerate(raw_cards):
        c, r = i % cols, i // cols
        x = 64 + c * (cell_w + gap_x)
        y = top_y + r * (img_h + 105 + gap_y)
        card = Image.new("RGBA", (cell_w, img_h + 100), (255, 255, 255, 236))
        card_rgb = raw.resize((cell_w, img_h), Image.Resampling.LANCZOS).convert("RGBA")
        card.paste(card_rgb, (0, 0))
        cd = ImageDraw.Draw(card, "RGBA")
        cd.rectangle([0, 0, 10, img_h + 100], fill=rgb(PALETTE[name]) + (255,))
        v = VERIFY["parts"][name]
        vol = v["volume_mm3"] / 1000.0
        inst = 4 if name == "foot" else 1
        cd.text((24, img_h + 12), title, font=font(26, bold=True), fill=INK)
        cd.text((24, img_h + 48), dims, font=font(18, mono=True), fill=(51, 65, 85))
        cd.text((24, img_h + 73), f"{vol:.1f} cm³  ·  {inst}×  ·  {len(mesh.F):,} STL faces", font=font(17), fill=MUTED)
        paste_round(sheet, card, (x, y), radius=16, shadow=True)
    draw_text(d, (64, SH - 38),
              "ZAMASU  ·  Generated from stl/*.stl  ·  print settings, supports and coupons in docs/PRINTING.md  ·  CAD renders — not physical photos.",
              size=18, fill=MUTED)
    RL.save_image(sheet.convert("RGB"), OUT / "parts_gallery.png")
    return sheet


# ---------------------------------------------------------------------------
# 5. Dimensioned orthographic sheet
# ---------------------------------------------------------------------------
def _proj(view, offset, pts):
    """World points -> final canvas pixel coords (view origin + paste offset)."""
    p = view.project(np.atleast_2d(np.asarray(pts, dtype=float)))
    return p + np.asarray(offset, dtype=float)[None, :]


def make_dimensions():
    W, H = 2040, 1450
    panel_fill = "#eef8f4"
    canvas = RL.background_gradient(
        W, H, top="#f8fcfa", bottom="#e2f0eb", glow="#ffffff",
        glow_center=(0.5, 0.35), glow_radius=0.9, vignette=0.035, dots=False).convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")
    # faint engineering-paper grid
    for gx in range(0, W, 40):
        d.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 18), width=1)
    for gy in range(0, H, 40):
        d.line([(0, gy), (W, gy)], fill=(148, 163, 184, 18), width=1)

    tx, _ = draw_brand_header(canvas, d, 64, 26, "DIMENSIONED ENVELOPE & STACK-UP", size=40, mark_size=58, light=True)
    draw_text(d, (tx, 92),
              "Units: mm  ·  static envelope 200.12 W × 222.06 L × 294.53 H  ·  ±10° tilt sweep up to 245.31 L × 295.64 H  ·  hard limit 250 W × 250 L × 300 H",
              size=20, fill=MUTED)
    draw_tracked_text(d, (W - 64, 48), "CAMERA-GUIDED  ·  12 V AUTO-FIRE  ·  CAD-DERIVED", size=13,
                      fill=rgb(BRAND["jade_dark"]), bold=True, tracking=1.8, anchor="ra")
    d.line([(64, 142), (W - 64, 142)], fill=(188, 214, 205), width=2)

    P_W, P_H = 930, 1100
    panels = {
        "front": dict(px=60, py=180, az=0.0, el=0.0,
                      title="FRONT ELEVATION", sub="X–Z plane · looking along −Y · +X screen right"),
        "side": dict(px=1050, py=180, az=90.0, el=0.0,
                     title="RIGHT-SIDE ELEVATION", sub="from +X · muzzle +Y toward screen left"),
    }
    flat = dict(top=panel_fill, bottom=panel_fill, glow=None, vignette=0.0, dots=False)
    refs = ["blaster", "webcam", "tilt_servo", "tilt_horn", "trigger_servo", "bearing"]
    objs = assembly_objects(refs=refs, ghost_alpha_scale=1.15)

    views = {}
    for tag, info in panels.items():
        px, py = info["px"], info["py"]
        # panel card
        d.rounded_rectangle([px, py, px + P_W, py + P_H], radius=26,
                            fill=panel_fill, outline=(188, 214, 205), width=2)
        tex, view = RL.render_scene(
            objs, P_W, P_H, az=info["az"], el=info["el"],
            box_px=(170, 130, 700, 870), ss=2, bg=flat, shadow=False)
        views[tag] = (view, px, py)
        canvas.paste(tex, (px, py))
        # re-create draw after paste
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_text(d, (px + 26, py + 22), info["title"], size=25, fill=INK, bold=True)
        draw_text(d, (px + 26, py + 55), info["sub"], size=16, fill=MUTED)
        d.line([(px + 26, py + 86), (px + P_W - 26, py + 86)], fill=(188, 214, 205), width=2)

    # ---------------- front elevation annotations
    view, px, py = views["front"]
    off = (px, py)
    def fp(*pts):
        if len(pts) == 1 and not isinstance(pts[0][0], (int, float)):
            pts = pts[0]
        return _proj(view, off, list(pts))
    # hard envelope dashed rectangle (extent check; centered for illustration)
    hard_f = fp([(-125, 0, 0), (125, 0, 0), (125, 0, 300), (-125, 0, 300), (-125, 0, 0)])
    dashed_line(d, [tuple(p) for p in hard_f], fill=(217, 119, 6), width=3, dash=14, gap=8)
    chip_box = [hard_f[0, 0] + 12, hard_f[3, 1] + 10, hard_f[0, 0] + 352, hard_f[3, 1] + 42]
    d.rounded_rectangle(chip_box, radius=9, fill=(254, 243, 199, 240), outline=(245, 158, 11), width=2)
    draw_text(d, (chip_box[0] + 12, chip_box[1] + 5), "hard limit 250 W × 300 H", size=17, fill=(146, 64, 14), bold=True)

    # static width dimension below
    p0, p1 = fp((-100.06, -140, -24), (100.06, -140, -24))
    RL.dimension(d, p0, p1, "200.12 static width", color=(4, 120, 87), width=3,
                 size=19, offset=22, text_fill=(15, 23, 42), bg=(255, 255, 255))
    # hard width arrow above the dashed box top
    p0, p1 = fp((-125, 0, 300), (125, 0, 300))
    RL.dimension(d, p0, p1, "250 hard width", color=(217, 119, 6), width=2,
                 size=16, offset=-16, text_fill=(146, 64, 14), bg=(254, 243, 199))
    # height dimension on right
    p0, p1 = fp((148, 0, 0), (148, 0, 294.53))
    RL.dimension(d, p0, p1, "294.53 H", color=(4, 120, 87), width=3,
                 size=18, offset=12, text_fill=(15, 23, 42), bg=(255, 255, 255))
    # floor baseline tick
    pz0 = fp(-148, 0, 0)[0]
    draw_text(d, (pz0[0] + 4, pz0[1] - 20), "Z = 0", size=15, fill=(100, 116, 139), bold=True)
    # top-of-base reference note
    draw_text(d, (px + 26, py + P_H - 52),
              "Base footprint 200 × 200 mm (R24 corners)  ·  feet 10 mm high  ·  deck top Z = 56 mm",
              size=16, fill=MUTED)
    draw_text(d, (px + 26, py + P_H - 28),
              "Static height is set by webcam top Z = 294.5 mm (ghost envelope).",
              size=16, fill=MUTED)

    # ---------------- side elevation annotations
    view, px, py = views["side"]
    off = (px, py)
    def sp(*pts):
        if len(pts) == 1 and not isinstance(pts[0][0], (int, float)):
            pts = pts[0]
        return _proj(view, off, list(pts))
    hard_s = sp([(0, 125, 0), (0, -125, 0), (0, -125, 300), (0, 125, 300), (0, 125, 0)])
    dashed_line(d, [tuple(p) for p in hard_s], fill=(217, 119, 6), width=3, dash=14, gap=8)
    # hard box corners order: [left-bottom, right-bottom, right-top, left-top, left-bottom]
    chip_box = [hard_s[3, 0] + 12, hard_s[3, 1] + 10, hard_s[3, 0] + 360, hard_s[3, 1] + 42]
    d.rounded_rectangle(chip_box, radius=9, fill=(254, 243, 199, 240), outline=(245, 158, 11), width=2)
    draw_text(d, (chip_box[0] + 12, chip_box[1] + 5), "hard limit 250 L × 300 H", size=17, fill=(146, 64, 14), bold=True)

    # static length below
    p0, p1 = sp((0, 110.0, -24), (0, -112.06, -24))
    RL.dimension(d, p0, p1, "222.06 static length", color=(4, 120, 87), width=3,
                 size=19, offset=20, text_fill=(15, 23, 42), bg=(255, 255, 255))
    # sweep length below (deeper)
    p0, p1 = sp((0, 122.65, -47), (0, -122.65, -47))
    RL.dimension(d, p0, p1, "245.31 sweep length (±10°)", color=(190, 24, 93), width=3,
                 size=18, offset=18, text_fill=(131, 24, 67), bg=(253, 242, 248))
    # static height right
    p0, p1 = sp((0, -148, 0), (0, -148, 294.53))
    RL.dimension(d, p0, p1, "294.53 H", color=(4, 120, 87), width=3,
                 size=18, offset=12, text_fill=(15, 23, 42), bg=(255, 255, 255))
    # muzzle direction reminder
    xm0, ym0 = px + 620, py + 184
    arrow(d, (xm0, ym0), (xm0 - 110, ym0), color=(71, 85, 105), width=4, head=14)
    draw_text(d, (xm0 - 58, ym0 - 30), "+Y muzzle", size=16, fill=(51, 65, 85), bold=True)
    draw_text(d, (px + 26, py + P_H - 52),
              "Tilt axis at Z = 173 mm; sweep envelope reaches 295.64 mm H at −10° (webcam/cradle ghosts).",
              size=16, fill=MUTED)
    draw_text(d, (px + 26, py + P_H - 28),
              "Hard box centered on turret axis for illustration; verification checks total extents.",
              size=16, fill=MUTED)

    # ---------------- footer / stack strip
    d.line([(64, 1302), (W - 64, 1302)], fill=(188, 214, 205), width=2)
    draw_text(d, (64, 1318), "Z STACK-UP (mm)", size=18, fill=(4, 120, 87), bold=True)
    draw_text(d, (64, 1348),
              "0 floor  →  10 feet top  →  28 bottom-plate top  →  52 shell top  →  56 deck top  →  70 turntable top  →  173 tilt axis",
              size=19, fill=(30, 41, 59), bold=True)
    draw_text(d, (64, 1380),
              "→  261.5 camera-platform bottom  →  265.5 platform top  →  270.5 blaster envelope top  →  294.5 webcam top  ·  auto-fire MG90S shelf Z 157–160, shaft tip Z 174",
              size=19, fill=(30, 41, 59), bold=True)
    draw_text(d, (W - 64, 1412),
              "ZAMASU  ·  CAD-derived orthographic renders of actual geometry · ghost = purchased reference envelopes · checked against verification.json · not a physical measurement",
              size=15, fill=(100, 116, 139), anchor="ra")
    RL.save_image(canvas.convert("RGB"), OUT / "turret_dimensions.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 6. Tilt sweep + motion limits
# ---------------------------------------------------------------------------
def _recolor(m: Mesh, color, alpha: float, ghost=True) -> Mesh:
    return Mesh(m.V.copy(), m.F, rgb(color), m.name, alpha, ghost, 0.0, m.shade, m.edges)


def _tilted_group(deg: float, tint: str, alpha_parts: float, alpha_refs: float) -> list[Mesh]:
    out = []
    for name in ("cradle_frame", "camera_platform"):
        m = printed_parts()[name].rotated_x_at(P.TILT_AXIS_Z, deg)
        out.append(_recolor(m, tint, alpha_parts, ghost=True))
    for key in ("blaster", "webcam", "tilt_horn", "trigger_servo"):
        m = reference_mesh(key).rotated_x_at(P.TILT_AXIS_Z, deg)
        out.append(_recolor(m, tint, alpha_refs, ghost=True))
    return out


def _arc_arrow(d, center, radius, start_deg, end_deg, color, width=4, head=10):
    """Draw a PIL arc from start to end with arrowhead at end (angles PIL convention)."""
    cx, cy = center
    d.arc([cx - radius, cy - radius, cx + radius, cy + radius],
          start=start_deg, end=end_deg, fill=color, width=width)
    a = math.radians(end_deg)
    tip = (cx + radius * math.cos(a), cy + radius * math.sin(a))
    # tangent direction (clockwise positive in PIL => increasing angle)
    t = (-math.sin(a), math.cos(a))
    n = (math.cos(a), math.sin(a))
    base = (tip[0] - t[0] * head, tip[1] - t[1] * head)
    p1 = (base[0] + n[0] * head * 0.6, base[1] + n[1] * head * 0.6)
    p2 = (base[0] - n[0] * head * 0.6, base[1] - n[1] * head * 0.6)
    d.polygon([tip, p1, p2], fill=color)


def make_motion_envelope():
    W, H = 1920, 1260
    # assemble scene: static printed structure + level moving group + ±10° ghosts
    objs: list[Mesh] = []
    add_feet(objs)
    for name in ("base_bottom_plate", "base_shell", "top_deck", "pan_servo_bracket",
                 "turntable"):
        objs.append(part_transformed(name))
    # X-ray the yoke cheek so the rotating cradle inside it stays visible
    objs.append(_recolor(printed_parts()["yoke"], "#c084fc", 0.22, ghost=True))
    for name in ("cradle_frame", "camera_platform"):
        objs.append(part_transformed(name))
    for key, alpha in (("blaster", 0.065), ("webcam", 0.16), ("tilt_servo", 0.14),
                       ("tilt_horn", 0.17), ("trigger_servo", 0.22)):
        m = ref_transformed(key)
        objs.append(Mesh(m.V, m.F, m.color, m.name, alpha, True, 0.0, m.shade))
    # sweep ghosts (draw after opaque; stronger tint on the printed housings)
    objs += _tilted_group(-10.0, "#38bdf8", 0.150, 0.045)
    objs += _tilted_group(+10.0, "#f472b6", 0.135, 0.045)

    img, view = RL.render_scene(
        objs, W, H, az=90, el=0, box_px=(55, 150, 1345, 1005), ss=2,
        zoom=0.97, bg=DARK_BG, shadow=True, shadow_strength=0.45, shadow_blur=16)
    canvas = img.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")
    tx, _ = draw_brand_header(canvas, d, 54, 28, "TILT SWEEP & MOTION LIMITS", size=40, mark_size=62)
    draw_text(d, (tx, 98),
              "Actual side-elevation geometry at 0° and ±10° tilt  ·  pan/tilt soft limits enforced by ESP32 firmware and host",
              size=20, fill=(148, 163, 184))

    def P(y, z, x=0.0):
        return tuple(float(v) for v in view.project([(x, y, z)])[0])

    # hard envelope dashed rectangle on side view (world y=+125 left, y=-125 right)
    pts = [P(125, 0), P(-125, 0), P(-125, 300), P(125, 300)]
    dashed_line(d, pts + [pts[0]], fill=(251, 191, 36), width=3, dash=14, gap=9)
    # static (0°) length dimension below
    RL.dimension(d, P(110.0, -24), P(-112.06, -24), "222.06 mm static length", color=(125, 211, 252),
                 width=3, size=19, offset=22, text_fill=WHITE, bg=(7, 15, 13))
    # sweep length dimension further below
    RL.dimension(d, P(122.65, -52), P(-122.65, -52), "245.31 mm sweep length", color=(244, 114, 182),
                 width=3, size=19, offset=20, text_fill=WHITE, bg=(7, 15, 13))
    # height dimension on right (screen x ~ right of hard box)
    p0, p1 = P(-154, 0), P(-154, 294.53)
    RL.dimension(d, p0, p1, "294.53", color=(125, 211, 252), width=3, size=18,
                 offset=14, text_fill=WHITE, bg=(7, 15, 13))
    # hard envelope label (inside the dashed box, clear of the subtitle)
    hx, hy = P(125, 300)
    rounded_chip(d, (hx + 12, hy + 12), "hard envelope 250 L × 300 H", text_size=17,
                 fill=(66, 32, 6), text_fill=(253, 230, 138), outline=(217, 119, 6))
    # tilt axis marker
    ax, ay = P(0, 173)
    d.line([(ax - 15, ay), (ax + 15, ay)], fill=(253, 224, 71), width=3)
    d.line([(ax, ay - 15), (ax, ay + 15)], fill=(253, 224, 71), width=3)
    d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], outline=(253, 224, 71), width=2)
    axis_label = (ax - 248, ay - 130)
    d.rounded_rectangle([axis_label[0], axis_label[1], axis_label[0] + 218, axis_label[1] + 36],
                        radius=9, fill=(7, 15, 13, 235), outline=(180, 83, 9), width=2)
    draw_text(d, (axis_label[0] + 12, axis_label[1] + 7), "tilt axis  Z = 173 mm", size=17,
              fill=(253, 224, 71), bold=True)
    d.line([(axis_label[0] + 218, axis_label[1] + 18), (ax, ay)], fill=(253, 224, 71), width=2)

    # legend stacked in the left margin, clear of dimensions
    lx, ly = 64, 160
    for txt, col in [("solid = 0° static", (226, 232, 240)),
                     ("cyan ghost = −10° tilt", (125, 211, 252)),
                     ("pink ghost = +10° tilt", (249, 168, 212))]:
        d.rounded_rectangle([lx, ly + 2, lx + 18, ly + 20], radius=4, fill=col)
        draw_text(d, (lx + 28, ly), txt, size=18, fill=(203, 213, 225))
        ly += 30
    draw_text(d, (66, 1218),
              "ZAMASU  ·  ghost moving group = cradle, camera platform, blaster/webcam envelopes, tilt horn and MG90S trigger servo  ·  CAD-derived render; not a physical photo.",
              size=17, fill=(100, 116, 139))

    # right panel
    PX0, PY0, PX1, PY1 = 1375, 130, 1880, 1215
    d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=24, fill=(7, 15, 13, 235),
                        outline=(37, 78, 67), width=2)
    draw_text(d, (PX0 + 28, PY0 + 26), "MOTION ENVELOPE", size=23, fill=(125, 211, 252), bold=True)

    # Pan gauge
    gx, gy, gr = PX0 + 128, PY0 + 190, 74
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(26, 76, 66), width=2)
    for ang in range(-120, 121, 30):
        a = math.radians(ang)
        x0, y0 = gx + (gr - 10) * math.sin(a), gy - (gr - 10) * math.cos(a)
        x1, y1 = gx + gr * math.sin(a), gy - gr * math.cos(a)
        d.line([(x0, y0), (x1, y1)], fill=(71, 85, 105), width=2)
    _arc_arrow(d, (gx, gy), gr - 18, 150, 390, (52, 211, 153), width=5, head=11)
    arrow(d, (gx, gy + 10), (gx, gy - gr + 6), color=(248, 250, 252), width=4, head=11)
    d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], fill=(52, 211, 153))
    draw_text(d, (gx, gy + 22), "PAN", size=17, fill=(148, 163, 184), bold=True, anchor="mm")
    draw_text(d, (PX0 + 238, PY0 + 122), "±120°", size=44, fill=WHITE, bold=True)
    draw_text(d, (PX0 + 242, PY0 + 182), "soft limit around +Y", size=18, fill=(148, 163, 184))
    draw_text(d, (PX0 + 242, PY0 + 212), "Slew ≤ 60°/s (firmware)", size=17, fill=(203, 213, 225))
    draw_text(d, (PX0 + 242, PY0 + 238), "Host command ≤ 45°/s", size=17, fill=(203, 213, 225))

    d.line([(PX0 + 28, PY0 + 304), (PX1 - 28, PY0 + 304)], fill=(28, 64, 54), width=2)

    # Tilt gauge: clean small sector around vertical
    tx, ty = PX0 + 128, PY0 + 470
    d.ellipse([tx - 82, ty - 82, tx + 82, ty + 82], outline=(26, 76, 66), width=2)
    # highlight the ±10° sector
    pts_sector = [(tx, ty)]
    for a in np.linspace(-10, 10, 21):
        ar = math.radians(a)
        pts_sector.append((tx + 78 * math.sin(ar), ty - 78 * math.cos(ar)))
    d.polygon(pts_sector, fill=(131, 24, 67, 140), outline=(244, 114, 182))
    d.line([(tx - 92, ty + 48), (tx + 92, ty + 48)], fill=(71, 85, 105), width=2)
    for ang in (-10, 0, 10):
        a = math.radians(ang)
        col = (249, 168, 212) if ang else (248, 250, 252)
        ex, ey = tx + 80 * math.sin(a), ty - 80 * math.cos(a)
        d.line([(tx, ty), (ex, ey)], fill=col, width=3 if ang else 2)
    d.arc([tx - 56, ty - 56, tx + 56, ty + 56], start=255, end=285, fill=(244, 114, 182), width=4)
    d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=(244, 114, 182))
    draw_text(d, (tx, ty + 52), "TILT ±10°", size=17, fill=(148, 163, 184), bold=True, anchor="mm")
    draw_text(d, (PX0 + 238, PY0 + 396), "±10°", size=44, fill=WHITE, bold=True)
    draw_text(d, (PX0 + 242, PY0 + 456), "soft limit about X", size=18, fill=(148, 163, 184))
    draw_text(d, (PX0 + 242, PY0 + 486), "Slew ≤ 20°/s (firmware)", size=17, fill=(203, 213, 225))
    draw_text(d, (PX0 + 242, PY0 + 512), "Host command ≤ 15°/s", size=17, fill=(203, 213, 225))

    d.line([(PX0 + 28, PY0 + 578), (PX1 - 28, PY0 + 578)], fill=(28, 64, 54), width=2)

    # envelope rows
    rows = [
        ("Static 0° envelope", "200.12 W × 222.06 L × 294.53 H mm", (125, 211, 252)),
        ("Tilt sweep env.", "200.12 W × 245.31 L × 295.64 H mm", (244, 114, 182)),
        ("Hard build limit", "250 W × 250 L × 300 H mm", (251, 191, 36)),
        ("Sweep margins", "4.69 length  ·  4.36 height  ·  49.88 width", (52, 211, 153)),
    ]
    yy = PY0 + 602
    for title, val, col in rows:
        d.rounded_rectangle([PX0 + 28, yy + 2, PX0 + 34, yy + 40], radius=3, fill=col)
        draw_text(d, (PX0 + 48, yy), title, size=18, fill=(148, 163, 184), bold=True)
        draw_text(d, (PX0 + 48, yy + 26), val, size=17, fill=WHITE, bold=True)
        yy += 62
    d.line([(PX0 + 28, yy + 4), (PX1 - 28, yy + 4)], fill=(28, 64, 54), width=2)
    draw_text(d, (PX0 + 28, yy + 20), "CHECKS & CAVEATS", size=18, fill=(125, 211, 252), bold=True)
    draw_text(d, (PX0 + 28, yy + 50), "• 13 instances / 10 printed parts", size=16, fill=(203, 213, 225))
    draw_text(d, (PX0 + 28, yy + 76), "• 0 moving/static mesh overlaps > 2 mm³", size=16, fill=(203, 213, 225))
    draw_text(d, (PX0 + 28, yy + 102), "  at sampled tilt angles", size=16, fill=(203, 213, 225))
    draw_text(d, (PX0 + 28, yy + 134), "• Soft limits are firmware/host only;", size=16, fill=(203, 213, 225))
    draw_text(d, (PX0 + 28, yy + 160), "  configure servo internal limits too.", size=16, fill=(203, 213, 225))
    draw_text(d, (PX0 + 28, yy + 192), "• Boot state SAFE; MOVE rejected in FAULT.", size=16, fill=(203, 213, 225))

    RL.save_image(canvas.convert("RGB"), OUT / "motion_envelope.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 7. Auto-fire MG90S trigger-bracket close-up
# ---------------------------------------------------------------------------
def make_autofire_closeup():
    W, H = 1960, 1300
    # Tight close-up of the integrated trigger bracket: solid cradle, highlighted
    # MG90S reference envelope, and the blaster reference envelope for the gap.
    objs = [part_transformed("cradle_frame")]
    for key, alpha in [("blaster", 0.16)]:
        m = reference_mesh(key)
        objs.append(Mesh(m.V, m.F, m.color, m.name, alpha, True, 0.0, m.shade))
    trig = reference_mesh("trigger_servo")
    objs.append(Mesh(trig.V, trig.F, trig.color, trig.name, 0.58, True, 0.0, trig.shade))
    fit_pts = np.array([(x, y, z) for x in (17.0, 61.0) for y in (-68.0, -29.0)
                        for z in (136.0, 188.0)])
    img, view = RL.render_scene(
        objs, W, H, az=62, el=24, box_px=(40, 150, 1440, 1145), ss=2, zoom=1.0,
        bg=DARK_BG, shadow=False, fit_pts=fit_pts)
    canvas = img.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    # header plate keeps the title readable over any geometry bleeding past the crop
    d.rounded_rectangle([34, 20, 1548, 136], radius=18, fill=(7, 15, 13, 238),
                        outline=(37, 78, 67), width=2)
    tx, _ = draw_brand_header(canvas, d, 52, 32, "MG90S TRIGGER BRACKET — CLOSE-UP", size=36, mark_size=60)
    draw_text(d, (tx, 88),
              "Bracket geometry is integrated into cradle_frame  ·  ghost yellow = MG90S-class servo envelope  ·  CAD-derived render",
              size=19, fill=(148, 163, 184))

    def P(x, y, z):
        return tuple(float(v) for v in view.project([(x, y, z)])[0])

    # numbered badges on actual features (matched in the right-hand spec panel)
    badge_pts = {
        1: (39.5, -51.25, 174.0),    # shaft tip
        2: (53.25, -51.25, 160.8),   # right ear hole
        3: (39.5, -51.25, 143.5),    # body bottom / cutout region
        4: (21.0, -60.0, 158.5),     # shelf left-front edge
        5: (28.1, -51.25, 145.0),    # servo body left face (ghost)
        6: (18.5, -58.0, 156.0),     # blaster envelope face
    }
    badge_px = {k: P(*v) for k, v in badge_pts.items()}

    # direct 8.1 mm gap dimension between blaster face and servo body face
    g0 = P(20.0, -57.45, 150.0)
    g1 = P(28.1, -57.45, 150.0)
    d.line([g0, g1], fill=(248, 250, 252), width=3)
    for g in (g0, g1):
        d.line([(g[0], g[1] - 10), (g[0], g[1] + 10)], fill=(248, 250, 252), width=3)
    mid = ((g0[0] + g1[0]) / 2, (g0[1] + g1[1]) / 2)
    lab_c = (mid[0] - 135, mid[1] - 4)
    d.line([(lab_c[0] + 56, lab_c[1]), mid], fill=(248, 250, 252), width=2)
    d.rounded_rectangle([lab_c[0] - 56, lab_c[1] - 19, lab_c[0] + 56, lab_c[1] + 19],
                        radius=9, fill=(7, 15, 13, 242), outline=(248, 250, 252), width=2)
    draw_text(d, (lab_c[0], lab_c[1] - 1), "8.1 mm", size=21, fill=WHITE, bold=True, anchor="mm")

    # numbered markers
    for num, (bx, by) in badge_px.items():
        col = (248, 250, 252) if num == 6 else (253, 224, 71)
        d.ellipse([bx - 20, by - 20, bx + 20, by + 20], fill=(7, 15, 13, 242),
                  outline=rgb(col), width=3)
        d.text((bx, by - 1), str(num), font=font(23, bold=True), fill=rgb(col), anchor="mm")

    # in-image envelope labels with short leaders
    def tag_box(xy, text, color, anchor=None, text_fill=None):
        x, y = xy
        f = font(18, bold=True)
        tw = int(d.textlength(text, font=f))
        w = tw + 24
        d.rounded_rectangle([x, y, x + w, y + 38], radius=10,
                            fill=(7, 15, 13, 236), outline=rgb(color), width=2)
        draw_text(d, (x + 12, y + 7), text, size=18, fill=rgb(text_fill or color), bold=True)
        if anchor is not None:
            ax, ay = anchor
            # attach to nearest horizontal edge
            if ax < x:
                edge = (x, y + 19)
            elif ax > x + w:
                edge = (x + w, y + 19)
            else:
                edge = (x + w / 2, y + 38 if ay > y else y)
            d.line([edge, (ax, ay)], fill=rgb(color), width=2)
            d.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=rgb(color),
                      outline=(7, 15, 13), width=2)

    tag_box((110, 318), "blaster envelope (ghost)", (147, 197, 253),
            anchor=P(20.0, -45.0, 178.0), text_fill=(191, 219, 254))
    tag_box((925, 455), "MG90S servo (ghost)", (253, 224, 71),
            anchor=P(39.5, -51.25, 168.0))
    tag_box((1005, 935), "cradle_frame (printed)", (251, 146, 60),
            anchor=P(49.0, -55.0, 155.0), text_fill=(253, 186, 116))

    # right specification panel
    PX0, PY0, PX1, PY1 = 1478, 150, 1924, 1244
    d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=24, fill=(7, 15, 13, 240),
                        outline=(37, 78, 67), width=2)
    draw_text(d, (PX0 + 24, PY0 + 22), "BRACKET SPEC", size=23, fill=(253, 224, 71), bold=True)
    draw_text(d, (PX0 + 24, PY0 + 56), "cad/params.py  ·  cradle_frame", size=16, fill=(148, 163, 184))
    spec_rows = [
        ("1", "SHAFT + HORN",
         "axis (39.5, −51.25)  ·  tip Z = 174.0",
         "horn arm 15.0 mm toward +Y  ·  hub Z ≤ 173.4"),
        ("2", "EAR HOLES ×2",
         "Ø2.4 through shelf @ 27.5 mm pitch",
         "(25.75, −51.25) and (53.25, −51.25)"),
        ("3", "BODY CUTOUT",
         "23.2 × 12.8 mm through-slot",
         "body 22.8 × 12.4  ·  nominal ~0.2 mm/side"),
        ("4", "BRACKET SHELF",
         "X 20.4–57.0  ·  Y −60…−42.5  ·  Z 157–160",
         "ears sit on Z = 160 plane; Z = 160–162.5"),
        ("5", "MG90S ENVELOPE (ghost)",
         "body 22.8 × 12.4 × 28.5  ·  ears 32.1×12.4×2.5",
         "5 V BEC ≥ 2 A, separately fused + switched"),
        ("6", "BODY-TO-BLASTER GAP",
         "8.1 mm X gap  (blaster X ≤ 20 → servo X ≥ 28.1)",
         "trough side clearance 0.4 mm/side (separate check)"),
    ]
    yy = PY0 + 94
    for num, title, l1, l2 in spec_rows:
        d.ellipse([PX0 + 24, yy, PX0 + 52, yy + 28], outline=(253, 224, 71), width=2,
                  fill=(28, 64, 54))
        d.text((PX0 + 38, yy + 13), num, font=font(17, bold=True), fill=(253, 224, 71), anchor="mm")
        draw_text(d, (PX0 + 64, yy - 1), title, size=16, fill=(253, 224, 71), bold=True)
        draw_text(d, (PX0 + 24, yy + 30), l1, size=16, fill=WHITE, bold=True)
        draw_text(d, (PX0 + 24, yy + 53), l2, size=15, fill=(148, 163, 184))
        yy += 108
        d.line([(PX0 + 24, yy - 12), (PX1 - 24, yy - 12)], fill=(28, 64, 54), width=1)
    yy += 4
    draw_text(d, (PX0 + 24, yy), "NOT PHYSICALLY VERIFIED", size=17, fill=(251, 113, 133), bold=True)
    for i, line in enumerate([
        "• Real MG90S ears/horn/screw/plug must be calipered.",
        "• Body/ear clearances are nominal; print coupon first.",
        "• 2 mm Bowden cable, clevis, trigger anchor, guard and",
        "   return spring are NOT modeled — check pull travel,",
        "   release with power removed and snag clearance.",
        "• Shelving/riser web is a printed cantilever; check",
        "   layer orientation, supports and flex under pull.",
        "• Do not connect blaster power until commissioning",
        "   gates in docs/AUTOFIRE.md and docs/SAFETY.md close.",
    ]):
        draw_text(d, (PX0 + 24, yy + 32 + i * 23), line, size=15, fill=(203, 213, 225))

    # bottom disclosure plate
    d.rounded_rectangle([34, H - 64, 1455, H - 18], radius=12,
                        fill=(7, 15, 13, 232), outline=(37, 78, 67), width=1)
    draw_text(d, (52, H - 49),
              "ZAMASU  ·  ghost = reference envelopes only (not manufacturing CAD)  ·  Bowden cable, clevis, trigger linkage, return spring and physical fit are unverified.",
              size=17, fill=(148, 163, 184))
    RL.save_image(canvas.convert("RGB"), OUT / "autofire_closeup.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 8. System architecture diagram
# ---------------------------------------------------------------------------
def _wrap_para(d, x, y, maxw, text, size=15, fill=(203, 213, 225), bold=False,
               lh=None, anchor="la"):
    f = font(size, bold=bold)
    lines = RL.wrap_text(d, text, f, maxw)
    lh = lh or int(round(size * 1.28))
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=f, fill=fill, anchor=anchor)
    return y + len(lines) * lh, len(lines)


def _arch_card(d, box, num, title, subtitle, color, fill=(7, 15, 13, 238),
               outline=None, num_color=(7, 15, 13)):
    x0, y0, x1, y1 = box
    oc = outline or color
    d.rounded_rectangle(box, radius=22, fill=fill, outline=oc, width=2)
    d.ellipse([x0 + 22, y0 + 20, x0 + 66, y0 + 64], fill=color)
    d.text((x0 + 44, y0 + 41), str(num), font=font(24, bold=True), fill=num_color, anchor="mm")
    draw_text(d, (x0 + 80, y0 + 16), title, size=23, fill=WHITE, bold=True)
    draw_text(d, (x0 + 80, y0 + 50), subtitle, size=14, fill=(148, 163, 184))
    d.line([(x0 + 20, y0 + 82), (x1 - 20, y0 + 82)], fill=(28, 64, 54), width=2)
    return y0 + 92


def _arch_rows(d, x, y, w, rows, default_color, body_size=14, gap=8):
    """rows: list of (label, body, accent_or_None). Returns bottom y."""
    lh = body_size + 4
    for label, body, accent in rows:
        col = accent or default_color
        tf = font(body_size)
        lines = RL.wrap_text(d, body, tf, w - 38)
        h = 32 + len(lines) * lh + 7
        d.rounded_rectangle([x, y, x + w, y + h], radius=12,
                            fill=(10, 24, 20, 215), outline=(28, 64, 54), width=1)
        d.rounded_rectangle([x + 1, y + 8, x + 5, y + h - 8], radius=2, fill=col)
        draw_text(d, (x + 18, y + 8), label, size=14, fill=col, bold=True)
        for i, line in enumerate(lines):
            d.text((x + 18, y + 30 + i * lh), line, font=tf, fill=(203, 213, 225))
        y += h + gap
    return y


def _arch_bullets(d, x, y, w, items, color, size=14, lh=18, bullet="•"):
    for item in items:
        f = font(size)
        lines = RL.wrap_text(d, item, f, w - 20)
        d.text((x, y), bullet, font=f, fill=color)
        for i, line in enumerate(lines):
            d.text((x + 16, y + i * lh), line, font=f, fill=(214, 222, 235))
        y += len(lines) * lh + 4
    return y


def make_system_architecture():
    W, H = 2100, 1400
    canvas = RL.background_gradient(
        W, H, top="#040807", bottom="#0b1915", glow="#0f766e",
        glow_center=(0.5, 0.28), glow_radius=0.88, vignette=0.40, dots=True).convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    tx, _ = draw_brand_header(canvas, d, 48, 22, "SYSTEM ARCHITECTURE & CONTROL SPINE", size=38, mark_size=58)
    draw_text(d, (tx, 86),
              "Laptop does vision, PID and fire policy  ·  ESP32 owns real-time limits, trigger timing and watchdog  ·  hardware E-stop / contactor is the independent primary layer",
              size=20, fill=(148, 163, 184))
    draw_tracked_text(d, (W - 48, 36), "CAMERA-GUIDED 12 V AUTO-FIRE TURRET", size=14,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=1.8, anchor="ra")

    # status chips
    chips = [
        ("CAD/static checks + 7 protocol tests + 12 host-logic tests: PASS", (22, 101, 52, 230), (134, 239, 172), (74, 222, 128)),
        ("Live OpenCV / pyserial / threads / preview: NOT RUN", (120, 53, 15, 230), (253, 230, 138), (245, 158, 11)),
        ("ESP32 firmware: NOT compiled / flashed / bench-tested", (136, 19, 55, 230), (253, 164, 175), (244, 63, 94)),
        ("Physical interlocks + trigger linkage: NOT VERIFIED", (76, 29, 149, 230), (221, 214, 254), (139, 92, 246)),
    ]
    cx = 48
    for text, fill, tf, ol in chips:
        f = font(15, bold=True)
        tw = int(d.textlength(text, font=f))
        box = [cx, 130, cx + tw + 28, 166]
        d.rounded_rectangle(box, radius=18, fill=fill, outline=ol, width=2)
        draw_text(d, (cx + 14, 137), text, size=15, fill=tf, bold=True)
        cx = box[2] + 12

    # ---------------- 1. Laptop host
    L_BOX = (46, 200, 592, 1010)
    L_C = (56, 189, 248)
    y = _arch_card(d, L_BOX, 1, "LAPTOP HOST", "software/auto_turret.py  ·  Python · OpenCV · pyserial",
                   L_C)
    laptop_rows = [
        ("USB WEBCAM · DETECTION",
         "1080p USB camera (purchased envelope) → HSV orange threshold defaults 5,120,80–25,255,255 → morph open/close → largest contour ≥ 300 px → centroid + bbox.", None),
        ("PID AIM",
         "Normalised centroid error, aim-box radius 0.15 → PID defaults pan 40/2/3, tilt 22/1/1.5 → rate limits pan ≤45°/s, tilt ≤15°/s → commands clamped ±120° / ±10°; signs +1 / −1.", None),
        ("LOCK DWELL + FIRE POLICY",
         "Requires explicit --arm. Target held in aim box ≥0.6 s (default), cooldown 0.8 s, max 3 shots per lock (default) → sends ARM, then FIRE (default 120 ms; allowed 60–350 ms).", (251, 191, 36)),
        ("HEARTBEAT THREAD",
         "Sends HB every 100 ms only while the main vision loop liveness is fresh ≤300 ms → total stall-to-safe ≈0.6 s with the ESP32 300 ms watchdog.", (52, 211, 153)),
        ("TARGET / TELEMETRY FAIL-SAFE",
         "Status must be fresh ≤0.6 s with estop_ok=true and non-FAULT. Target loss, fault, open E-stop, stale telemetry or serial error → SAFE, lock reset, no MOVE.", (251, 113, 133)),
        ("CLI ENTRY POINT",
         "python3 software/auto_turret.py --arm  ·  --dry-run / no --arm = tracking only, permanently SAFE. Preview overlay shows target box, centroid and aim circle.", None),
    ]
    y = _arch_rows(d, 66, y + 2, 506, laptop_rows, L_C, body_size=14, gap=7)
    if y < 1000:
        d.rounded_rectangle([66, 1000 - 4, 572, 1000], radius=0, fill=(0, 0, 0, 0))
    draw_text(d, (66, 1000 - 16),
              "Host path not run live here: OpenCV camera, pyserial threads and preview untested.",
              size=13, fill=(251, 191, 36), bold=True)

    # ---------------- USB serial link in the gap
    gx = 678
    draw_text(d, (gx, 224), "USB SERIAL", size=15, fill=(125, 211, 252), bold=True, anchor="ma")
    draw_text(d, (gx, 246), "115200 8N1", size=14, fill=(148, 163, 184), anchor="ma")
    arrow(d, (600, 292), (756, 292), color=(56, 189, 248), width=5, head=14)
    draw_text(d, (gx, 304), "commands", size=13, fill=(125, 211, 252), anchor="ma")
    draw_text(d, (gx, 324), "$<payload>*<XX>", size=13, fill=(219, 234, 254), bold=True, mono=True, anchor="ma")
    arrow(d, (756, 384), (600, 384), color=(52, 211, 153), width=5, head=14)
    draw_text(d, (gx, 396), "STATUS 5 Hz", size=13, fill=(134, 239, 172), anchor="ma")
    draw_text(d, (gx, 416), "ACK · ERR · HB", size=13, fill=(209, 250, 229), anchor="ma")
    draw_text(d, (gx, 458), "MOVE,<pan>,<tilt>", size=11, fill=(148, 163, 184), mono=True, anchor="ma")
    draw_text(d, (gx, 474), "ARM · FIRE,<ms>", size=11, fill=(148, 163, 184), mono=True, anchor="ma")
    draw_text(d, (gx, 490), "SAFE · STATUS · HB", size=11, fill=(148, 163, 184), mono=True, anchor="ma")

    # ---------------- 2. ESP32 firmware
    E_BOX = (764, 200, 1288, 1010)
    E_C = (45, 212, 191)
    y = _arch_card(d, E_BOX, 2, "ESP32 FIRMWARE", "firmware/turret_controller/ · Arduino ESP32 + ESP32Servo",
                   E_C)
    esp_rows = [
        ("BOOT STATE = SAFE",
         "GPIO26 fire-enable OFF; trigger PWM 1150 µs release; pan/tilt torque off until first MOVE; LED GPIO2 solid SAFE. Cradle must start near level 0,0 — no homing.", None),
        ("PARSER + MOTION LIMITS",
         "Framed ASCII $<payload>*<XX>; MOVE clamped ±120° pan / ±10° tilt, slew 60°/20° per s; write-only STS3215 bus; MOVE rejected in FAULT.", None),
        ("STATE MACHINE",
         "SAFE (boot, SAFE, HB loss) → ARMED (ARM with healthy E-stop + fresh HB + first MOVE) → FIRING (FIRE in ARMED only; 60–350 ms pulse; 250 ms release dwell, not reset by ARM) → FAULT (E-stop monitor open; latched; explicit SAFE only after loop closed; ARM never clears FAULT).", (251, 191, 36)),
        ("HEARTBEAT WATCHDOG",
         "300 ms timeout → SAFE, release trigger, fire-enable OFF. Host sends HB every 100 ms while vision is alive.", (251, 113, 133)),
    ]
    y = _arch_rows(d, 784, y + 2, 484, esp_rows, E_C, body_size=14, gap=7)

    # pin map block
    py0 = y + 2
    d.rounded_rectangle([784, py0, 1268, 964], radius=12, fill=(10, 24, 20, 225),
                        outline=(26, 76, 66), width=2)
    draw_text(d, (802, py0 + 10), "ESP32 PIN MAP", size=14, fill=(125, 211, 252), bold=True)
    pins = [
        ("GPIO13", "→ MG90S PWM · 50 Hz · 500–2500 µs"),
        ("GPIO26", "→ fire-enable · active-high · 10k pulldown"),
        ("GPIO27", "← E-stop NC · INPUT_PULLUP · closed=LOW"),
        ("GPIO17/16/4", "↔ Serial2 TX/RX/DE · 1 Mbaud TTL"),
        ("GPIO2", "→ status LED · SAFE/ARMED/FIRING"),
    ]
    for i, (pin, desc) in enumerate(pins):
        yy = py0 + 35 + i * 28
        draw_text(d, (802, yy), pin, size=13, fill=(94, 234, 212), bold=True, mono=True)
        draw_text(d, (926, yy), desc, size=12, fill=(203, 213, 225), mono=True)
    d.rounded_rectangle([784, 972, 1268, 1000], radius=9, fill=(76, 29, 149, 220),
                        outline=(139, 92, 246), width=2)
    draw_text(d, (1026, 986), "source-complete  ·  NOT compiled, flashed or bench-tested",
              size=13, fill=(221, 214, 254), bold=True, anchor="mm")

    # ---------------- 3. Outputs column
    OUT_C = (251, 191, 36)
    # arrows ESP32 -> outputs
    for yy, col in ((372, (94, 234, 212)), (650, (253, 224, 71)), (914, (249, 168, 212))):
        arrow(d, (1294, yy), (1358, yy), color=col, width=5, head=13)

    # 3. Pan / tilt actuation
    PT_BOX = (1364, 200, 2054, 478)
    _arch_card(d, PT_BOX, 3, "PAN / TILT ACTUATION", "2 × Feetech STS3215 · Serial2 1 Mbaud half-duplex TTL", (45, 212, 191))
    # two stat boxes
    for bx, name, angle, detail, col in [
        ((1384, 296, 1700, 390), "PAN · ID 1", "±120°", "vertical axis · FW slew ≤60°/s · host ≤45°/s", (52, 211, 153)),
        ((1718, 296, 2034, 390), "TILT · ID 2", "±10°", "horizontal axis · FW slew ≤20°/s · host ≤15°/s", (56, 189, 248)),
    ]:
        d.rounded_rectangle(bx, radius=14, fill=(10, 24, 20, 230), outline=col, width=2)
        draw_text(d, (bx[0] + 16, bx[1] + 10), name, size=15, fill=col, bold=True)
        draw_text(d, (bx[0] + 16, bx[1] + 30), angle, size=38, fill=WHITE, bold=True)
        draw_text(d, (bx[2] - 14, bx[1] + 28), detail.split(" · ")[0], size=13, fill=(148, 163, 184), anchor="ra")
        draw_text(d, (bx[0] + 16, bx[1] + 73), "FW ≤60°/s  ·  host ≤45°/s" if "PAN" in name else "FW ≤20°/s  ·  host ≤15°/s",
                  size=12, fill=(148, 163, 184), anchor="la")
    _wrap_para(d, 1384, 402, 646,
               "GPIO17 TX / GPIO16 RX / GPIO4 DE. Use a verified 3.3 V-compatible half-duplex buffer/level shifter or adapter rated ≥12.6 V with common ground. Configure servo-internal limits ±120° / ±10° as a second layer. Write-only bus: STATUS angles are commanded values, no encoder readback.",
               size=14, fill=(203, 213, 225), lh=18)

    # 4. Trigger actuator
    TR_BOX = (1364, 490, 2054, 812)
    _arch_card(d, TR_BOX, 4, "TRIGGER ACTUATOR", "GPIO13 PWM · MG90S-class metal-gear servo · integrated cradle bracket",
               (253, 224, 71))
    trig_rows = [
        ("AXIS + LINKAGE",
         "Axis (39.5, −51.25) · tip Z 174.0 · horn 15 mm (+Y) → 2 mm Bowden. Body 22.8×12.4×28.5; ears 32.1×12.4×2.5. Linkage/spring NOT modeled; real trigger unverified.", None),
        ("POWERED SEPARATELY",
         "Fused 5 V BEC ≥2 A from the E-stop-switched bus — stays alive in firmware SAFE/FAULT/HB loss to hold release. Never from ESP32 3V3, GPIO or USB.", (56, 189, 248)),
        ("NOT FAIL-SAFE UNPOWERED",
         "Verify the real trigger returns with 5 V removed; add a return spring or spring-return actuator if metal-gear friction lets it stick.", (251, 113, 133)),
    ]
    _arch_rows(d, 1384, TR_BOX[1] + 87, 650, trig_rows, (253, 224, 71), body_size=14, gap=2)

    # 5. Fire-enable
    FE_BOX = (1364, 830, 2054, 1010)
    _arch_card(d, FE_BOX, 5, "FIRE-ENABLE INTERLOCK", "opto-isolated MOSFET / relay module · base-left bay  ·  GPIO26 active-high",
               (244, 114, 182))
    _wrap_para(d, 1384, 830 + 92, 650,
               "GPIO26 drives the opto input only (external 10 kΩ pull-down keeps boot/reset OFF). Load contact is NO, wired in series in blaster battery positive with the E-stop/contactor safety contact. Open in SAFE, FAULT, boot and heartbeat timeout. Gates blaster power only — never servos, BEC or logic. Verify DC voltage/current rating for blaster stall/inrush or pilot a higher-rated DC relay.",
               size=14, fill=(203, 213, 225), lh=18)

    # ---------------- 6. Hardware E-stop / contactor banner
    B_BOX = (46, 1034, 2054, 1324)
    d.rounded_rectangle(B_BOX, radius=24, fill=(30, 11, 24, 240), outline=(251, 113, 133), width=3)
    d.ellipse([72, 1052, 116, 1096], fill=(251, 113, 133))
    d.text((94, 1073), "6", font=font(24, bold=True), fill=(30, 11, 24), anchor="mm")
    draw_text(d, (132, 1048), "HARDWARE E-STOP / CONTACTOR — independent primary safety layer, not firmware", size=25, fill=(253, 164, 175), bold=True)
    draw_text(d, (132, 1086),
              "NC E-stop safety loop holds a DC-rated contactor / multi-pole relay energized  ·  fail-safe + non-auto-restart  ·  deliberate reset required  ·  flyback diodes  ·  fuse/protect coil",
              size=16, fill=(253, 195, 205))

    bx1, bx2, bx3 = 70, 730, 1378
    bw1, bw2, bw3 = 620, 610, 640
    cy0 = 1134
    # col 1
    draw_text(d, (bx1, cy0), "REMOVES ALL MOTIVE + BLASTER POWER", size=16, fill=(253, 164, 175), bold=True)
    _arch_bullets(d, bx1, cy0 + 28, bw1, [
        "12 V STS3215 pan/tilt servo bus (through rated adapter/level shifter)",
        "Fused 5 V BEC → MG90S trigger servo (and ESP32 logic supply as applicable)",
        "Blaster supply, including the blaster's own XT30 pack path when separate",
    ], (251, 113, 133), size=14, lh=18)
    _wrap_para(d, bx1, cy0 + 132, bw1,
               "E-stop NC block is used in the safety/control loop unless its exact DC breaking rating at 12.6 V DC is proven. Contactors/contacts must handle worst-case stall/inrush. Releasing the mushroom must not restart: require deliberate reset/start.",
               size=14, fill=(214, 222, 235), lh=18)
    # col 2
    draw_text(d, (bx2, cy0), "POWER TOPOLOGY", size=16, fill=(253, 164, 175), bold=True)
    _arch_bullets(d, bx2, cy0 + 28, bw2, [
        "Turret 3S LiPo (+) → main fuse close to pack → DPST manual cutoff → E-stop/contactor main contacts → 12 V servo bus + fused 5 V BEC + logic supply as applicable.",
        "Blaster battery (+) → inline XT30/rated harness → E-stop/contactor NO safety contact → fire-enable NO load contact → blaster (+).",
        "Dry NC monitor contact → GPIO27 (INPUT_PULLUP, closed = LOW). Open loop or broken wire reads HIGH → firmware FAULT; monitor is secondary only.",
    ], (251, 113, 133), size=14, lh=18)
    # col 3
    draw_text(d, (bx3, cy0), "MUST BE VERIFIED BEFORE LIVE USE", size=16, fill=(253, 224, 71), bold=True)
    _arch_bullets(d, bx3, cy0 + 28, bw3, [
        "DC voltage/current ratings, polarity, flyback diodes, wire/connector/fuse ratings. 5 A is only a baseline — measure real currents.",
        "Meter/test-load proof that E-stop removes servo bus, 5 V BEC and blaster branch, and release does not restart.",
        "MG90S trigger returns with power removed; trigger linkage and physical interlock gates in docs/SAFETY.md §9 + docs/AUTOFIRE.md §9 closed.",
    ], (253, 224, 71), size=14, lh=18)

    # footer
    d.line([(48, 1340), (W - 48, 1340)], fill=(37, 78, 67), width=2)
    draw_text(d, (48, 1354),
              "Sources: docs/AUTOFIRE.md · docs/SAFETY.md · cad/params.py · software/auto_turret.py · firmware/turret_controller · verification_autofire.md",
              size=15, fill=(148, 163, 184))
    draw_text(d, (W - 48, 1354),
              "Design intent only — hardware, firmware and live host path NOT physically verified; not a safety certification.",
              size=15, fill=(251, 113, 133), bold=True, anchor="ra")
    RL.save_image(canvas.convert("RGB"), OUT / "system_architecture.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# 9. Power distribution and interlock diagram
# ---------------------------------------------------------------------------
def _pw_box(d, box, title, lines, accent, title_size=16, body_size=13, lh=17,
            fill=(9, 22, 18, 238), outline=None, title_fill=None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=14, fill=fill, outline=outline or accent, width=2)
    d.rounded_rectangle([x0 + 1, y0 + 12, x0 + 6, y1 - 12], radius=2, fill=accent)
    draw_text(d, (x0 + 17, y0 + 9), title, size=title_size, fill=title_fill or accent, bold=True)
    yy = y0 + 34
    for item in lines:
        if isinstance(item, str):
            text, col, bold = item, (203, 213, 225), False
        elif len(item) == 2:
            text, col = item
            bold = False
        else:
            text, col, bold = item
        f = font(body_size, bold=bold)
        for wline in RL.wrap_text(d, text, f, x1 - x0 - 32):
            if yy + body_size <= y1 - 4:
                d.text((x0 + 17, yy), wline, font=f, fill=col)
            yy += lh
        yy += 2
    return yy


def _pw_battery(d, x, y, color, cells=3):
    d.rounded_rectangle([x, y, x + 38, y + 20], radius=4, outline=color, width=2)
    d.rectangle([x + 39, y + 5, x + 43, y + 15], fill=color)
    for i in range(cells):
        d.rectangle([x + 4 + i * 11, y + 4, x + 4 + i * 11 + 7, y + 16], fill=color)


def _pw_note_card(d, box, title, accent, bullets, tag="UNVERIFIED", body_size=14, lh=18):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=18, fill=(7, 15, 13, 236), outline=(40, 56, 82), width=2)
    d.rounded_rectangle([x0 + 1, y0 + 18, x0 + 6, y1 - 18], radius=2, fill=accent)
    draw_text(d, (x0 + 22, y0 + 16), title, size=18, fill=accent, bold=True)
    if tag:
        f = font(12, bold=True)
        tw = int(d.textlength(tag, font=f))
        tb = [x1 - tw - 42, y0 + 16, x1 - 18, y0 + 42]
        d.rounded_rectangle(tb, radius=12, fill=(76, 29, 149, 220), outline=(139, 92, 246), width=1)
        draw_text(d, (tb[0] + 12, tb[1] + 5), tag, size=12, fill=(221, 214, 254), bold=True)
    d.line([(x0 + 22, y0 + 50), (x1 - 22, y0 + 50)], fill=(28, 64, 54), width=1)
    _arch_bullets(d, x0 + 22, y0 + 62, x1 - x0 - 44, bullets, accent, size=body_size, lh=lh)


def make_power_interlock():
    W, H = 2100, 1404
    canvas = RL.background_gradient(
        W, H, top="#040807", bottom="#0b1915", glow="#0f766e",
        glow_center=(0.45, 0.32), glow_radius=0.9, vignette=0.40, dots=True).convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    CYAN = (56, 189, 248)
    TEAL = (45, 212, 191)
    AMBER = (251, 191, 36)
    ROSE = (251, 113, 133)
    PINK = (244, 114, 182)
    GREEN = (52, 211, 153)
    PURPLE = (167, 139, 250)
    MUTED = (148, 163, 184)
    WHITE = (248, 250, 252)
    BODY = (203, 213, 225)

    tx, _ = draw_brand_header(canvas, d, 46, 22, "POWER DISTRIBUTION & SAFETY INTERLOCKS", size=38, mark_size=58)
    draw_text(d, (tx, 86),
              "Two independent battery paths  ·  hardware E-stop / contactor directly removes 12 V servo bus, 5 V MG90S BEC and blaster supply  ·  fire-enable gates blaster power only",
              size=20, fill=MUTED)
    draw_text(d, (W - 46, 38), "designed power topology — not a certified wiring diagram", size=17,
              fill=AMBER, bold=True, anchor="ra")

    chips = [
        ("Hardware interlocks: NOT physically verified", (136, 19, 55, 230), (253, 164, 175), (244, 63, 94)),
        ("5 A main fuse = baseline only — measure real currents", (120, 53, 15, 230), (253, 230, 138), (245, 158, 11)),
        ("Firmware uncompiled/unflashed · host live path not run", (76, 29, 149, 230), (221, 214, 254), (139, 92, 246)),
        ("Design intent — not a safety certification", (22, 78, 99, 230), (165, 243, 252), (6, 182, 212)),
    ]
    cx = 46
    for text, fill, tf, ol in chips:
        f = font(15, bold=True)
        tw = int(d.textlength(text, font=f))
        box = [cx, 128, cx + tw + 28, 164]
        d.rounded_rectangle(box, radius=18, fill=fill, outline=ol, width=2)
        draw_text(d, (cx + 14, 135), text, size=15, fill=tf, bold=True)
        cx = box[2] + 12

    # ================= LANE A — TURRET 3S LiPo =================
    LANE_A = (42, 200, 2058, 652)
    d.rounded_rectangle(LANE_A, radius=22, fill=(6, 15, 13, 232), outline=(31, 86, 72), width=2)
    f = font(16, bold=True)
    a_title = "A · TURRET 3S LiPo POWER PATH"
    tw = int(d.textlength(a_title, font=f))
    d.rounded_rectangle([66, 216, 66 + tw + 30, 246], radius=15, fill=(8, 32, 27, 235), outline=CYAN, width=2)
    draw_text(d, (81, 222), a_title, size=16, fill=(125, 211, 252), bold=True)
    draw_text(d, (2038, 224), "separate from blaster pack unless the blaster manual permits a shared supply",
              size=14, fill=MUTED, anchor="ra")

    A1 = (66, 276, 284, 444)
    A2 = (308, 276, 554, 444)
    A3 = (578, 276, 832, 444)
    A4 = (856, 276, 1208, 444)
    L1 = (1260, 266, 2038, 362)
    L2 = (1260, 374, 2038, 488)
    L3 = (1260, 500, 2038, 594)

    # connecting arrows and distribution bus
    for x0, x1 in ((284, 306), (554, 576), (832, 854)):
        RL.arrow(d, (x0 + 1, 360), (x1 - 1, 360), color=(125, 211, 252), width=4, head=9)
    bus_x = 1236
    d.line([(1208, 360), (bus_x, 360)], fill=AMBER, width=4)
    d.line([(bus_x, 316), (bus_x, 548)], fill=AMBER, width=4)
    for yy in (316, 431, 548):
        RL.arrow(d, (bus_x, yy), (1258, yy), color=AMBER, width=4, head=9)

    _pw_box(d, A1, "TURRET 3S LiPo", [
        ("11.1 V nom · 12.6 V full", WHITE, True),
        "3S 2200 mAh · item 11",
        "XT60 + balance lead",
        ("LiPo charge/storage rules", MUTED),
    ], CYAN)

    _pw_box(d, A2, "MAIN FUSE", [
        ("close to battery pack", WHITE, True),
        ("baseline 5 A — measure + resize", AMBER, True),
        "holders rated ≥ 12.6 V DC",
        ("never bypass / never oversize", ROSE),
    ], AMBER)

    _pw_box(d, A3, "MANUAL DPST CUTOFF", [
        ("item 15 · manual power cutoff", WHITE, True),
        ("DC-rated for full load current", AMBER),
        "AC-only rating is insufficient",
        ("not an E-stop substitute", ROSE),
    ], CYAN)

    _pw_box(d, A4, "E-STOP / CONTACTOR MAIN", [
        ("NC E-stop loop holds coil energized", WHITE, True),
        ("DC-rated main contacts", AMBER, True),
        ("fail-safe · non-auto-restart", GREEN, True),
        "deliberate reset / start required",
        "flyback diode across coil",
        ("ratings NOT physically verified", ROSE, True),
    ], ROSE, body_size=13)

    _pw_box(d, L1, "12 V STS3215 PAN / TILT SERVO BUS", [
        "via 3.3 V-compatible half-duplex adapter / level shifter rated ≥ 12.6 V on power · common ground",
        "2 × Feetech STS3215 · pan ID 1 ±120° · tilt ID 2 ±10° · 1 Mbaud TTL · configure internal limits too",
    ], AMBER)

    _pw_box(d, L2, "FUSED 5 V BEC ≥ 2 A  →  MG90S TRIGGER SERVO", [
        ("GPIO13 PWM 50 Hz · 500–2500 µs (defaults release 1150 / pull 1850) · verify real MG90S stall/current", WHITE),
        ("Stays powered in firmware SAFE / FAULT / HB loss so ESP32 can actively hold trigger release", GREEN, True),
        ("NEVER from ESP32 3V3, GPIO or laptop USB · hardware E-stop / contactor removes BEC too", AMBER, True),
    ], TEAL)

    _pw_box(d, L3, "ESP32 LOGIC SUPPLY / USB AS APPLICABLE", [
        "common ground mandatory · never feed MG90S from ESP32 3V3, GPIO or laptop USB",
        "verify board/adapter power sequencing and back-feed protection (USB vs battery)",
    ], PURPLE)

    draw_text(d, (68, 604),
              "Turret 3S (−) → common ground return, protected as appropriate  ·  keep high-current battery wiring separated from signal/servo leads where practical",
              size=14, fill=MUTED)
    draw_text(d, (68, 628),
              "E-stop / contactor must directly remove ALL THREE: 12 V servo bus  ·  5 V MG90S BEC  ·  blaster supply (including separate pack) → lane B.",
              size=14, fill=(253, 164, 175), bold=True)

    # ================= LANE B — BLASTER BATTERY =================
    LANE_B = (42, 672, 2058, 1016)
    d.rounded_rectangle(LANE_B, radius=22, fill=(7, 15, 13, 234), outline=(92, 51, 28), width=2)
    b_title = "B · BLASTER BATTERY POWER PATH"
    tw = int(d.textlength(b_title, font=f))
    d.rounded_rectangle([66, 688, 66 + tw + 30, 718], radius=15, fill=(66, 34, 12, 235), outline=AMBER, width=2)
    draw_text(d, (81, 694), b_title, size=16, fill=(253, 224, 71), bold=True)
    draw_text(d, (2038, 696), "same hardware E-stop / contactor must also remove blaster supply (incl. its own pack)",
              size=14, fill=(253, 230, 138), anchor="ra")

    B1 = (66, 738, 282, 888)
    B2 = (306, 738, 546, 888)
    B3 = (570, 738, 894, 888)
    B4 = (918, 738, 1262, 888)
    B5 = (1286, 738, 1700, 888)
    RULES = (1724, 738, 2038, 888)
    for x0, x1 in ((282, 304), (546, 568), (894, 916), (1262, 1284)):
        RL.arrow(d, (x0 + 1, 813), (x1 - 1, 813), color=(253, 224, 71), width=4, head=9)

    _pw_box(d, B1, "BLASTER BATTERY", [
        ("own pack · item 22", WHITE, True),
        "XT30 inline harness",
        "verify pack + polarity",
        ("pack switch is NOT automatic cutoff", ROSE),
    ], AMBER, body_size=13)

    _pw_box(d, B2, "INLINE XT30 HARNESS", [
        ("in blaster positive lead", WHITE, True),
        ("rated wire / connector / branch fuse", AMBER),
        "strain-relieved exit from base",
        "measure actual current + voltage drop",
    ], AMBER, body_size=13)

    _pw_box(d, B3, "E-STOP SAFETY CONTACT (NO)", [
        ("series in blaster positive", WHITE, True),
        "opens when E-stop / contactor drops out",
        ("DC-rated for blaster stall/inrush", AMBER, True),
        "must also kill separate blaster pack",
        ("fail-safe: no auto-restart", GREEN, True),
    ], ROSE, body_size=13)

    _pw_box(d, B4, "FIRE-ENABLE LOAD CONTACT (NO)", [
        "opto-isolated MOSFET / relay module",
        ("GPIO26 active-high · ext 10 kΩ pull-down", PINK, True),
        "open at boot / SAFE / FAULT / HB timeout",
        "rated for blaster stall/inrush or pilot relay",
        ("only gates blaster power (+)", AMBER, True),
    ], PINK, body_size=13)

    _pw_box(d, B5, "BLASTER DRIVE (+)", [
        ("motor / flywheel / electronics per blaster manual", WHITE, True),
        ("+ fed only through both series NO contacts", GREEN, True),
        "− returns to blaster battery (−) as required",
        "keep blaster own switch/controls accessible",
    ], AMBER, body_size=13)

    d.rounded_rectangle(RULES, radius=14, fill=(15, 13, 26, 235), outline=PINK, width=2)
    draw_text(d, (RULES[0] + 16, RULES[1] + 9), "BLASTER GATING RULES", size=15, fill=PINK, bold=True)
    rules = [
        "Gates blaster + only — not servo/BEC/logic",
        "No blaster current via ESP32, GPIO or GND",
        "Shared pack only if manual permits; re-fuse",
        "Verify active level + boot OFF with a meter",
    ]
    for i, r_text in enumerate(rules):
        yy = RULES[1] + 36 + i * 26
        d.text((RULES[0] + 15, yy), "•", font=font(13), fill=PINK)
        d.text((RULES[0] + 29, yy), r_text, font=font(12), fill=BODY)

    # control/notes strip lane B
    d.rounded_rectangle([66, 906, 2038, 1000], radius=12, fill=(11, 25, 45, 220),
                        outline=(28, 64, 54), width=1)
    draw_text(d, (82, 916),
              "GPIO26 (fire-enable): active-high opto input · external 10 kΩ pull-down holds reset/boot OFF · confirm module active level matches FIRE_EN_ACTIVE_HIGH · load contact open in SAFE / FAULT / timeout.",
              size=13, fill=(249, 168, 212))
    draw_text(d, (82, 938),
              "GPIO27 (E-stop monitor): dry NC contact to GND · INPUT_PULLUP · closed = LOW · open or broken wire = HIGH → firmware FAULT, release trigger, fire-enable OFF. Monitor is secondary only.",
              size=13, fill=(134, 239, 172))
    draw_text(d, (82, 960),
              "GPIO13 → MG90S 50 Hz PWM (lane A) · never route contactor, blaster or servo power through ESP32 pins or logic ground · firmware/host logic never substitutes for the physical E-stop chain.",
              size=13, fill=BODY)

    # ================= BOTTOM NOTE CARDS =================
    _pw_note_card(d, (42, 1038, 690, 1340), "A · MG90S POWER + FAIL-SAFE", TEAL, [
        "Fused 5 V BEC ≥ 2 A supplied from the E-stop/contactor-switched 12 V bus. Verify actual MG90S stall/steady current, voltage, thermal margin and insulated mounting.",
        "MG90S stays powered in firmware SAFE/FAULT/heartbeat loss by design so the ESP32 can actively command/hold trigger release. Hardware E-stop or total power loss removes the BEC too.",
        "MG90S is NOT fail-safe unpowered: metal-gear friction can hold a pulled trigger. With blaster unpowered and darts removed, cut 5 V mid-pull and confirm the real trigger returns fully; add a light return spring or spring-return actuator if not.",
        "Never arm or re-apply blaster power with a stuck trigger. Bowden, clevis, horn, trigger anchor, guard and return spring are NOT modeled; real trigger estimate is near Y≈0, Z≈183 — measure it.",
    ], tag="LINKAGE UNVERIFIED", body_size=14, lh=18)

    _pw_note_card(d, (710, 1038, 1360, 1340), "B · FUSE / WIRE / RATING GATES", AMBER, [
        "5 A main fuse is only a baseline. Measure steady/stall/inrush for 2× STS3215 + MG90S + blaster; size main fuse, 5 V BEC branch fuse, relay coil protection and blaster harness within wire, connector, switch and battery ratings. Never upsize a fuse to stop nuisance trips.",
        "Use fuse holders rated ≥ 12.6 V DC and expected current, accessible for replacement. The DPST main cutoff must be DC-rated for the full load (AC ratings alone are insufficient) and is not an E-stop substitute.",
        "Verify 5 V BEC input/output protection, fire-enable load-contact / relay DC ratings, and 3.3 V-compatible TTL interface rated ≥ 12.6 V on power with common ground (FE-URT-2 TTL side 4.8–12 V is not compliant on charged 3S).",
        "Keep high-current battery leads separated from signal/servo wiring where practical, strain-relieve harness exits and confirm polarity with a meter before connecting either pack.",
    ], tag="CURRENTS UNMEASURED", body_size=14, lh=18)

    _pw_note_card(d, (1380, 1038, 2058, 1340), "C · COMMISSIONING PROOF", ROSE, [
        "Darts removed, blaster isolated. With a test load/meter, press E-stop: verify the 12 V servo bus, 5 V BEC output and blaster contact feed are ALL de-energized. Release must not auto-restart; prove the deliberate reset and that an open loop wire drops the contactor.",
        "Confirm GPIO26 is LOW and the fire-enable load contact is open at reset/boot, SAFE, FAULT and heartbeat timeout; closes only in ARMED/FIRING. Verify module active level and external pull-down; never test initial states with the blaster connected.",
        "Confirm GPIO27 reads closed=LOW, open/broken=HIGH → latched FAULT, trigger release commanded, fire-enable OFF, MOVE rejected. Explicit SAFE only clears after loop closure; ARM never clears FAULT.",
        "Prove the physical trigger returns with MG90S 5 V removed mid-pull and no fire occurs on re-power. Close every gate in docs/SAFETY.md §9 and docs/AUTOFIRE.md §9 before any live firing.",
    ], tag="NOT PHYSICALLY TESTED", body_size=14, lh=18)

    d.line([(46, 1358), (W - 46, 1358)], fill=(37, 78, 67), width=2)
    draw_text(d, (46, 1370),
              "Sources: docs/SAFETY.md · docs/AUTOFIRE.md §4 · docs/DESIGN.md · cad/params.py — verified design intent, not an as-built wiring record",
              size=14, fill=MUTED)
    draw_text(d, (W - 46, 1369),
              "E-stop/contactor, fuse sizing, TTL interface, BEC and trigger fail-safe hardware are NOT physically verified.",
              size=14, fill=ROSE, bold=True, anchor="ra")
    RL.save_image(canvas.convert("RGB"), OUT / "power_interlock.png")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# ZAMASU brand assets
# ---------------------------------------------------------------------------
def _brand_wrapped_bullets(d, x, y, maxw, items, *, size=16, lh=24, fill=(214, 222, 235),
                           bullet_fill=None, gap=8):
    bullet_fill = bullet_fill or rgb(BRAND["jade"])
    f = font(size)
    for item in items:
        lines = RL.wrap_text(d, item, f, maxw - 22)
        d.ellipse([x, y + 8, x + 7, y + 15], fill=bullet_fill)
        for i, line in enumerate(lines):
            d.text((x + 20, y + i * lh), line, font=f, fill=fill)
        y += len(lines) * lh + gap
    return y


def make_brand_assets():
    """Generate standalone mark, README banner and brand-system sheet."""
    # 1) transparent-corner mark tile
    mark640 = zamasu_mark_image(640, tile=True)
    mark640.save(OUT / "zamasu_mark.png")

    # 2) README / docs banner (1800 x 560)
    W, H = 1800, 560
    canvas = RL.background_gradient(
        W, H, top="#040807", bottom="#0b1915", glow="#0f766e",
        glow_center=(0.20, 0.46), glow_radius=0.86, vignette=0.48, dots=True).convert("RGBA")

    # faint technical reticle on the right
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx, cy, r = 1582, 282, 174
    od.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(52, 211, 153, 62), width=3)
    od.ellipse([cx - 112, cy - 112, cx + 112, cy + 112], outline=(167, 243, 208, 34), width=2)
    for a0, a1, col, w in [
        (282, 348, (52, 211, 153, 190), 6), (12, 78, (167, 243, 208, 125), 5),
        (102, 168, (52, 211, 153, 190), 6), (192, 258, (139, 92, 246, 205), 6),
    ]:
        od.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=col, width=w)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        r0, r1 = (r + 14, r + 34) if ang % 90 == 0 else (r + 15, r + 25)
        od.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                 (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
                fill=(94, 234, 212, 190), width=3)
    od.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(139, 92, 246, 230))
    # diagonal registration ticks at lower-right
    od.line([(1512, 508), (1732, 508)], fill=(37, 78, 67, 210), width=2)
    od.line([(1732, 508), (1732, 470)], fill=(37, 78, 67, 210), width=2)
    canvas.alpha_composite(ov)
    d = ImageDraw.Draw(canvas, "RGBA")

    mark = zamasu_mark_image(252)
    canvas.paste(mark, (92, 156), mark)
    draw_tracked_text(d, (96, 100), "OPEN HARDWARE DESIGN PACKAGE", size=14,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.8)
    draw_zamasu_wordmark(d, (446, 148), size=136, fill=WHITE, tracking=18.5)
    draw_tracked_text(d, (452, 326), "CAMERA-GUIDED  ·  12 V AUTO-FIRE  ·  FOAM-DART TURRET",
                      size=23, fill=rgb(BRAND["jade"]), bold=True, tracking=3.1)
    draw_text(d, (452, 384), "OPEN DESIGN PACKAGE  /  CAD · ESP32 FIRMWARE · VISION HOST · SAFETY ARCHITECTURE",
              size=16, fill=(148, 163, 184), mono=True)
    draw_tracked_text(d, (W - 88, 72), "IDENTITY / 01", size=14,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.4, anchor="ra")
    draw_text(d, (W - 88, 98), "CAD-DERIVED VISUALS ONLY · NO STOCK PHOTOS", size=12,
              fill=(100, 116, 139), bold=True, mono=True, anchor="ra")
    d.line([(92, 486), (W - 88, 486)], fill=(31, 75, 64, 230), width=2)
    draw_text(d, (92, 504), "ZAMASU  ·  camera-guided 12 V auto-fire foam-dart turret",
              size=15, fill=(148, 163, 184))
    draw_tracked_text(d, (W - 88, 506), "RETICLE-Z  /  OBSIDIAN + JADE", size=13,
                      fill=rgb(BRAND["mint"]), bold=True, tracking=1.8, anchor="ra")
    RL.save_image(canvas.convert("RGB"), OUT / "zamasu_banner.png")

    # 3) brand-system sheet (2000 x 1260)
    SW, SH = 2000, 1260
    sheet = RL.background_gradient(
        SW, SH, top="#040807", bottom="#0c1b17", glow="#0f766e",
        glow_center=(0.18, 0.36), glow_radius=0.90, vignette=0.42, dots=True).convert("RGBA")
    sd = ImageDraw.Draw(sheet, "RGBA")
    draw_brand_header(sheet, sd, 64, 40, "BRAND SYSTEM", size=44, mark_size=64)
    draw_tracked_text(sd, (SW - 64, 58), "IDENTITY SHEET / 01", size=15,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.4, anchor="ra")
    sd.line([(64, 132), (SW - 64, 132)], fill=(31, 75, 64), width=2)

    # left showcase card
    sd.rounded_rectangle([64, 158, 900, 1190], radius=28, fill=(7, 15, 13, 244),
                         outline=(31, 86, 72), width=2)
    draw_tracked_text(sd, (100, 186), "PRIMARY LOCKUP", size=14,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.4)
    show_mark = zamasu_mark_image(296)
    sheet.paste(show_mark, (334, 224), show_mark)
    draw_zamasu_wordmark(sd, (482, 558), size=108, fill=WHITE, tracking=14.5, anchor="ma")
    sd.line([(276, 704), (688, 704)], fill=(52, 211, 153), width=3)
    draw_tracked_text(sd, (482, 720), "CAMERA-GUIDED  ·  12 V AUTO-FIRE", size=20,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.9, anchor="ma")
    draw_tracked_text(sd, (482, 754), "FOAM-DART TURRET", size=20,
                      fill=WHITE, bold=True, tracking=2.9, anchor="ma")
    draw_text(sd, (482, 796), "CAD-DERIVED VISUALS ONLY · NOT A PHYSICAL PHOTO", size=13,
              fill=(100, 116, 139), bold=True, mono=True, anchor="ma")
    sd.line([(100, 832), (864, 832)], fill=(31, 75, 64), width=2)
    draw_tracked_text(sd, (100, 852), "IDENTITY NOTES", size=14,
                      fill=rgb(BRAND["jade"]), bold=True, tracking=2.4)
    _brand_wrapped_bullets(sd, 100, 886, 764, [
        "Reticle-Z monogram: segmented targeting ring + cardinal ticks around a geometric Z with a jade diagonal between cloud-white bars.",
        "Obsidian and jade carry the identity; ion violet, signal amber and alert rose are used only as functional accents.",
        "Wordmark: ZAMASU only, bold tracked uppercase. Never stretch, outline or recolor it; no character art or borrowed logos.",
        "Voice: exact, safety-first and provenance-aware. Keep CAD-derived / unverified labels visible beside every claim.",
    ], size=16, lh=23, gap=11)
    draw_text(sd, (100, 1150), "docs/BRAND.md  ·  tools/render_gallery.py --only brand", size=13,
              fill=(100, 116, 139), mono=True)

    # palette card
    sd.rounded_rectangle([932, 158, 1936, 642], radius=28, fill=(7, 15, 13, 244),
                         outline=(31, 75, 64), width=2)
    draw_text(sd, (964, 184), "COLOR SYSTEM", size=20, fill=rgb(BRAND["jade"]), bold=True)
    draw_text(sd, (964, 214), "Obsidian + jade primary  ·  violet, amber & rose functional accents",
              size=14, fill=(148, 163, 184))
    swatches = [
        ("OBSIDIAN", "#08110E", "base / panels", None),
        ("ZAMASU JADE", "#34D399", "primary accent / action", rgb(BRAND["jade"])),
        ("ION MINT", "#A7F3D0", "light data / highlights", rgb(BRAND["mint"])),
        ("ION VIOLET", "#8B5CF6", "secondary / tech accent", rgb("#a78bfa")),
        ("SIGNAL AMBER", "#FBBF24", "caution / limits", rgb(BRAND["amber"])),
        ("ALERT ROSE", "#FB7185", "stop / unverified", rgb(BRAND["rose"])),
    ]
    sx0, sy0, sw, sg = 964, 254, 300, 16
    for i, (name, hx, role, txt_col) in enumerate(swatches):
        col = i % 3
        row = i // 3
        x = sx0 + col * (sw + sg)
        y = sy0 + row * 172
        outline = (31, 75, 64) if hx == "#08110E" else rgb(hx)
        sd.rounded_rectangle([x, y, x + sw, y + 92], radius=16,
                             fill=rgb(hx), outline=outline, width=2)
        draw_text(sd, (x + 2, y + 102), name, size=16, fill=WHITE, bold=True)
        draw_text(sd, (x + 2, y + 125), hx, size=13, fill=txt_col or (148, 163, 184),
                  bold=True, mono=True)
        draw_text(sd, (x + 86, y + 125), role, size=12, fill=(100, 116, 139))

    # type + voice card
    sd.rounded_rectangle([932, 666, 1936, 1190], radius=28, fill=(7, 15, 13, 244),
                         outline=(31, 75, 64), width=2)
    draw_text(sd, (964, 692), "TYPE & VOICE", size=20, fill=rgb(BRAND["jade"]), bold=True)
    draw_text(sd, (964, 722), "DejaVu Sans Bold display  /  DejaVu Sans Mono technical metadata",
              size=14, fill=(148, 163, 184))
    draw_zamasu_wordmark(sd, (964, 760), size=62, fill=WHITE, tracking=8.0)
    draw_tracked_text(sd, (1448, 786), "PRECISION IN MOTION", size=14, fill=rgb(BRAND["mint"]),
                      bold=True, tracking=2.0)
    sd.line([(964, 844), (1904, 844)], fill=(31, 75, 64), width=2)
    rows = [
        ("DISPLAY", "DejaVu Sans Bold, tracked uppercase for wordmark, sheet headers and system names."),
        ("TECHNICAL", "DejaVu Sans Mono for pins, limits, dimensions, command tokens and caveat tags."),
        ("NAMING", "ZAMASU (project)  ·  ZAMASU Auto-Fire (subsystem)  ·  ZAMASU // TITLE (sheet headers)."),
        ("VOICE", "Exact, safety-first, provenance-aware: state what is CAD-derived, verified or unverified; never hype or stock imagery."),
    ]
    ry = 862
    for label, body in rows:
        draw_tracked_text(sd, (964, ry), label, size=12, fill=rgb(BRAND["jade"]), bold=True, tracking=1.8)
        f = font(16)
        for j, line in enumerate(RL.wrap_text(sd, body, f, 902)):
            sd.text((1082, ry + j * 22), line, font=f, fill=(214, 222, 235))
        ry += 62
    draw_text(sd, (964, 1130), "Provenance: inspired by public ORCAS audit findings; ORCAS is attribution context, not the identity.",
              size=14, fill=(148, 163, 184))

    # footer
    sd.line([(64, 1212), (SW - 64, 1212)], fill=(31, 75, 64), width=2)
    draw_text(sd, (64, 1224), "ZAMASU  ·  reticle-Z identity  ·  obsidian + jade + ion violet",
              size=14, fill=(148, 163, 184))
    draw_text(sd, (SW - 64, 1224), "BRAND SYSTEM / 01  ·  CAD-DERIVED VISUALS ONLY", size=13,
              fill=(100, 116, 139), bold=True, mono=True, anchor="ra")
    RL.save_image(sheet.convert("RGB"), OUT / "zamasu_brand_sheet.png")
    return sheet.convert("RGB")


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------
GENERATORS = {
    "hero": make_hero,
    "annotated": make_annotated_overview,
    "exploded": make_exploded,
    "parts": make_parts_gallery,
    "dimensions": make_dimensions,
    "motion": make_motion_envelope,
    "closeup": make_autofire_closeup,
    "architecture": make_system_architecture,
    "power": make_power_interlock,
    "brand": make_brand_assets,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="subset of generator names")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        print("\n".join(GENERATORS))
        return
    names = args.only or list(GENERATORS)
    OUT.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)
    for name in names:
        if name not in GENERATORS:
            raise SystemExit(f"unknown generator {name!r}; choose from {', '.join(GENERATORS)}")
        t = time.time()
        print(f"[{name}] rendering ...", flush=True)
        GENERATORS[name]()
        print(f"[{name}] done in {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
