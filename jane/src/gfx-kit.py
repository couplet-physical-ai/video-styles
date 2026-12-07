# Drawing kit for the Jane pitch cards (Skia, 1920x1080, 30 fps).
# Needs `plan` constants: BEAT = 60/128 s, F(k) = film frame of beat k, W/H = 1920/1080,
# L0/R0/CW = left edge, right edge and width of the content column. Fonts: Commit Mono (OFL).
"""Drawing kit for the eras film: copied from the d4 film's cards.py (muscle-memory/tools/gfx/cards.py), the
Physical AI v5 grammar in Jane's look (Ansible dark, Commit Mono, neutral hairlines, no colored borders)."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import skia

from plan import BEAT, CW, F, H, L0, R0, W

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

BG = "#0E0E0E"
RAISED = "#151516"
RULE = "#1F1F1F"
EDGE = "#2E2E30"
INK = "#F2F2F0"
INK2 = "#A3A3A3"
INK3 = "#8A8A8A"
INK4 = "#6A6A6A"
GREEN = "#9CC3A6"
RED = "#E3858C"

# type scale (phone first: 4:5 at 1080 wide plays ~390 pt wide, so 24 px is the floor)
HEAD = 60           # context headline (2 lines max)
HEAD_PITCH = 74
HEAD_Y = (214, 288)
MEAN = 44           # meaning line
MEAN_RULE = 1160
MEAN_Y = 1226
LABEL = 24          # mono caps labels
RAIL_Y = 108        # rail baseline
RAIL_RULE = 128


# ------------------------------------------------------------------------------------------------ basics
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def paint(color, alpha=1.0):
    r, g, b = rgb(color)
    p = skia.Paint(AntiAlias=True)
    p.setColor4f(skia.Color4f(r, g, b, max(0.0, min(1.0, alpha))))
    return p


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def out_quint(t):
    t = clamp(t)
    return 1 - (1 - t) ** 5


def out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


@lru_cache(None)
def typeface(w):
    return skia.Typeface.MakeFromFile(str(FONTS / f"CommitMono-{w}.ttf"))


@lru_cache(None)
def font(size, w=400):
    f = skia.Font(typeface(w), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    f.setLinearMetrics(True)
    return f


def tw(s, size, track=0.0):
    """Width of a Commit Mono string (every glyph advances 0.6 em) plus tracking in em."""
    n = len(s)
    return n * 0.6 * size + max(0, n - 1) * track * size


PERIOD = 0.34       # em: the cell of a '.' inside a giant number (Commit Mono's own cell is 0.6)


def nw(s, size):
    """Width of a giant number with tight periods."""
    return sum(PERIOD if ch == "." else 0.6 for ch in s) * size


def draw_num(c, s, x, y, size, color=INK, alpha=1.0, w=700, anchor="l"):
    width = nw(s, size)
    if anchor == "c":
        x -= width / 2
    elif anchor == "r":
        x -= width
    if alpha > 0:
        for ch in s:
            cell = (PERIOD if ch == "." else 0.6) * size
            c.drawString(ch, x + (cell - 0.6 * size) / 2, y, font(size, w), paint(color, alpha))
            x += cell
    return width


def draw(c, s, x, y, size, color=INK, alpha=1.0, w=400, track=0.0, anchor="l", num=False):
    """One line, baseline y. anchor l / c / r. num=True: a giant number with tight periods."""
    if num:
        return draw_num(c, s, x, y, size, color, alpha, w, anchor)
    width = tw(s, size, track)
    if anchor == "c":
        x -= width / 2
    elif anchor == "r":
        x -= width
    if alpha <= 0:
        return width
    if track == 0:
        c.drawString(s, x, y, font(size, w), paint(color, alpha))
    else:
        adv = 0.6 * size + track * size
        for i, ch in enumerate(s):
            c.drawString(ch, x + i * adv, y, font(size, w), paint(color, alpha))
    return width


def rect(c, x, y, w, h, color, alpha=1.0):
    if w > 0 and h > 0 and alpha > 0:
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(color, alpha))


def hline(c, x0, x1, y, color=EDGE, alpha=1.0, th=2):
    rect(c, x0, y, x1 - x0, th, color, alpha)


# ------------------------------------------------------------------------------------------------ motion
class T:
    """Card-relative timing helpers."""

    def __init__(self, card):
        self.card = card
        self.f0 = card.f0
        self.n = card.n

    def B(self, k):
        """Card-relative frame where film beat k starts (integer, as the film's cuts are)."""
        return F(k) - self.f0


RISE_LEAD = 4       # frames before the beat a word starts rising: it is fully opaque on the beat
RISE_DUR = 7


def land(c, s, x, y, size, f, at_frame, color=INK, w=400, track=0.0, anchor="l", rise=None, alpha=1.0, num=False):
    """A line that rises into its own line box and is fully opaque exactly on at_frame; nothing before.
    Frame 0 of the film needs no rise (at_frame <= 0 draws it landed)."""
    if at_frame <= 0:
        return draw(c, s, x, y, size, color, alpha, w, track, anchor, num)
    t0 = at_frame - RISE_LEAD
    if f < t0:
        return 0
    a = clamp((f - t0) / RISE_LEAD)
    e = out_quint((f - t0) / RISE_DUR)
    dy = (1 - e) * (rise if rise is not None else size * 0.42)
    width = nw(s, size) if num else tw(s, size, track)
    x0 = x - (width / 2 if anchor == "c" else width if anchor == "r" else 0)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0 - size, y - size * 1.0, x0 + width + size, y + size * 0.28))
    draw(c, s, x, y + dy, size, color, a * alpha, w, track, anchor, num)
    c.restore()
    return width


def grow(f, at_frame, dur=8):
    """0..1 growth of a bar from at_frame over dur frames (ease-out cubic)."""
    return out_cubic((f - at_frame) / dur) if f >= at_frame else 0.0


# ------------------------------------------------------------------------------------------------ components
def window_mat(c, f, win, card_f0, gap=6):
    """Neutral hairline mat around a window from the frame its footage appears (the footage itself is OCL's)."""
    if f < win.f0 - card_f0 or f >= win.f0 + win.n - card_f0:
        return
    x, y, w, h = win.rect
    rect(c, x, y, w, h, RAISED)                      # under the footage (never visible once it plays)
    x0, y0, x1, y1 = x - gap, y - gap, x + w + gap, y + h + gap
    hline(c, x0, x1, y0 - 2)
    hline(c, x0, x1, y1)
    rect(c, x0 - 2, y0 - 2, 2, y1 - y0 + 4, EDGE)
    rect(c, x1, y0 - 2, 2, y1 - y0 + 4, EDGE)


RAIL = ("REFLEXES", "AGENT", "DREAMING")


def rail(c, f, lit, at_frame=None):
    """The persistent three-part rail: lit item(s) in ink with a square glyph, the rest dim. Lands at at_frame (or is
    already up when None)."""
    x = L0
    for name in RAIL:
        on = name in lit
        col = INK if on else INK4
        if on:
            if at_frame is None or f >= at_frame - RISE_LEAD:
                a = 1.0 if at_frame is None else clamp((f - (at_frame - RISE_LEAD)) / RISE_LEAD)
                rect(c, x, RAIL_Y - 13, 10, 10, INK, a)
        tx = x + 22
        if at_frame is None:
            draw(c, name, tx, RAIL_Y, LABEL, col, track=0.12)
        else:
            land(c, name, tx, RAIL_Y, LABEL, f, at_frame, col, track=0.12)
        x = tx + tw(name, LABEL, 0.12) + 46
    if at_frame is None:
        hline(c, L0, R0, RAIL_RULE, EDGE)
    else:
        e = grow(f, at_frame - 2, 8)
        hline(c, L0, L0 + CW * e, RAIL_RULE, EDGE)


def kicker(c, f, s, at_frame):
    land(c, s, L0, RAIL_Y, LABEL, f, at_frame, INK3, track=0.12)
    e = grow(f, at_frame - 2, 8)
    hline(c, L0, L0 + CW * e, RAIL_RULE, EDGE)


def headline(c, f, lines, at_frame, color=INK):
    for i, s in enumerate(lines):
        land(c, s, L0, HEAD_Y[i], HEAD, f, at_frame + 2 * i, color)


def meaning(c, f, s, at_frame):
    e = grow(f, at_frame - 3, 8)
    hline(c, L0, L0 + CW * e, MEAN_RULE, EDGE)
    land(c, s, L0, MEAN_Y, MEAN, f, at_frame, INK)


# ------------------------------------------------------------------------------------------------ logos
def _svg_paths(file):
    s = (FONTS / file).read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    ds = re.findall(r'\sd="([^"]+)"', s)
    paths = []
    for d in ds:
        p = skia.Path()
        ok = skia.ParsePath.FromSVGString(d, p) if hasattr(skia, "ParsePath") else None
        if ok is False or (ok is None and p.isEmpty()):
            p = _parse_d(d)
        p.setFillType(skia.PathFillType.kEvenOdd)
        paths.append(p)
    return vb, paths


def _parse_d(d):
    """Minimal SVG path parser for the logo kit (M L H V Q C Z, absolute and relative)."""
    toks = re.findall(r"[MLHVQCZmlhvqcz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    p = skia.Path()
    i, cmd, cx, cy, sx, sy = 0, None, 0.0, 0.0, 0.0, 0.0

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v
    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                p.close()
                cx, cy = sx, sy
                continue
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = (cx, cy) if rel else (0.0, 0.0)
        if C == "M":
            cx, cy = ox + num(), oy + num()
            p.moveTo(cx, cy)
            sx, sy = cx, cy
            cmd = "l" if rel else "L"
        elif C == "L":
            cx, cy = ox + num(), oy + num()
            p.lineTo(cx, cy)
        elif C == "H":
            cx = ox + num()
            p.lineTo(cx, cy)
        elif C == "V":
            cy = oy + num()
            p.lineTo(cx, cy)
        elif C == "Q":
            x1, y1, x, y = ox + num(), oy + num(), ox + num(), oy + num()
            p.quadTo(x1, y1, x, y)
            cx, cy = x, y
        elif C == "C":
            x1, y1, x2, y2, x, y = (ox + num(), oy + num(), ox + num(), oy + num(), ox + num(), oy + num())
            p.cubicTo(x1, y1, x2, y2, x, y)
            cx, cy = x, y
        else:
            raise ValueError(cmd)
    return p


@lru_cache(None)
def logo():
    return _svg_paths("jane-logo-dark.svg")


def draw_logo(c, cx, cy, width, alpha=1.0, scale=1.0, color=INK):
    (vx, vy, vw, vh), paths = logo()
    s = width / vw * scale
    c.save()
    c.translate(cx - vw * s / 2, cy - vh * s / 2)
    c.scale(s, s)
    for p in paths:
        c.drawPath(p, paint(color, alpha))
    c.restore()


@lru_cache(None)
def exo_logo():
    data = skia.Data.MakeFromFileName(str(FONTS / "exowatt-white.png"))
    return skia.Image.MakeFromEncoded(data)


def draw_exo(c, cx, cy, width, alpha=1.0):
    im = exo_logo()
    bx0, by0, bx1, by1 = 290, 293, 3876, 1154       # opaque bbox of the PNG
    s = width / (bx1 - bx0)
    h = (by1 - by0) * s
    src = skia.Rect.MakeLTRB(bx0, by0, bx1, by1)
    dst = skia.Rect.MakeXYWH(cx - width / 2, cy - h / 2, width, h)
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(alpha)
    c.drawImageRect(im, src, dst, skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)


