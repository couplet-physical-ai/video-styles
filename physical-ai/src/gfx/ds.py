"""Design system for the "Introducing Physical AI @ Exowatt" film graphics.

Everything visual that more than one asset uses lives here: the beat grid, the site palette, the two site faces
(Inter Exo for words, Mono Exo for labels and numbers) shaped with HarfBuzz and drawn with Skia at subpixel
positions, easing, and the site's components (kicker, stamp, giant number + count-up, night panel, bracket
corners, elbow connector, kinetic word reveal, digit-wave background, soft scrims).

Coordinates are 1920x1080 pixels, y down. Every "frame" argument is asset-relative and may be fractional.
"""
from __future__ import annotations

import functools
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import skia
import uharfbuzz as hb

# ------------------------------------------------------------------ grid
W, H, FPS = 1920, 1080, 30
BEAT = 30 * 60 / 139  # 12.9496... frames
SAFE_X, SAFE_Y = 96, 72


def frames_of(b0: float, b1: float) -> tuple[int, int]:
    """Film frame range [start, end) of an asset spanning beats [b0, b1)."""
    return round(b0 * BEAT), round(b1 * BEAT)


# ------------------------------------------------------------------ palette (site CSS, nothing else)
PAPER = "#F4F1EB"
CARD = "#FAF8F4"
INK = "#11110F"
GRAPHITE = "#1D1C1A"
BLACK = "#050404"
PANEL = "#242421"
STONE = "#A29D96"

NIGHT = dict(bg=INK, fg=PAPER, fg2="#CFCAC3", fg3="#B7B3AA", line="#393935", line2="#666660", card=PANEL)
DAY = dict(bg=PAPER, fg=INK, fg2="#373934", fg3="#53564E", line="#CECAC0", line2="#969990", card=CARD)


def rgb(hexs: str) -> tuple[float, float, float]:
    h = hexs.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def mix(a: str, b: str, k: float) -> str:
    ra, rb = rgb(a), rgb(b)
    k = clamp(k)
    return "#" + "".join(f"{round((x + (y - x) * k) * 255):02X}" for x, y in zip(ra, rb))


def paint(color: str, alpha: float = 1.0, stroke: float | None = None, aa: bool = True) -> skia.Paint:
    r, g, b = rgb(color)
    p = skia.Paint(AntiAlias=aa)
    p.setColor4f(skia.Color4f(r, g, b, clamp(alpha)))
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kMiter_Join)
    return p


# ------------------------------------------------------------------ easing
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def prog(f: float, f0: float, dur: float) -> float:
    """0..1 progress of an animation that starts at frame f0 and lasts dur frames."""
    if dur <= 0:
        return 1.0 if f >= f0 else 0.0
    return clamp((f - f0) / dur)


def out_cubic(t: float) -> float:
    t = clamp(t)
    return 1 - (1 - t) ** 3


def out_quint(t: float) -> float:
    t = clamp(t)
    return 1 - (1 - t) ** 5


def out_expo(t: float) -> float:
    t = clamp(t)
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)


def in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def in_quad(t: float) -> float:
    t = clamp(t)
    return t * t


def in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def smooth(t: float) -> float:
    t = clamp(t)
    return t * t * (3 - 2 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ------------------------------------------------------------------ fonts
FONT_DIR = Path(__file__).resolve().parent / "fonts"
WGHT = (ord("w") << 24) | (ord("g") << 16) | (ord("h") << 8) | ord("t")


class Face:
    """One variable face at one weight: a HarfBuzz font for shaping and a Skia typeface for drawing."""

    def __init__(self, file: str, wght: float):
        path = str(FONT_DIR / file)
        self.wght = wght
        blob = hb.Blob.from_file_path(path)
        self.hbface = hb.Face(blob)
        self.upem = self.hbface.upem
        self.hbfont = hb.Font(self.hbface)
        self.hbfont.set_variations({"wght": float(wght)})
        base = skia.Typeface.MakeFromFile(path)
        coords = skia.FontArguments.VariationPosition.Coordinates(
            [skia.FontArguments.VariationPosition.Coordinate(WGHT, float(wght))])
        args = skia.FontArguments()
        args.setVariationDesignPosition(skia.FontArguments.VariationPosition(coords))
        self.tf = base.makeClone(args)
        self._fonts: dict[float, skia.Font] = {}
        m = self.font(1000).getMetrics()
        self.cap = m.fCapHeight / 1000.0      # in em
        self.xh = m.fXHeight / 1000.0
        self.asc = -m.fAscent / 1000.0
        self.desc = m.fDescent / 1000.0

    def font(self, size: float) -> skia.Font:
        f = self._fonts.get(size)
        if f is None:
            f = skia.Font(self.tf, size)
            f.setSubpixel(True)
            f.setEdging(skia.Font.Edging.kAntiAlias)
            f.setHinting(skia.FontHinting.kNone)
            f.setLinearMetrics(True)
            f.setBaselineSnap(False)
            self._fonts[size] = f
        return f


@functools.lru_cache(maxsize=None)
def face(kind: str, wght: float = 500) -> Face:
    return Face({"sans": "inter.ttf", "mono": "mono.ttf"}[kind], wght)


SANS_FEATS = {"kern": True, "calt": True, "cv11": True}
MONO_FEATS = {"kern": True, "calt": False, "liga": False}


@dataclass
class Run:
    """A shaped run: glyph ids with pen positions relative to its own origin (left baseline)."""
    face: Face
    size: float
    text: str
    glyphs: list
    xs: list
    ys: list
    width: float
    clusters: list = field(default_factory=list)

    @property
    def cap(self) -> float:
        return self.face.cap * self.size

    @property
    def asc(self) -> float:
        return self.face.asc * self.size

    @property
    def desc(self) -> float:
        return self.face.desc * self.size


@functools.lru_cache(maxsize=4096)
def shape(kind: str, text: str, size: float, wght: float = 500, track: float = 0.0, upper: bool = False) -> Run:
    """Shape text with HarfBuzz (kerning, the site's cv11 single-storey a), CSS-style letter-spacing in em."""
    fc = face(kind, wght)
    if upper:
        text = text.upper()
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(fc.hbfont, buf, SANS_FEATS if kind == "sans" else MONO_FEATS)
    sc = size / fc.upem
    glyphs, xs, ys, cl = [], [], [], []
    x = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append(info.codepoint)
        xs.append(x + pos.x_offset * sc)
        ys.append(-pos.y_offset * sc)
        cl.append(info.cluster)
        x += pos.x_advance * sc + track * size
    width = x - (track * size if glyphs else 0.0)
    return Run(fc, size, text, glyphs, xs, ys, width, cl)


def draw_run(c: skia.Canvas, run: Run, x: float, y: float, p: skia.Paint) -> None:
    if not run.glyphs:
        return
    b = skia.TextBlobBuilder()
    b.allocRunPos(run.face.font(run.size), run.glyphs, [skia.Point(x + gx, y + gy) for gx, gy in zip(run.xs, run.ys)])
    blob = b.make()
    if blob is not None:
        c.drawTextBlob(blob, 0, 0, p)


def text(c, s, x, y, kind="sans", size=32, wght=500, track=0.0, color=PAPER, alpha=1.0, upper=False, anchor="l") -> Run:
    """Draw one line with its baseline at y. anchor l/c/r is horizontal."""
    r = shape(kind, s, size, wght, track, upper)
    if anchor == "c":
        x -= r.width / 2
    elif anchor == "r":
        x -= r.width
    if alpha > 0:
        draw_run(c, r, x, y, paint(color, alpha))
    return r


def width(s, kind="sans", size=32, wght=500, track=0.0, upper=False) -> float:
    return shape(kind, s, size, wght, track, upper).width


def wrap(s: str, maxw: float, kind="sans", size=32, wght=400, track=0.0, balance=True) -> list[str]:
    """Word wrap on shaped widths (CSS text-wrap: balance by default: the same line count as greedy, the narrowest
    measure that keeps it). A non-breaking space keeps two words together."""
    lines = _wrap_greedy(s, maxw, kind, size, wght, track)
    if not balance or len(lines) < 2:
        return lines
    lo, hi = maxw * 0.5, maxw
    for _ in range(18):
        mid = (lo + hi) / 2
        if len(_wrap_greedy(s, mid, kind, size, wght, track)) <= len(lines):
            hi = mid
        else:
            lo = mid
    return _wrap_greedy(s, hi + 0.5, kind, size, wght, track)


def _wrap_greedy(s, maxw, kind, size, wght, track):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        cand = wd if not cur else cur + " " + wd
        if cur and width(cand.replace("\u00a0", " "), kind, size, wght, track) > maxw:
            lines.append(cur)
            cur = wd
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return [ln.replace("\u00a0", " ") for ln in lines]


# Site type roles (1080p, roughly 2x the site's desktop CSS)
T_DISPLAY = -0.05     # Inter 500 display tracking (em)
T_TITLE = -0.035      # Inter 500 titles
T_BODY = -0.014       # Inter 400 claims
T_MONO = 0.08         # uppercase mono labels
T_GIANT = -0.075      # giant numbers


# ------------------------------------------------------------------ primitives
def hline(c, x0, x1, y, color, alpha=1.0, w=2.0):
    """Crisp horizontal hairline: a w-px rect starting at integer y."""
    if x1 <= x0 or alpha <= 0:
        return
    c.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + w), paint(color, alpha))


def vline(c, x, y0, y1, color, alpha=1.0, w=2.0):
    if y1 <= y0 or alpha <= 0:
        return
    c.drawRect(skia.Rect.MakeLTRB(x, y0, x + w, y1), paint(color, alpha))


def box(c, x, y, w, h, color, alpha=1.0, bw=2.0):
    """Outlined box whose OUTER edge is the rect (border drawn inside)."""
    if alpha <= 0:
        return
    p = paint(color, alpha)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, bw), p)
    c.drawRect(skia.Rect.MakeXYWH(x, y + h - bw, w, bw), p)
    c.drawRect(skia.Rect.MakeXYWH(x, y + bw, bw, h - 2 * bw), p)
    c.drawRect(skia.Rect.MakeXYWH(x + w - bw, y + bw, bw, h - 2 * bw), p)


def rect(c, x, y, w, h, color, alpha=1.0):
    if alpha <= 0 or w <= 0 or h <= 0:
        return
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(color, alpha))


def fill(c, color, alpha=1.0):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(color, alpha))


# ------------------------------------------------------------------ kicker: [01] LABEL ———
KICK_BOX = (72, 54)


def kicker(c, x, y, n: str | None, label: str, th=NIGHT, alpha=1.0, rule=140, size=28, reveal=1.0, nsize=26) -> float:
    """Site kicker at top-left (x, y). Returns its right edge. reveal 0..1 draws the trailing rule."""
    cx = x
    mid = y + KICK_BOX[1] / 2
    if n is not None:
        bw, bh = KICK_BOX
        box(c, x, y, bw, bh, th["line2"], alpha)
        r = shape("mono", n, nsize, 500, 0.04)
        draw_run(c, r, x + (bw - r.width) / 2, mid + r.cap / 2, paint(th["fg"], alpha))
        cx = x + bw + 16
    r = shape("mono", label, size, 500, T_MONO, upper=True)
    draw_run(c, r, cx, mid + r.cap / 2, paint(th["fg3"], alpha))
    cx += r.width
    if rule:
        rx = cx + 20
        hline(c, rx, rx + rule * out_cubic(reveal), round(mid) - 1, th["line2"], alpha)
        cx = rx + rule
    return cx


# ------------------------------------------------------------------ stamp: [■ REAL]
FILLED = {"REAL", "IN USE"}


def stamp_size(label: str, size=26, border=True) -> tuple[float, float]:
    r = shape("mono", label, size, 500, T_MONO, upper=True)
    sq = size / 2
    if border:
        return 14 + sq + 14 + r.width + 14, size + 20
    return sq + 14 + r.width, size


def stamp(c, x, y, label: str, th=NIGHT, alpha=1.0, size=26, border=True, color=None) -> tuple[float, float]:
    """Site stamp with its top-left at (x, y). REAL / IN USE carry a filled square (as on the site), the rest an
    outlined one. Returns (w, h)."""
    w, h = stamp_size(label, size, border)
    col = color or th["fg"]
    if border:
        box(c, x, y, w, h, th["line2"], alpha)
        ix, mid = x + 14, y + h / 2
    else:
        ix, mid = x, y + h / 2
    sq = size / 2
    sy = round(mid - sq / 2)
    sx = round(ix)
    if label.upper() in FILLED:
        rect(c, sx, sy, sq, sq, col, alpha)
    else:
        box(c, sx, sy, sq, sq, col, alpha, bw=2.0)
    r = shape("mono", label, size, 500, T_MONO, upper=True)
    draw_run(c, r, ix + sq + 14, mid + r.cap / 2, paint(col, alpha))
    return w, h


# ------------------------------------------------------------------ giant number + count-up
def count_str(final: str, v: float) -> str:
    """The count-up string for value v of a final string; equals `final` exactly when v reaches the target."""
    if final == "10/10":
        return f"{int(round(v))}/10"
    if final == "~49":
        return f"~{int(round(v))}"
    if final == "12,288":
        return f"{int(round(v)):,}"
    if final in ("0.631", "0.975"):
        return f"{v:.3f}"
    raise ValueError(final)


def target_of(final: str) -> float:
    return {"10/10": 10, "~49": 49, "12,288": 12288, "0.631": 0.631, "0.975": 0.975}[final]


def counted(final: str, f: float, f0: float, f1: float) -> str:
    p = clamp((f - f0) / max(1e-6, f1 - f0))
    if p >= 1:
        return final
    return count_str(final, target_of(final) * out_cubic(p))


@dataclass
class Giant:
    final: str
    size: float
    unit: str | None = None
    unit_scale: float = 0.2

    @property
    def run(self) -> Run:
        return shape("mono", self.final, self.size, 500, T_GIANT)

    @property
    def unit_run(self) -> Run | None:
        if not self.unit:
            return None
        return shape("mono", self.unit, round(self.size * self.unit_scale), 500, -0.025)

    @property
    def gap(self) -> float:
        return self.size * 0.04

    @property
    def width(self) -> float:
        w = self.run.width
        if self.unit_run:
            w += self.gap + self.unit_run.width
        return w

    @property
    def cap(self) -> float:
        return self.run.cap

    def draw(self, c, x, y, s: str | None = None, color=PAPER, alpha=1.0) -> float:
        """Baseline at y, left edge of the FINAL string at x; a shorter count string is right-aligned to it so the
        unit and stamp never move. Returns the right edge (after the unit)."""
        s = self.final if s is None else s
        full = self.run
        r = shape("mono", s, self.size, 500, T_GIANT)
        draw_run(c, r, x + full.width - r.width, y, paint(color, alpha))
        right = x + full.width
        if self.unit_run:
            ux = right + self.gap
            draw_run(c, self.unit_run, ux, y, paint(color, alpha))
            right = ux + self.unit_run.width
        return right


# ------------------------------------------------------------------ night panel
def panel_anim(f: float, f_in: float, n_frames: float, rise=24.0, dur_in=5.0, dur_out=3.0) -> tuple[float, float]:
    """(alpha, dy) for a panel that slides in at f_in and leaves in the last dur_out frames of the asset."""
    a_in = out_cubic(prog(f, f_in, dur_in))
    dy = (1 - a_in) * rise
    out = prog(f, n_frames - dur_out, dur_out)
    a = a_in * (1 - in_cubic(out))
    dy += in_cubic(out) * rise * 0.6
    return a, dy


def night_panel(c, x, y, w, h, alpha=1.0, color=INK, opacity=0.92):
    rect(c, x, y, w, h, color, opacity * alpha)


# ------------------------------------------------------------------ bracket corners
def brackets(c, x0, y0, x1, y1, arm=28.0, t=1.0, color=PAPER, alpha=1.0, w=2.0):
    """Four L corners on the rect, arms grown by t (0..1). The stroke sits inside the rect."""
    if t <= 0 or alpha <= 0:
        return
    a = arm * clamp(t)
    p = paint(color, alpha)
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        # horizontal arm
        hx0 = cx if sx > 0 else cx - a
        hy0 = cy if sy > 0 else cy - w
        c.drawRect(skia.Rect.MakeXYWH(hx0, hy0, a, w), p)
        vx0 = cx if sx > 0 else cx - w
        vy0 = cy if sy > 0 else cy - a
        c.drawRect(skia.Rect.MakeXYWH(vx0, vy0, w, a), p)


# ------------------------------------------------------------------ elbow connector
def polyline_partial(pts, t):
    """The first t (0..1) of a polyline's length, as a list of points."""
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(segs)
    want = total * clamp(t)
    out = [pts[0]]
    for i, s in enumerate(segs):
        if want >= s:
            out.append(pts[i + 1])
            want -= s
        else:
            if s > 0 and want > 0:
                k = want / s
                out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k))
            break
    return out


def elbow(c, pts, t=1.0, color=PAPER, alpha=1.0, w=2.0, end_square=True, sq=6.0):
    """2-px connector along axis-aligned points, drawn up to t; an outlined sq-px square at the far end at t=1."""
    if t <= 0 or alpha <= 0:
        return
    pts = [tuple(map(float, q)) for q in pts]
    if end_square:  # the line stops at the square's edge
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        d = math.dist((ax, ay), (bx, by))
        cut = sq / 2 + w
        if d > cut:
            pts[-1] = (bx - (bx - ax) / d * cut, by - (by - ay) / d * cut)
            end = (bx, by)
        else:
            end = (bx, by)
    part = polyline_partial(pts, t)
    p = paint(color, alpha)
    for (ax, ay), (bx, by) in zip(part, part[1:]):
        if abs(ay - by) < 1e-6:  # horizontal
            lo, hi = min(ax, bx), max(ax, bx)
            c.drawRect(skia.Rect.MakeLTRB(lo - w / 2, ay - w / 2, hi + w / 2, ay + w / 2), p)
        else:
            lo, hi = min(ay, by), max(ay, by)
            c.drawRect(skia.Rect.MakeLTRB(ax - w / 2, lo - w / 2, ax + w / 2, hi + w / 2), p)
    if end_square and t >= 1:
        ex, ey = end
        s = sq + 2 * w
        box(c, round(ex - s / 2), round(ey - s / 2), s, s, color, alpha, bw=w)


# ------------------------------------------------------------------ kinetic words
def word_in(c, run: Run, x, y, f, f0, color=PAPER, rise=52.0, dur=4.0, alpha=1.0, mask=True, mask_pad=None):
    """A word that rises `rise` px into a mask at its line box, landing over `dur` frames from f0 (ease-out quint).
    Nothing is drawn before f0. Words already landed stay put."""
    t = prog(f, f0, dur)
    if f < f0 or alpha <= 0:
        return
    e = out_quint(t)
    dy = (1 - e) * rise
    a = alpha * clamp(t * 2.2 + 0.15)
    if mask:
        pad = mask_pad if mask_pad is not None else run.size * 0.12
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(x - run.size, y - run.asc - pad, x + run.width + run.size, y + run.desc + pad))
        draw_run(c, run, x, y + dy, paint(color, a))
        c.restore()
    else:
        draw_run(c, run, x, y + dy, paint(color, a))


def line_words(s: str, kind="sans", size=150, wght=500, track=T_DISPLAY) -> list[tuple[str, float, Run]]:
    """Split a line into words with their x offsets inside the full shaped line (keeps kerning/spacing)."""
    full = shape(kind, s, size, wght, track)
    out = []
    idx = 0
    for wd in s.split(" "):
        start = s.index(wd, idx)
        idx = start + len(wd)
        # pen x of the first glyph of this word
        gx = next(full.xs[i] - full.ys[i] * 0 for i, cl in enumerate(full.clusters) if cl == start)
        out.append((wd, gx, shape(kind, wd, size, wght, track)))
    return out


# ------------------------------------------------------------------ exits
def exit_up(f, n_frames, dur=3.0, dist=90.0):
    """(alpha, dy) for a fast exit in the last dur frames (ease-in)."""
    t = in_cubic(prog(f, n_frames - dur, dur))
    return 1 - t, -dist * t


# ------------------------------------------------------------------ soft scrims (the only gradients allowed)
def scrim_radial(c, cx, cy, rx, ry, alpha, color="#000000"):
    """Very soft elliptical darkening: alpha at the centre, smooth falloff to 0 at the radii."""
    r, g, b = rgb(color)
    stops = 9
    cols, pos = [], []
    for i in range(stops):
        u = i / (stops - 1)
        k = (1 - smooth(u)) * alpha
        cols.append(skia.Color4f(r, g, b, k).toColor())
        pos.append(u)
    sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), 1.0, cols, pos)
    p = skia.Paint(AntiAlias=True)
    p.setShader(sh)
    c.save()
    c.translate(cx, cy)
    c.scale(rx, ry)
    c.drawRect(skia.Rect.MakeLTRB(-1, -1, 1, 1), p)
    c.restore()


def scrim_linear_x(c, x_full, x_zero, alpha, color=INK, y0=0, y1=H):
    """Horizontal scrim: `alpha` from 0 to x_full, smooth fade to 0 at x_zero."""
    r, g, b = rgb(color)
    stops = 9
    cols, pos = [skia.Color4f(r, g, b, alpha).toColor()], [0.0]
    for i in range(stops):
        u = i / (stops - 1)
        cols.append(skia.Color4f(r, g, b, alpha * (1 - smooth(u))).toColor())
        pos.append((x_full + (x_zero - x_full) * u) / x_zero)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(x_zero, 0)], cols, pos)
    p = skia.Paint(AntiAlias=True)
    p.setShader(sh)
    c.drawRect(skia.Rect.MakeLTRB(0, y0, x_zero, y1), p)


# ------------------------------------------------------------------ digit waves (site brand board, neutral)
class DigitWave:
    """The brand board's digit wave: a drifting height field drawn as a Mono Exo digit grid. Neutrals only.
    up=True: glyphs fill below the crest (wave rising from the bottom); False: above it (hanging from the top)."""
    GL = "174308"

    def __init__(self, seed=1.46, base=0.64, amp=0.12, up=True, size=16.0, cw=13.0, ch=18.0,
                 deep=PANEL, crest="#393935", fringe="#393935", max_alpha=1.0, speed=1.0, rect_=(0, 0, W, H)):
        self.seed, self.base, self.amp, self.up = seed, base, amp, up
        self.size, self.cw, self.ch = size, cw, ch
        self.deep, self.crest_c, self.fringe = deep, crest, fringe
        self.max_alpha, self.speed = max_alpha, speed
        self.x0, self.y0, self.w, self.h = rect_
        fc = face("mono", 500)
        self.font = fc.font(size)
        gids = self.font.textToGlyphs(self.GL)
        self.gids = np.array(gids, dtype=np.int32)
        adv = self.font.getWidths(gids)
        self.adv = np.array(adv)
        self.capoff = fc.cap * size / 2
        self.cols = int(math.ceil(self.w / cw))
        self.rows = int(math.ceil(self.h / ch))
        ii, jj = np.meshgrid(np.arange(self.cols), np.arange(self.rows), indexing="ij")
        self.ii, self.jj = ii, jj
        self.n = self._hash(ii, jj, seed)

    @staticmethod
    def _hash(a, b, c):
        s = np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453
        return s - np.floor(s)

    def crest(self, x, t):
        u = x / self.w
        sd = self.seed
        return self.h * (self.base + self.amp * (0.55 * np.sin(u * 6 + t * 0.9 + sd) + 0.3 * np.sin(u * 11.3 - t * 1.25 + sd * 2.1)
                                                 + 0.15 * np.sin(u * 23 + t * 1.9 + sd * 0.7)))

    def draw(self, c, t: float, alpha: float = 1.0, levels: int = 20):
        if alpha <= 0:
            return
        t = t * self.speed
        cw, ch, H_ = self.cw, self.ch, self.h
        xs = (np.arange(self.cols) + 0.5) * cw
        yc = self.crest(xs, t)[:, None]
        y = (self.jj + 0.5) * ch
        dd = (y - yc) if self.up else (yc - y)
        tq = math.floor(t * 7)
        fringe = (dd < 0) & (dd >= -ch * 1.6)
        fr_keep = self._hash(self.ii, self.jj, tq + self.n * 9) <= 0.45
        body = dd >= 0
        k = np.where(body, dd / H_, 0)
        sm = lambda a, b, v: (lambda x: x * x * (3 - 2 * x))(np.clip((v - a) / (b - a), 0, 1))
        # brightness: brightest at the crest, quieter deep down, a slow shimmer
        br_body = (0.6 + 0.4 * sm(0.55, 0.04, k)) * (0.82 + 0.18 * np.sin(xs[:, None] * 0.012 - y * 0.02 + t * 2 + self.seed))
        br_fr = 0.35 * (1 + dd / (ch * 1.6))
        br = np.where(body, br_body, np.where(fringe & fr_keep, br_fr, -1))
        # glyph choice follows brightness with a flicker
        g = np.clip(np.round(np.clip(br, 0, 1) * 5 + (self._hash(self.ii, self.jj, tq + np.floor(self.n * 5)) - 0.5) * 1.4), 0, 5).astype(int)
        # colour: crest colour near the edge, deep colour further down (0..1 = deep..crest)
        heat = np.where(body, sm(0.30, 0.02, k), 1.0)
        vis = br > 0
        if not vis.any():
            return
        lvl = np.clip(np.round(heat * (levels - 1)), 0, levels - 1).astype(int)
        alv = np.clip(np.round(np.clip(br, 0, 1) * 4), 1, 4).astype(int)
        for L in range(levels):
            colr = mix(self.deep, self.crest_c, L / (levels - 1))
            for A in range(1, 5):
                m = vis & (lvl == L) & (alv == A)
                if not m.any():
                    continue
                gi = g[m]
                px = self.x0 + (self.ii[m] + 0.5) * cw - self.adv[gi] / 2
                py = self.y0 + (self.jj[m] + 0.5) * ch + self.capoff
                b = skia.TextBlobBuilder()
                b.allocRunPos(self.font, self.gids[gi].tolist(), [skia.Point(float(a_), float(b_)) for a_, b_ in zip(px, py)])
                blob = b.make()
                if blob is not None:
                    c.drawTextBlob(blob, 0, 0, paint(colr, alpha * self.max_alpha * (0.4 + 0.6 * A / 4)))


# ------------------------------------------------------------------ images
@functools.lru_cache(maxsize=None)
def image(path: str) -> skia.Image:
    return skia.Image.open(path)


def draw_image(c, img: skia.Image, x, y, w, h, alpha=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(clamp(alpha))
    c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)


# ------------------------------------------------------------------ SVG path (absolute M L H V C Q Z only)
def svg_path(d: str) -> skia.Path:
    toks = re.findall(r"[MLHVCQZmlhvcqz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    p = skia.Path()
    i, cmd, cx, cy = 0, None, 0.0, 0.0
    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "Zz":
                p.close(); continue
        if cmd == "M":
            cx, cy = num(), num(); p.moveTo(cx, cy); cmd = "L"
        elif cmd == "L":
            cx, cy = num(), num(); p.lineTo(cx, cy)
        elif cmd == "H":
            cx = num(); p.lineTo(cx, cy)
        elif cmd == "V":
            cy = num(); p.lineTo(cx, cy)
        elif cmd == "C":
            a, b, c_, d_, cx, cy = num(), num(), num(), num(), num(), num(); p.cubicTo(a, b, c_, d_, cx, cy)
        elif cmd == "Q":
            a, b, cx, cy = num(), num(), num(), num(); p.quadTo(a, b, cx, cy)
        else:
            raise ValueError(cmd)
    return p
