#!/usr/bin/env python3
"""Small dependency-light software renderer for the ZAMASU foam-dart turret.

The repository has no GPU/display in its build environment, so the gallery
images are produced by projecting the actual CadQuery tessellations / STL
meshes with an orthographic camera, flat directional shading, soft ground
shadows and Pillow compositing.  No external rendering service or stock
imagery is used.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


# ---------------------------------------------------------------------------
# Type helpers
# ---------------------------------------------------------------------------
def rgb(hex_color: str | Sequence[int]) -> tuple[int, int, int]:
    if isinstance(hex_color, str):
        s = hex_color.lstrip("#")
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(c) for c in hex_color)


def mix(a, b, t: float):
    return tuple(int(round(x * (1 - t) + y * t)) for x, y in zip(a, b))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def norm(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v)
    return v / n if n else v


def font(size: int, bold: bool = False, mono: bool = False):
    path = FONT_MONO if mono else (FONT_BOLD if bold else FONT_REG)
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------
@dataclass
class Mesh:
    V: np.ndarray                 # (n, 3) float64, world mm
    F: np.ndarray                 # (m, 3) int32
    color: tuple[int, int, int] = (150, 150, 150)
    name: str = ""
    alpha: float = 1.0
    ghost: bool = False
    specular: float = 0.06
    shade: float = 1.0
    edges: bool = False

    def translated(self, offset) -> "Mesh":
        return Mesh(self.V + np.asarray(offset, dtype=float), self.F, self.color,
                    self.name, self.alpha, self.ghost, self.specular, self.shade, self.edges)

    def rotated_x_at(self, z_axis: float, deg: float) -> "Mesh":
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        V = self.V.copy()
        y = V[:, 1].copy()
        z = V[:, 2] - z_axis
        V[:, 1] = y * c - z * s
        V[:, 2] = z_axis + y * s + z * c
        return Mesh(V, self.F, self.color, self.name, self.alpha, self.ghost,
                    self.specular, self.shade, self.edges)

    def rotated_z(self, deg: float) -> "Mesh":
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        V = self.V.copy()
        x = V[:, 0].copy()
        y = V[:, 1].copy()
        V[:, 0] = x * c - y * s
        V[:, 1] = x * s + y * c
        return Mesh(V, self.F, self.color, self.name, self.alpha, self.ghost,
                    self.specular, self.shade, self.edges)

    def transformed_scale(self, scale: float) -> "Mesh":
        return Mesh(self.V * scale, self.F, self.color, self.name, self.alpha,
                    self.ghost, self.specular, self.shade, self.edges)


def mesh_from_shape(shape, color, name="", tol=0.22, ang=0.3, **kw) -> Mesh:
    """Tessellate a CadQuery Workplane/Solid and force outward winding."""
    s = shape.val() if hasattr(shape, "val") else shape
    verts, faces = s.tessellate(tol, ang)
    V = np.array([v.toTuple() for v in verts], dtype=np.float64)
    F = np.array(faces, dtype=np.int32)
    if len(F):
        tri = V[F]
        vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6.0
        if vol < 0:
            F = F[:, [0, 2, 1]]
    return Mesh(V, F, rgb(color), name=name, **kw)


def mesh_from_stl(path: Path, color, name="", **kw) -> Mesh:
    import trimesh
    tm = trimesh.load(str(path), force="mesh")
    V = np.asarray(tm.vertices, dtype=np.float64)
    F = np.asarray(tm.faces, dtype=np.int32)
    tri = V[F]
    vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6.0
    if vol < 0:
        F = F[:, [0, 2, 1]]
    return Mesh(V, F, rgb(color), name=name, **kw)


# ---------------------------------------------------------------------------
# Camera and projection
# ---------------------------------------------------------------------------
@dataclass
class View:
    width: int
    height: int
    ss: int
    az: float
    el: float
    right: np.ndarray
    up: np.ndarray
    dir: np.ndarray            # from scene toward camera
    scale: float               # final pixels per mm
    uc: float
    vc: float
    box_px: tuple[float, float, float, float]  # x0,y0,x1,y1 final pixels

    def project(self, pts) -> np.ndarray:
        """Project world points (N,3) to final-image pixel coords (N,2)."""
        p = np.atleast_2d(np.asarray(pts, dtype=np.float64))
        u = p @ self.right
        v = p @ self.up
        x0, y0, x1, y1 = self.box_px
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        x = cx + (u - self.uc) * self.scale
        y = cy - (v - self.vc) * self.scale
        return np.stack([x, y], axis=-1)

    def project_ss(self, pts) -> np.ndarray:
        p = self.project(pts) * self.ss
        if self.ss != 1:
            # pixel centers: map x*x scale + (scale-1)/2 for exact alignment
            p = p + (self.ss - 1) / 2.0
        return p


def make_view(objects: Iterable[Mesh], width: int, height: int, az: float, el: float,
              box_px: tuple[float, float, float, float] | None = None,
              ss: int = 2, zoom: float = 1.0, extra_pts: np.ndarray | None = None,
              fit_pts: np.ndarray | None = None) -> View:
    right, up, direction = camera_basis(az, el)
    all_pts = []
    if fit_pts is not None and len(fit_pts):
        all_pts.append(np.asarray(fit_pts, dtype=float))
    else:
        for o in objects:
            if o.V is not None and len(o.V):
                all_pts.append(o.V)
        if extra_pts is not None and len(extra_pts):
            all_pts.append(np.asarray(extra_pts, dtype=float))
    pts = np.vstack(all_pts)
    u = pts @ right
    v = pts @ up
    umin, umax = float(u.min()), float(u.max())
    vmin, vmax = float(v.min()), float(v.max())
    if box_px is None:
        margin_x = width * 0.04
        margin_y = height * 0.04
        box_px = (margin_x, margin_y, width - margin_x, height - margin_y)
    x0, y0, x1, y1 = box_px
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / max(umax - umin, 1e-6), bh / max(vmax - vmin, 1e-6)) * zoom
    return View(width, height, ss, az, el, right, up, direction, scale,
                (umin + umax) / 2.0, (vmin + vmax) / 2.0, box_px)


def camera_basis(az_deg: float, el_deg: float):
    az, el = math.radians(az_deg), math.radians(el_deg)
    # az=0 looks from +Y (the muzzle/front) toward the origin.
    # positive az moves the camera toward +X (right side of turret).
    d = np.array([math.sin(az) * math.cos(el),
                  math.cos(az) * math.cos(el),
                  math.sin(el)], dtype=float)
    right = norm(np.cross(d, np.array([0.0, 0.0, 1.0])))
    up = norm(np.cross(right, d))
    return right, up, norm(d)


# ---------------------------------------------------------------------------
# Rasterisation
# ---------------------------------------------------------------------------
def background_gradient(width: int, height: int, top="#0b1220", bottom="#17243b",
                        glow=None, glow_center=(0.5, 0.45), glow_radius=0.8,
                        vignette=0.35, dots=False) -> Image.Image:
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    t = (yy / max(height - 1, 1))[..., None]
    c_top = np.array(rgb(top), dtype=np.float32)
    c_bot = np.array(rgb(bottom), dtype=np.float32)
    img = c_top * (1 - t) + c_bot * t
    if glow is not None:
        gc = np.array(rgb(glow), dtype=np.float32)
        gx, gy = glow_center[0] * width, glow_center[1] * height
        r = math.hypot(width, height) * glow_radius
        d2 = ((xx - gx) ** 2 + (yy - gy) ** 2) / max(r * r, 1.0)
        strength = np.exp(-d2 * 2.2)[..., None] * 0.55
        img = img * (1 - strength) + gc * strength
    if vignette:
        nx = (xx - width / 2) / (width / 2)
        ny = (yy - height / 2) / (height / 2)
        v = np.clip(1.0 - vignette * (nx * nx + ny * ny) * 0.55, 0.25, 1.0)
        img *= v[..., None]
    if dots:
        spacing = max(24, int(width / 52))
        mask = ((xx.astype(np.int32) % spacing == 0) & (yy.astype(np.int32) % spacing == 0))
        img[mask] = np.clip(img[mask] + 20, 0, 255)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def _light_vectors(right, up, direction):
    key = norm(0.48 * right + 0.68 * up + 0.72 * direction)
    fill = norm(-0.70 * right + 0.20 * up + 0.55 * direction)
    rim = norm(-0.25 * right - 0.55 * up + 0.72 * direction)
    return key, fill, rim


def _shade_triangle_batch(mesh: Mesh, right, up, direction, key, fill, rim):
    if not len(mesh.F):
        return None
    tri = mesh.V[mesh.F]                        # (m,3,3)
    e1 = tri[:, 1] - tri[:, 0]
    e2 = tri[:, 2] - tri[:, 0]
    n = np.cross(e1, e2)
    ln = np.linalg.norm(n, axis=1)
    good = ln > 1e-9
    n = n / np.maximum(ln[:, None], 1e-9)
    visible = (n @ direction) > -0.02
    visible &= good
    if not np.any(visible):
        return None
    tri = tri[visible]
    n = n[visible]
    d_key = np.clip(n @ key, 0, 1)
    d_fill = np.clip(n @ fill, 0, 1)
    d_rim = np.clip(n @ rim, 0, 1)
    d_cam = np.clip(n @ direction, 0, 1)
    base = np.array(mesh.color, dtype=np.float32)[None, :]
    val = 0.25 + 0.68 * d_key + 0.20 * d_fill + 0.10 * d_rim + 0.07 * d_cam
    col = base * val[:, None] * mesh.shade
    # subtle cool rim light
    rim_col = np.array([150.0, 190.0, 255.0], dtype=np.float32)
    col = col + (d_rim ** 2)[:, None] * 12.0 * rim_col[None, :] / 255.0
    # modest specular highlight
    if mesh.specular:
        spec = (d_key ** 18) * mesh.specular * 255.0
        col = col + spec[:, None]
    col = np.clip(col, 0, 255).astype(np.uint8)
    depth = (tri.mean(axis=1) @ direction)
    return tri, col, depth


def _draw_triangles(draw: ImageDraw.ImageDraw, view: View, tri: np.ndarray,
                    colors: np.ndarray, depth: np.ndarray, alpha: int = 255,
                    outline: bool = True):
    order = np.argsort(depth)  # far (smaller depth) first, camera is +dir
    # project all vertices at once
    pts = view.project_ss(tri.reshape(-1, 3)).reshape(-1, 3, 2)
    pts_i = np.rint(pts).astype(np.int32)
    for idx in order:
        p = pts_i[idx]
        c = colors[idx]
        fill = (int(c[0]), int(c[1]), int(c[2]), alpha)
        xy = [(int(p[0, 0]), int(p[0, 1])),
              (int(p[1, 0]), int(p[1, 1])),
              (int(p[2, 0]), int(p[2, 1]))]
        draw.polygon(xy, fill=fill, outline=fill if outline else None)


def _rasterize_zbuffer(batches, view: View, ss: int):
    """Rasterise shaded triangle batches into a supersampled z-buffered image.

    Returns (img_uint8_HxWx3, mask_bool_HxW) at supersampled resolution.
    Per-pixel interpolated depth eliminates the painter-ordering artefacts that
    would otherwise show large flat parts poking through neighbouring parts.
    """
    W = int(round(view.width * ss))
    H = int(round(view.height * ss))
    zbuf = np.full((H, W), -1e30, dtype=np.float64)
    img = np.zeros((H, W, 3), dtype=np.uint8)
    mask = np.zeros((H, W), dtype=bool)
    for tri, colors, _depth_centroid in batches:
        m = len(tri)
        if m == 0:
            continue
        pts = view.project(tri.reshape(-1, 3)).reshape(m, 3, 2) * ss
        depths = tri @ view.dir                      # (m, 3) world-mm depth
        for i in range(m):
            (x0, y0), (x1, y1), (x2, y2) = pts[i]
            minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
            miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
            if maxx < 0 or minx > W or maxy < 0 or miny > H:
                continue
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-8:
                continue
            left = max(0, int(math.floor(minx)))
            right = min(W - 1, int(math.ceil(maxx)))
            top = max(0, int(math.floor(miny)))
            bottom = min(H - 1, int(math.ceil(maxy)))
            if right < left or bottom < top:
                continue
            xs = (np.arange(left, right + 1, dtype=np.float64) + 0.5)[None, :]
            ys = (np.arange(top, bottom + 1, dtype=np.float64) + 0.5)[:, None]
            inv = 1.0 / area
            w0 = ((x1 - xs) * (y2 - ys) - (x2 - xs) * (y1 - ys)) * inv
            w1 = ((x2 - xs) * (y0 - ys) - (x0 - xs) * (y2 - ys)) * inv
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-7) & (w1 >= -1e-7) & (w2 >= -1e-7)
            if not inside.any():
                continue
            d0, d1, d2 = depths[i]
            z = w0 * d0 + w1 * d1 + w2 * d2
            zb = zbuf[top:bottom + 1, left:right + 1]
            upd = inside & (z > zb)
            if not upd.any():
                continue
            zb[upd] = z[upd]
            block = img[top:bottom + 1, left:right + 1]
            block[upd] = colors[i]
            mblock = mask[top:bottom + 1, left:right + 1]
            mblock[upd] = True
    return img, mask


def _downsample_composite(bg_rgb: Image.Image, rgb_ss: np.ndarray, mask_ss: np.ndarray,
                          ss: int, alpha: float = 1.0) -> Image.Image:
    """Downsample premultiplied RGB + coverage and composite over bg."""
    W, H = bg_rgb.size
    prem = np.where(mask_ss[..., None], rgb_ss, 0).astype(np.uint8)
    if ss != 1:
        rgb_img = Image.fromarray(prem, "RGB").resize((W, H), Image.Resampling.LANCZOS)
        a_img = Image.fromarray((mask_ss.astype(np.uint8) * 255), "L").resize(
            (W, H), Image.Resampling.LANCZOS)
        a = (np.asarray(a_img, dtype=np.float32) / 255.0 * alpha)[..., None]
        pm = np.asarray(rgb_img, dtype=np.float32) * alpha
    else:
        a = (mask_ss.astype(np.float32) * alpha)[..., None]
        pm = rgb_ss.astype(np.float32) * (mask_ss.astype(np.float32) * alpha)[..., None]
    bg = np.asarray(bg_rgb, dtype=np.float32)
    out = bg * (1.0 - a) + pm
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def render_scene(objects: Sequence[Mesh], width: int, height: int, az: float, el: float,
                 box_px=None, zoom: float = 1.0, ss: int = 2,
                 bg: dict | None = None, shadow: bool = True,
                 shadow_strength: float = 0.55, shadow_blur: float = 11.0,
                 shadow_offset_ground: float = 0.0,
                 silhouette_alpha: bool = False,
                 extra_pts=None, fit_pts=None) -> tuple[Image.Image, View]:
    """Render a list of Mesh objects and return (RGB/RGBA PIL image, View)."""
    bg = bg or {}
    view = make_view(objects, width, height, az, el, box_px=box_px, ss=ss,
                     zoom=zoom, extra_pts=extra_pts, fit_pts=fit_pts)
    bg_img = background_gradient(width, height, **bg).convert("RGBA")

    # ---- soft ground shadow (drawn onto final-res background before objects)
    if shadow:
        mask_ss = Image.new("L", (width * ss, height * ss), 0)
        md = ImageDraw.Draw(mask_ss)
        light = norm(np.array([-0.35, 0.22, 0.90]))
        for mesh in objects:
            if mesh.ghost:
                continue
            V = mesh.V.copy()
            z = np.maximum(V[:, 2] - shadow_offset_ground, 0.0)
            Vsh = V.copy()
            Vsh[:, 0] -= (z / light[2]) * light[0]
            Vsh[:, 1] -= (z / light[2]) * light[1]
            Vsh[:, 2] = shadow_offset_ground
            tri = Vsh[mesh.F]
            pts = view.project_ss(tri.reshape(-1, 3)).reshape(-1, 3, 2)
            pts_i = np.rint(pts).astype(np.int32)
            for p in pts_i[::1]:
                md.polygon([(int(p[0, 0]), int(p[0, 1])),
                            (int(p[1, 0]), int(p[1, 1])),
                            (int(p[2, 0]), int(p[2, 1]))], fill=255)
        mask = mask_ss.resize((width, height), Image.Resampling.LANCZOS)
        mask = mask.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        # scale alpha
        alpha = mask.point(lambda v: int(min(255, v * shadow_strength)))
        shadow_layer = Image.new("RGBA", (width, height), (4, 9, 18, 0))
        shadow_layer.putalpha(alpha)
        bg_img = Image.alpha_composite(bg_img, shadow_layer)

    # ---- opaque objects: z-buffered software rasterisation at SS resolution
    key, fill, rim = _light_vectors(view.right, view.up, view.dir)
    opaque_batches = []
    ghost_objs = []
    for mesh in objects:
        if mesh.ghost:
            ghost_objs.append(mesh)
            continue
        shaded = _shade_triangle_batch(mesh, view.right, view.up, view.dir, key, fill, rim)
        if shaded is not None:
            opaque_batches.append(shaded)
    bg_rgb = bg_img.convert("RGB")
    if opaque_batches:
        rgb_ss, mask_ss = _rasterize_zbuffer(opaque_batches, view, ss)
        bg_rgb = _downsample_composite(bg_rgb, rgb_ss, mask_ss, ss)

    # ---- ghost objects: render each with uniform transparency and composite
    out_rgba = bg_rgb.convert("RGBA")
    for mesh in ghost_objs:
        gshaded = _shade_triangle_batch(mesh, view.right, view.up, view.dir, key, fill, rim)
        if gshaded is None:
            continue
        glayer = Image.new("RGBA", (width * ss, height * ss), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glayer)
        _draw_triangles(gd, view, *gshaded)
        if ss != 1:
            glayer = glayer.resize((width, height), Image.Resampling.LANCZOS)
        a = glayer.getchannel("A")
        sc = clamp(mesh.alpha, 0, 1)
        a = a.point(lambda v: int(v * sc))
        glayer.putalpha(a)
        out_rgba = Image.alpha_composite(out_rgba, glayer)

    if silhouette_alpha:
        return out_rgba, view
    return out_rgba.convert("RGB"), view


# ---------------------------------------------------------------------------
# Drawing helpers for annotated compositions
# ---------------------------------------------------------------------------
def draw_text(draw: ImageDraw.ImageDraw, xy, text: str, size=28, fill=(255, 255, 255),
              bold=False, mono=False, anchor="la", stroke=0, stroke_fill=None):
    draw.text(xy, text, font=font(size, bold=bold, mono=mono), fill=fill, anchor=anchor,
              stroke_width=stroke, stroke_fill=stroke_fill)


def tracked_text_width(draw: ImageDraw.ImageDraw, text: str, size=28, bold=False,
                       mono=False, tracking=0) -> float:
    """Width in pixels of text drawn with extra letter spacing."""
    if not text:
        return 0.0
    f = font(size, bold=bold, mono=mono)
    return sum(draw.textlength(ch, font=f) for ch in text) + max(0, len(text) - 1) * tracking


def draw_tracked_text(draw: ImageDraw.ImageDraw, xy, text: str, size=28,
                      fill=(255, 255, 255), bold=False, mono=False, tracking=0,
                      anchor="la") -> float:
    """Draw text with letter spacing; horizontal anchor l/m/r, vertical anchor from PIL."""
    f = font(size, bold=bold, mono=mono)
    x, y = float(xy[0]), float(xy[1])
    width = tracked_text_width(draw, text, size=size, bold=bold, mono=mono, tracking=tracking)
    if anchor and anchor[0] == "m":
        x -= width / 2.0
    elif anchor and anchor[0] == "r":
        x -= width
    char_anchor = ("l" + anchor[1]) if anchor and len(anchor) == 2 else "la"
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=f, fill=fill, anchor=char_anchor)
        x += draw.textlength(ch, font=f) + (tracking if i < len(text) - 1 else 0)
    return width


def draw_multiline(draw: ImageDraw.ImageDraw, xy, lines, size=24, fill=(230, 237, 247),
                   spacing=1.25, bold=False, mono=False, anchor="la"):
    f = font(size, bold=bold, mono=mono)
    x, y = xy
    line_h = int(size * spacing)
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=f, fill=fill, anchor=anchor)
    return y + len(lines) * line_h


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if not cur or draw.textlength(test, font=fnt) <= max_width:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def arrow(draw: ImageDraw.ImageDraw, p0, p1, color=(148, 163, 184), width=3,
          head=12, double=False):
    p0 = tuple(map(float, p0))
    p1 = tuple(map(float, p1))
    draw.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for tip, direction in [(p1, ang)] + ([(p0, ang + math.pi)] if double else []):
        a1 = direction + math.radians(150)
        a2 = direction - math.radians(150)
        pts = [tip,
               (tip[0] + head * math.cos(a1), tip[1] + head * math.sin(a1)),
               (tip[0] + head * math.cos(a2), tip[1] + head * math.sin(a2))]
        draw.polygon(pts, fill=color)


def dimension(draw: ImageDraw.ImageDraw, p0, p1, label: str, color=(125, 211, 252),
              width=3, size=22, offset=0, text_fill=None, bg=None, bold=True):
    """Draw a dimension line between p0/p1 with end ticks and a centered label."""
    p0 = np.array(p0, dtype=float)
    p1 = np.array(p1, dtype=float)
    d = p1 - p0
    ln = np.linalg.norm(d)
    if ln < 1:
        return
    u = d / ln
    n = np.array([-u[1], u[0]])
    # extension ticks
    tick = 12
    draw.line([tuple(p0 - n * tick), tuple(p1 + n * tick)], fill=color, width=width)
    arrow(draw, p0, p1, color=color, width=width, head=10, double=True)
    mid = (p0 + p1) / 2 + n * offset
    if label:
        f = font(size, bold=bold)
        tw = draw.textlength(label, font=f)
        th = size
        if bg:
            pad = 5
            draw.rounded_rectangle([mid[0] - tw / 2 - pad, mid[1] - th * 0.75 - pad,
                                    mid[0] + tw / 2 + pad, mid[1] + th * 0.65 + pad],
                                   radius=6, fill=bg)
        draw.text((mid[0], mid[1]), label, font=f, fill=text_fill or color, anchor="mm")


def panel(draw: ImageDraw.ImageDraw, box, title=None, fill=(15, 23, 42, 200),
          outline=(71, 85, 105), radius=18, title_fill=(248, 250, 252),
          title_size=24, title_bg=None):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)
    if title:
        x0, y0, x1, y1 = box
        f = font(title_size, bold=True)
        tw = draw.textlength(title, font=f)
        pad = 14
        tb = [x0 + 18, y0 - title_size * 0.65 - pad, x0 + 18 + tw + pad * 2, y0 + title_size * 0.55 + pad]
        draw.rounded_rectangle(tb, radius=10, fill=title_bg or (30, 41, 59), outline=(51, 65, 85), width=2)
        draw.text((x0 + 18 + pad, y0), title, font=f, fill=title_fill, anchor="lm")


def circle_badge(draw: ImageDraw.ImageDraw, center, radius, text, fill, text_fill=(255, 255, 255),
                 size=20, bold=True):
    cx, cy = center
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=fill)
    draw.text((cx, cy), text, font=font(size, bold=bold), fill=text_fill, anchor="mm")


def save_image(img: Image.Image, path: Path, quality_png: bool = True, optimize: bool = True):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".png":
        img.save(path, format="PNG", optimize=optimize)
    else:
        img.save(path)
