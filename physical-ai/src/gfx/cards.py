"""v5 (round 4): the story pass. Twelve full-frame opaque cards, contiguous from beat 0 to 128, in film order
G01 G02 G03 G12 G04 G06 G10 G07 G08 G13 G14 G15 (G05, G09, G11 are gone).

Story: promise (the hook, the flash, the reveal with its four-stage index 01 R&D / 02 Manufacturing / 03 Deployment /
04 Operation), the machine (G12 names Hive / Receiver / Power block before anything uses those words), then one proof
card per stage in index order, each carrying its stage number in the kicker; the recap board, the chat, the tagline,
the close.

Number-card grammar (G04, G06, G07, G08, and G10 without a number): context line (top, one line, with the window) ->
the number with a plain-words label (middle, with its image) -> what it means (bottom, one line over a hairline) ->
hold. Hold rule: a text element of N weighted words stays at least ceil(0.7 N + 1) beats (+1 with a moving window)
before its card ends; long numbers count 3 words, short ones 2.

Each card is `fn(c, f, a, top)`: draw card frame f (0-based) of card `a` on canvas `c`; anything that must sit OVER a
film window goes on `top` (a transparent canvas rendered to <ID>-top.mov). Footage only lives inside the card's film
windows (`a.windows`); the card draws each window's frame/placeholder and the words around it.

Timing: `a.B(k)` = asset-relative float frame of film beat k; `a.land(k)` = start of a rise that lands on beat k.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
import skia

import ds
from ds import (BEAT, BLACK, CARD, DAY, GRAPHITE, H, INK, NIGHT, PANEL, PAPER, W, Giant, box, brackets, clamp, counted,
                draw_run, fill, hline, in_cubic, in_out_cubic, kicker, lerp, out_cubic, out_quint, paint, prog, rect,
                shape, stamp, stamp_size, vline, word_in)

ROOT = Path(__file__).resolve().parents[2]
# media (footage windows, the P3 poster, logo PNGs) is not in this repo: point MEDIA_DIR at your own copy
SRC = Path(os.environ.get("MEDIA_DIR", ROOT / "media"))
HIT = 1.5
L0, R0 = ds.SAFE_X, W - ds.SAFE_X          # 96, 1824
T0, B0 = ds.SAFE_Y, H - ds.SAFE_Y          # 72, 1008

# type scale (phone first: nothing under 26 px, payoff/body >= 44, headlines >= 72, giants 220-360)
TITLE = 84
MONO_S = 26
T_TITLE = -0.04

# the number-card grid: kicker row, one-line context headline, middle band (number | window), payoff row
KICK_Y = 80
HEAD_Y = KICK_Y + 54 + 44          # cap top of the context line
MID_TOP = 312                      # window top (a 0.45 window is 864 x 486 -> bottom 798)
CAP_Y = 824                        # figcaption cap top (under a 0.45 window)
PAY_RULE = 904                     # hairline over the payoff
PAY_BASE = 976                     # payoff baseline
PAY_SIZE = 56


# ====================================================================== film windows
FILMS = {
    "pv-arms": "pv-arms-5e5ca823.mp4", "pv-phys": "pv-phys-d57c3eaf.mp4", "pv-mach": "pv-mach-c26160af.mp4",
    "reel": "reel-1b8904b3.mp4", "frieze": "frieze-v2-rgb-seg-depth-edge.mp4",
    "p3-optics": "p3-optics.mp4", "p3-field": "p3-field.mp4",
    # v5: the MC-36 carrier lowering its frame onto one power block (footage/staging-yard.mp4, 1920x1080 60 fps, 12 s)
    "staging-yard": "staging-yard.mp4",
}


@dataclass
class Win:
    """A film window: footage shows on film beats [b0, b1) at the rect the editor computes from (x, y, scale)."""
    film: str
    b0: float
    b1: float
    left: int
    top: int
    scale: float
    in_s: float = 0.0
    label: str = ""
    fit: str | None = None       # "cover" | "contain"; None = the default (cover; the 32:9 frieze contain)

    @property
    def fit_mode(self) -> str:
        return self.fit or ("contain" if self.film == "frieze" else "cover")

    @property
    def size(self) -> tuple[int, int]:
        w = round(1920 * self.scale)
        h = round((540 if self.film == "frieze" and self.fit_mode == "contain" else 1080) * self.scale)
        return w, h

    @property
    def xy(self) -> tuple[float, float]:
        w, h = self.size
        return (self.left + w / 2) / 1920, (self.top + h / 2) / 1080

    def check(self):
        w, h = self.size
        x, y = self.xy
        for xx, yy in ((x, y), (round(x, 6), round(y, 6))):     # exact, and as written to the manifest
            assert math.floor(xx * 1920 - w / 2 + 0.5) == self.left, (self, xx)
            assert math.floor(yy * 1080 - h / 2 + 0.5) == self.top, (self, yy)
        assert self.film in FILMS, self.film

    @property
    def rect(self) -> tuple[int, int, int, int]:
        w, h = self.size
        return self.left, self.top, w, h

    def manifest(self) -> dict:
        x, y = self.xy
        w, h = self.size
        return {"b0": self.b0, "b1": self.b1, "x": round(x, 6), "y": round(y, 6), "scale": self.scale, "film": self.film,
                "in_s": self.in_s, "fit": self.fit_mode, "rect_px": [self.left, self.top, w, h]}


@dataclass
class Card:
    id: str
    b0: float
    b1: float
    fn: Callable
    windows: list = field(default_factory=list)
    has_top: bool = False
    poster_beat: float | None = None
    kind: str = "opaque"

    @property
    def f0(self) -> int:
        return round(self.b0 * BEAT)

    @property
    def n(self) -> int:
        return round(self.b1 * BEAT) - self.f0

    def B(self, k):
        return k * BEAT - self.f0

    def BF(self, k):
        return round(k * BEAT) - self.f0

    def land(self, k, dur=4.0):
        """Start frame of a word_in rise (duration dur) that is at full opacity exactly on the frame beat k rounds to
        (word_in reaches alpha 1 at 0.364 of its duration), so holds can be checked to the frame."""
        return self.BF(k) - 0.3637 * dur - 0.02

    @property
    def poster_frame(self):
        if self.poster_beat is None:
            return self.n // 2
        return int(clamp(round(self.B(self.poster_beat)), 0, self.n - 1))


def rect_frame(c, f, r, t0: float, dur: float = 7.0, th=NIGHT, fill_col=PANEL, alpha=1.0, label="", border=None):
    """A window placeholder on rect r = (x, y, w, h): a fill opening from the top edge, and a 2 px hairline frame just
    OUTSIDE the rect drawing in clockwise from the top-left corner, from t0; an optional mono corner label."""
    x, y, w, h = r
    t = prog(f, t0, dur)
    if t <= 0 or alpha <= 0:
        return
    e = out_cubic(t)
    fh = h * out_quint(prog(f, t0, dur * 0.8))
    rect(c, x, y, w, fh, fill_col, alpha)
    col = border or th["line2"]
    run = (2 * (w + h) + 8) * e
    X0, Y0, X1, Y1 = x - 2, y - 2, x + w, y + h
    segs = [((X0, Y0), (X1 + 2, Y0), "h"), ((X1, Y0), (X1, Y1 + 2), "v"), ((X1 + 2, Y1), (X0, Y1), "h"), ((X0, Y1 + 2), (X0, Y0), "v")]
    for (sx, sy), (ex, ey), kind in segs:
        L = abs(ex - sx) + abs(ey - sy)
        u = clamp(run / L)
        run -= L
        if u <= 0:
            break
        if kind == "h":
            xa, xb = sx, sx + (ex - sx) * u
            c.drawRect(skia.Rect.MakeLTRB(min(xa, xb), sy, max(xa, xb), sy + 2), paint(col, alpha))
        else:
            ya, yb = sy, sy + (ey - sy) * u
            c.drawRect(skia.Rect.MakeLTRB(sx, min(ya, yb), sx + 2, max(ya, yb)), paint(col, alpha))
    if label:
        r_ = shape("mono", label, MONO_S, 500, ds.T_MONO, upper=True)
        lt = out_cubic(prog(f, t0 + 2, 4))
        draw_run(c, r_, x + 22, y + 22 + r_.cap, paint(th["fg3"], alpha * lt))


def window_frame(c, f, a, win: Win, t0: float, dur: float = 7.0, th=NIGHT, fill_col=PANEL, alpha=1.0, label=None,
                 border=None):
    rect_frame(c, f, win.rect, t0, dur, th, fill_col, alpha, label if label is not None else win.label, border)


def figcaption(c, f, a, x0, x1, y, left: str, right: str | None, t0, th=NIGHT, alpha=1.0, size=MONO_S, rule=False):
    """The site's figcaption: subject (fg) left, what it is part of (fg-3) right, landing from t0; optional hairline."""
    lr = shape("mono", left, size, 500, ds.T_MONO, upper=True)
    word_in(c, lr, x0, y + lr.cap, f, t0, color=th["fg"], rise=20, alpha=alpha)
    if right:
        rr = shape("mono", right, size, 500, ds.T_MONO, upper=True)
        word_in(c, rr, x1 - rr.width, y + rr.cap, f, t0 + 1, color=th["fg3"], rise=20, alpha=alpha)
    if rule:
        lt = out_cubic(prog(f, t0, 8))
        hline(c, x0, x0 + (x1 - x0) * lt, y + lr.cap + 22, th["line2"], alpha)


# ====================================================================== stage: exit whip, push
class Stage:
    """Content layer for a card: fast whip-out in the last `dur` frames (slide + fade over the card's own ground),
    applied to the base and the top canvases alike."""

    def __init__(self, c, top, f, a, dx=-170.0, dy=0.0, dur=3.0, on=True):
        self.cs = [x for x in (c, top) if x is not None]
        t = in_cubic(prog(f, a.n - dur, dur)) if on else 0.0
        self.t, self.dx, self.dy = t, dx, dy

    def __enter__(self):
        for cv in self.cs:
            cv.save()
            if self.t > 0:
                cv.saveLayerAlpha(None, int(round(255 * (1 - self.t))))
                cv.translate(self.dx * self.t, self.dy * self.t)
        return self

    def __exit__(self, *exc):
        for cv in self.cs:
            if self.t > 0:
                cv.restore()
            cv.restore()


class Push:
    """Slow push on a free text group (never on anything registered to a film window; never on G12)."""

    def __init__(self, c, f, a, ax, ay, amount=0.02, settle=0.012):
        self.c = c
        s = 1.0 + amount * (f / max(1, a.n - 1)) + settle * (1 - out_cubic(prog(f, -1, 6)))
        self.s, self.ax, self.ay = s, ax, ay

    def __enter__(self):
        self.c.save()
        self.c.translate(self.ax, self.ay)
        self.c.scale(self.s, self.s)
        self.c.translate(-self.ax, -self.ay)
        return self

    def __exit__(self, *exc):
        self.c.restore()


_WAVES: dict = {}


def bg_wave(c, f, a, key, up=True, base=0.78, amp=0.08, seed=1.46, deep="#1A1918", crest="#353532", speed=0.6, alpha=1.0,
            size=16, cw=12.5, ch=18.0):
    if key not in _WAVES:
        _WAVES[key] = ds.DigitWave(seed=seed, base=base, amp=amp, up=up, size=size, cw=cw, ch=ch, deep=deep, crest=crest,
                                   speed=speed)
    _WAVES[key].draw(c, (a.f0 + f) / ds.FPS, alpha=alpha)


def pulse(a, f, after=None):
    """0..1 kick on every film beat (decays over 5 frames); 0 before frame `after`."""
    if after is not None and f < after:
        return 0.0
    bn = (a.f0 + f) / BEAT
    since = (bn - math.floor(bn + 1e-6)) * BEAT
    return 1 - out_cubic(clamp(since / 5))


def held_brackets(c, f, a, x0, y0, x1, y1, t0, arm=32, color=PAPER, grow=5):
    """Bracket corners that grow from t0 and then kick on every beat they stay up."""
    t = out_cubic(prog(f, t0, grow))
    if t <= 0:
        return
    k = pulse(a, f, after=t0 + grow)
    brackets(c, x0 - 6 * k, y0 - 6 * k, x1 + 6 * k, y1 + 6 * k, arm=arm + 10 * k, t=t, color=color)


def mix_col(a_: str, b_: str, k: float) -> str:
    return ds.mix(a_, b_, k) if k > 0 else a_


# ====================================================================== shared pieces of the number cards
def giant_count(c, f, a, g: Giant, x, base, f0, f1, color, clip_right=W, alpha=1.0, slam=46):
    """A giant number that slams in at f0-1 and counts to its exact final string by f1. Returns right edge or None."""
    if f < f0 - 1:
        return None
    gt = out_quint(prog(f, f0 - 1, 3))
    s = counted(g.final, f, f0, f1) if f1 > f0 else g.final
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x - 60, base - g.cap - 50, clip_right, base + g.size * 0.3))
    right = g.draw(c, x, base + (1 - gt) * slam, s, color=color, alpha=alpha * clamp(gt * 2))
    c.restore()
    return right


def pop_stamp(c, f, t0, x, y, label, th, size=MONO_S, alpha=1.0):
    st = out_quint(prog(f, t0, 4))
    if st <= 0:
        return stamp_size(label, size)
    return stamp(c, x, y + (1 - st) * 12, label, th, alpha=alpha * clamp(st * 2), size=size)


def stage_head(c, f, a, th, num, label, head, beat, color, push=0.012):
    """Kicker (the stage's number and name, exactly as in the G03 index) + the one-line context headline, both landing
    on the card's first beat (already mid-motion on frame 0)."""
    with Push(c, f, a, L0, HEAD_Y, amount=push, settle=0.0):
        kicker(c, L0, KICK_Y, num, label, th, reveal=prog(f, 1, 7), alpha=out_cubic(prog(f, -1, 3)))
        r = shape("sans", head, TITLE, 500, T_TITLE)
        word_in(c, r, L0, HEAD_Y + r.cap, f, a.land(beat), color=color, rise=44)


def payoff(c, f, a, th, text_, beat, color):
    """What it means: one line at the bottom over a full-width hairline."""
    lt = out_cubic(prog(f, a.land(beat) - 1, 9))
    hline(c, L0, L0 + (R0 - L0) * lt, PAY_RULE, th["line2"])
    r = shape("sans", text_, PAY_SIZE, 400, ds.T_BODY)
    assert r.width <= R0 - L0, text_
    word_in(c, r, L0, PAY_BASE, f, a.land(beat, 5), color=color, rise=30, dur=5)
    return r


def label_line(c, f, a, text_, x, base, beat, color, size=46, wght=400):
    r = shape("sans", text_, size, wght, ds.T_BODY)
    word_in(c, r, x, base, f, a.land(beat, 5), color=color, rise=24, dur=5)
    return r


# ====================================================================== nav bar (the site's chrome)
NAV_LINKS = ["ARMS", "DRONES", "PHYSICS", "MACHINES", "MODELS", "STANDS", "FACTORY", "STACK"]
NAV_H = 132
NAV_MID = 80
_WORDMARK = None


def wordmark():
    global _WORDMARK
    if _WORDMARK is None:
        from PIL import Image
        im = Image.open(SRC / "wordmark-white.png").convert("RGBA").convert("RGBa")
        _WORDMARK = skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType,
                                         alphaType=skia.kPremul_AlphaType)
    return _WORDMARK


def nav(c, f, a, t0, alpha=1.0):
    """The site's nav: EXOWATT wordmark | PHYSICAL AI, then the section links. Returns link x-extents by name."""
    th = NIGHT
    lt = out_cubic(prog(f, t0, 7))
    hline(c, 0, W * lt, NAV_H - 2, th["line"], alpha)
    wm = wordmark()
    wh = 26
    ww = wm.width() * wh / wm.height()
    pp = skia.Paint(AntiAlias=True)
    bt = out_cubic(prog(f, t0, 4))
    pp.setAlphaf(alpha * bt)
    c.drawImageRect(wm, skia.Rect.MakeXYWH(L0, NAV_MID - wh / 2 + (1 - bt) * 10, ww, wh),
                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pp)
    x = L0 + ww + 20
    vline(c, x, NAV_MID - 17, NAV_MID - 17 + 34 * bt, th["line2"], alpha)
    pr = shape("mono", "PHYSICAL AI", MONO_S, 500, 0.12)
    word_in(c, pr, x + 22, NAV_MID + pr.cap / 2, f, t0 + 1, color=th["fg2"], rise=16, alpha=alpha)
    runs = [shape("mono", s, MONO_S, 500, ds.T_MONO) for s in NAV_LINKS]
    gap = 34
    total = sum(r.width for r in runs) + gap * (len(runs) - 1)
    xx = R0 - total
    centres = {}
    for i, (s, r) in enumerate(zip(NAV_LINKS, runs)):
        word_in(c, r, xx, NAV_MID + r.cap / 2, f, t0 + 2 + i * 0.8, color=th["fg2"], rise=16, alpha=alpha)
        centres[s] = (xx, xx + r.width)
        xx += r.width + gap
    return centres


def nav_underline(c, centres, pos_from, pos_to, t, alpha=1.0):
    """Active-section underline sliding between two links (t 0..1)."""
    if pos_to is None:
        return
    a0 = centres[pos_from] if pos_from else centres[pos_to]
    a1 = centres[pos_to]
    e = out_cubic(t)
    rect(c, lerp(a0[0], a1[0], e), NAV_H - 4, lerp(a0[1], a1[1], e) - lerp(a0[0], a1[0], e), 3, PAPER, alpha)


# ====================================================================== G01 hook (0-10)
G01_WIN = (1056, 352, 0.4)     # left, top, scale  (768 x 432)
G01_SUBJ = [  # beat, film (None = drawn by the card), in_s, caption, nav link: one subject per hook word
    (1.5, "pv-arms", 7.2, "Materials lab", "ARMS"),        # the arm swinging over the dish
    (3, None, 0.0, "Drones", "DRONES"),                     # v5: no footage, a hairline quadcopter schematic
    (4.5, "pv-phys", 0.3, "GPU pours", "PHYSICS"),         # steel balls pouring
    (6, "reel", 19.4, "Segmentation", "MODELS"),           # the reel's segmentation view
]
G01_END = 9.75
G01_WORDS = [("Robots,", 1.5), ("drones,", 3), ("physics", 4.5), ("and models.", 5.9)]


def quad_schematic(c, f, a, r, t0, hold_until):
    """Top view of a quadcopter in hairlines, centred in rect r: the X frame grows from the body, the four rotor rings
    sweep closed, the body box draws; the props spin while it holds. Nothing is drawn outside [t0, hold_until)."""
    if f < t0 or f >= hold_until:
        return
    x, y, w, h = r
    cx, cy = x + w / 2, y + h / 2 + 4
    arm = 128                    # centre to rotor hub, along each diagonal
    ring = 74
    col, col2 = "#CFCAC3", "#8C877F"
    ta = out_cubic(prog(f, t0, 4))
    tr = out_cubic(prog(f, t0 + 2, 6))
    tb = out_cubic(prog(f, t0 + 1, 4))
    d = arm / math.sqrt(2)
    hubs = [(cx - d, cy - d), (cx + d, cy - d), (cx + d, cy + d), (cx - d, cy + d)]
    pl = paint(col, 1.0, stroke=2.0)
    pl.setStrokeCap(skia.Paint.kRound_Cap)
    for hx, hy in hubs:          # arms (two parallel hairlines each, a frame tube)
        ex, ey = cx + (hx - cx) * ta, cy + (hy - cy) * ta
        nx, ny = -(hy - cy) / arm * 5, (hx - cx) / arm * 5
        c.drawLine(cx + nx, cy + ny, ex + nx, ey + ny, pl)
        c.drawLine(cx - nx, cy - ny, ex - nx, ey - ny, pl)
    if tr > 0:
        spin = (f - t0) * 0.9
        for i, (hx, hy) in enumerate(hubs):
            path = skia.Path()
            start = 225 + 90 * i
            path.addArc(skia.Rect.MakeLTRB(hx - ring, hy - ring, hx + ring, hy + ring), start, 359.9 * tr)
            c.drawPath(path, paint(col, 1.0, stroke=2.0))
            c.drawCircle(hx, hy, 7, paint(col, tr, stroke=2.0))
            # two-blade prop, spinning (alternate directions, as real quads do)
            ang = spin * (1 if i % 2 == 0 else -1) + i * 0.7
            bx, by = math.cos(ang) * (ring - 12), math.sin(ang) * (ring - 12)
            pb = paint(col2, tr, stroke=2.0)
            pb.setStrokeCap(skia.Paint.kRound_Cap)
            c.drawLine(hx - bx, hy - by, hx + bx, hy + by, pb)
    if tb > 0:
        bw_, bh_ = 64 * tb, 88 * tb
        c.drawRoundRect(skia.Rect.MakeLTRB(cx - bw_ / 2, cy - bh_ / 2, cx + bw_ / 2, cy + bh_ / 2), 10, 10,
                        paint(col, 1.0, stroke=2.0))
        c.drawCircle(cx, cy - bh_ / 2 + 14 * tb, 5 * tb, paint(col, 1.0, stroke=2.0))     # the camera, facing forward


def G01(c, f, a, top):
    th = NIGHT
    fill(c, INK)
    bg_wave(c, f, a, "g01", up=True, base=0.91, amp=0.035, seed=0.7, deep="#171614", crest="#2C2B28", alpha=out_cubic(prog(f, 4, 20)))
    with Stage(c, top, f, a):
        centres = nav(c, f, a, -1.0)        # nav draws b0-1
        k = sum(1 for b, *_ in G01_SUBJ if f >= a.land(b))
        if k > 0:
            prev = G01_SUBJ[k - 2][4] if k > 1 else None
            nav_underline(c, centres, prev, G01_SUBJ[k - 1][4], prog(f, a.land(G01_SUBJ[k - 1][0]), 6))
        # kinetic words, huge, left: one per subject
        size = 162
        cap = shape("sans", "H", size, 500).cap
        b1 = 232 + cap
        lh = size * 0.99
        with Push(c, f, a, L0, 560, amount=0.025):
            for i, (ln, bt) in enumerate(G01_WORDS):
                lw = ds.line_words(ln, size=size, track=-0.05)
                for j, (wd, gx, run) in enumerate(lw):
                    st = a.land(bt) + j * 1.5 if len(lw) == 1 else a.land(bt) - (len(lw) - 1 - j)
                    word_in(c, run, L0 + gx, b1 + i * lh, f, st, color=PAPER, rise=60)
        # the window: frame draws on b0.25-1.5, then the subject changes with each word
        wx, wy, ww, wh = G01_RECT
        rect_frame(c, f, G01_RECT, a.B(0.25), dur=a.B(1.5) - a.B(0.25) - 1)
        quad_schematic(c, f, a, G01_RECT, a.BF(3) - 1, a.BF(4.5))
        cap_y = wy + wh + 30
        k2 = sum(1 for b, *_ in G01_SUBJ if f >= a.BF(b))
        if k2 > 0:
            b, film, ins, capt, _ = G01_SUBJ[k2 - 1]
            since = f - a.BF(b)
            sl = out_cubic(clamp((since + 1) / 3))
            r = shape("mono", capt, 30, 500, ds.T_MONO, upper=True)
            draw_run(c, r, wx, cap_y + r.cap + (1 - sl) * 18, paint(PAPER, clamp(0.3 + sl)))
        lt = out_cubic(prog(f, a.B(1.5), 8))
        hline(c, wx, wx + ww * lt, cap_y + 52, th["line2"])
        # b7: corners around the window (they kick on every beat of the hold)
        held_brackets(c, f, a, wx - 20, wy - 20, wx + ww + 20, wy + wh + 20, a.B(7) - 1, arm=34)


G01_RECT = (G01_WIN[0], G01_WIN[1], round(1920 * G01_WIN[2]), round(1080 * G01_WIN[2]))


# ====================================================================== the factory (G10, and the G02 tile)
class Iso:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s
        ax, ay = math.radians(-24), math.radians(34)
        self.ex = (math.cos(ax) * s, math.sin(ax) * s)
        self.ey = (math.cos(ay) * s, math.sin(ay) * s)

    def p(self, X, Y, Z=0.0):
        return (self.ox + X * self.ex[0] + Y * self.ey[0], self.oy + X * self.ex[1] + Y * self.ey[1] - Z * self.s)


def poly(c, pts, fill_color=None, stroke=None, sw=2.0, alpha=1.0):
    path = skia.Path()
    path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    path.close()
    if fill_color:
        c.drawPath(path, paint(fill_color, alpha))
    if stroke:
        pp = paint(stroke, alpha, stroke=sw)
        pp.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawPath(path, pp)


def seg(c, a_, b_, color, w=2.0, alpha=1.0, t=1.0):
    if t <= 0:
        return
    bx, by = a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t
    pp = paint(color, alpha, stroke=w)
    pp.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(a_[0], a_[1], bx, by, pp)


def iso_box(c, iso, X, Y, w, d, h, *, edge=INK, solid=False, alpha=1.0, sw=2.0):
    P = iso.p
    fx = [P(X, Y, 0), P(X, Y + d, 0), P(X, Y + d, h), P(X, Y, h)]
    fy = [P(X, Y + d, 0), P(X + w, Y + d, 0), P(X + w, Y + d, h), P(X, Y + d, h)]
    ft = [P(X, Y, h), P(X, Y + d, h), P(X + w, Y + d, h), P(X + w, Y, h)]
    if solid:
        for fc in (fx, fy, ft):
            poly(c, fc, fill_color=INK, alpha=alpha)
        for fc in (fx, fy, ft):
            poly(c, fc, stroke="#3A3A36", sw=sw * 0.75, alpha=alpha)
        return
    poly(c, fx, fill_color="#F1EDE6", alpha=alpha)
    poly(c, fy, fill_color="#E8E4DB", alpha=alpha)
    poly(c, ft, fill_color=CARD, alpha=alpha)
    for fc in (fx, fy, ft):
        poly(c, fc, stroke=edge, sw=sw, alpha=alpha)


FAC_SLAB = (22, 12)
FAC_ST = {"a": (2.4, 2.0, 1.2), "b": (3.0, 2.2, 1.0), "c": (2.0, 2.0, 1.45), "d": (2.6, 2.4, 1.05), "e": (2.2, 1.8, 0.9),
          "f": (2.8, 2.2, 1.3), "hot": (2.4, 2.4, 1.5)}
FAC_POS0 = {"a": (3.0, 4.5), "c": (8.0, 4.2), "e": (16.5, 4.0), "f": (3.0, 8.6), "b": (8.5, 8.8), "hot": (12.5, 6.0),
            "d": (16.0, 8.6)}
# the line, changed in code: one station moves at a time, in this order (each target was checked against the others)
FAC_ORDER = [("hot", (12.5, 2.8)), ("c", (12.2, 6.2)), ("a", (6.5, 3.2)), ("d", (15.5, 7.2)), ("f", (5.0, 7.0)),
             ("b", (9.5, 9.0))]
FAC_LINKS = [("a", "c"), ("a", "b"), ("b", "hot"), ("c", "hot"), ("c", "e"), ("hot", "d"), ("d", "e"), ("f", "b")]


def fit_iso(x0, y0, x1, y1) -> Iso:
    """The Iso (origin, scale) that fits the factory (slab, racks, stations) centred in the box."""
    u = Iso(0, 0, 1.0)
    SX, SY = FAC_SLAB
    pts = [u.p(X, Y, Z) for X in (0, SX) for Y in (0, SY) for Z in (-0.28, 0)]
    pts += [u.p(X, Y, 3.2) for X in (1.5, 18.5) for Y in (0.7, 1.9)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    s = min((x1 - x0) / bw, (y1 - y0) / bh)
    ox = (x0 + x1) / 2 - s * (min(xs) + max(xs)) / 2
    oy = (y0 + y1) / 2 - s * (min(ys) + max(ys)) / 2
    return Iso(ox, oy, s)


def factory(c, f, a, iso, move_beats, build0, th=DAY):
    """The iso factory: slab + floor grid + two racks + linked stations (one solid ink). Station k of FAC_ORDER moves
    on move_beats[k] (eased over 6 frames from 1 frame before the beat); build0 = frame the drawing starts."""
    k = iso.s / 37.5
    sw, gw = max(1.1, 2.0 * k), max(0.8, 1.5 * k)
    SX, SY = FAC_SLAB
    P = iso.p
    sl = 0.28
    faces = ([P(0, 0, 0), P(0, SY, 0), P(0, SY, -sl), P(0, 0, -sl)],
             [P(0, SY, 0), P(SX, SY, 0), P(SX, SY, -sl), P(0, SY, -sl)],
             [P(0, 0, 0), P(0, SY, 0), P(SX, SY, 0), P(SX, 0, 0)])
    st = out_cubic(prog(f, build0, 4))
    for fc, col in zip(faces, ("#EAE6DE", "#E2DDD4", "#F8F6F1")):
        poly(c, fc, fill_color=col, alpha=st)
    gt = out_cubic(prog(f, build0, 9))
    for i in range(1, SX):
        seg(c, P(i, 0), P(i, SY), "#D6D1C7", gw, t=gt)
    for j in range(1, SY):
        seg(c, P(0, j), P(SX, j), "#D6D1C7", gw, t=gt)
    for fc in faces:
        poly(c, fc, stroke=th["fg2"], sw=sw, alpha=st)
    rt = out_cubic(prog(f, build0 + 1, 9))
    for x0, x1 in ((1.5, 9.5), (10.5, 18.5)):
        y0, y1, zt = 0.7, 1.9, 3.2
        for z in (0.35, 1.3, 2.25, zt):
            for (pa, pb) in (((x0, y1), (x1, y1)), ((x0, y0), (x1, y0)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
                seg(c, P(pa[0], pa[1], z), P(pb[0], pb[1], z), th["fg3"], gw, t=rt)
        for xx in (x0, (x0 + x1) / 2, x1):
            for yy in (y0, y1):
                seg(c, P(xx, yy, 0), P(xx, yy, zt), th["fg3"], gw, t=rt)
    pos, moving = {}, {}
    for key, p0 in FAC_POS0.items():
        cur = p0
        for (sid, p1), beat in zip(FAC_ORDER, move_beats):
            if sid != key:
                continue
            ms = a.B(beat) - 1
            u = in_out_cubic(prog(f, ms, 6))
            if f >= ms:
                moving[key] = ms
            cur = (lerp(cur[0], p1[0], u), lerp(cur[1], p1[1], u))
        pos[key] = cur

    def centre(key):
        w_, d_, _ = FAC_ST[key]
        x, y = pos[key]
        return P(x + w_ / 2, y + d_ / 2, 0)

    for u_, v_ in FAC_LINKS:
        tt = out_cubic(prog(f, build0 + 3, 6))
        src, dst = u_, v_
        last = max(moving.get(u_, -99), moving.get(v_, -99))
        if last > -99:
            if moving.get(u_, -99) == last:
                src, dst = v_, u_
            tt = out_cubic(prog(f, last + 4, 5))
        seg(c, centre(src), centre(dst), th["fg3"], sw, t=tt)
    order = sorted(FAC_ST, key=lambda q: -0.978 * (pos[q][0] + FAC_ST[q][0] / 2) + 1.078 * (pos[q][1] + FAC_ST[q][1] / 2))
    for idx, key in enumerate(order):
        w_, d_, h_ = FAC_ST[key]
        x, y = pos[key]
        gtk = out_quint(prog(f, build0 + 1 + idx * 0.7, 5))
        if gtk <= 0:
            continue
        iso_box(c, iso, x, y, w_, d_, max(0.02, h_ * gtk), solid=(key == "hot"), sw=sw)


# ====================================================================== G02 the flash (10-20)
# Six tiles, 3x2, scale 0.3 (576x324; x margins 48, gaps 48). The skeleton draws on b10, one tile slams in per beat
# b11-16 (footage pops with a paper flash over it on the top layer; its label lands), then the bracket corners hop tile
# to tile, accelerating (b17, 18, 18.5, 19, 19.5, 19.75), into the hard cut to the drop. v5: no drone tile; tile 03 is the
# factory drawn by the card; labels carry no numbers (01-04 now belong to the four stages).
G02_TILES = [  # label, film (None = drawn), in_s, fit
    ("Robot arms", "pv-arms", 0.0, None),      # arm at the furnace, then down to the dish
    ("Physics", "p3-optics", 3.9, None),       # the Hives, then rays onto the lenses; 8 beats from 3.9 s end at 7.35 s
    ("Factory", None, 0.0, None),              # the iso factory, stations hopping on the beats
    ("Machines", "pv-mach", 6.5, None),        # the pile rig
    ("Models", "frieze", 2.5, "cover"),        # the 32:9 strip covers the tile
    ("The twin", "reel", 24.6, None),          # the grid of lab cells
]
G02_COLS = (48, 672, 1296)
G02_ROWS = (139, 563)
G02_TW, G02_TH = 576, 324
G02_HOPS = [17, 18, 18.5, 19, 19.5, 19.75]
G02_LAB = 50          # label baseline below the tile
G02_FAC_MOVES = [14, 15, 16, 17, 18, 19]


def g02_rect(i):
    return G02_COLS[i % 3], G02_ROWS[i // 3], G02_TW, G02_TH


_G02_ISO = None


def _g02_hop(a, f):
    """Bracket state: (rect index from, to, move progress 0..1, landed-at frame of the current target) or None."""
    hops = [a.B(h) for h in G02_HOPS]
    if f < hops[0] - 4:
        return None
    k = sum(1 for h in hops if f >= h) - 1            # last landed hop
    nxt = k + 1
    if nxt < len(hops):
        gap = hops[nxt] - (hops[k] if k >= 0 else hops[0] - 6)
        d = min(4.0, 0.7 * gap)
        if f >= hops[nxt] - d and k >= 0:
            return k, nxt, in_out_cubic(prog(f, hops[nxt] - d, d)), None
    if k < 0:
        return 0, 0, 1.0, None
    return k, k, 1.0, hops[k]


def G02(c, f, a, top):
    global _G02_ISO
    th = NIGHT
    fill(c, INK)
    bg_wave(c, f, a, "g02", up=False, base=0.07, amp=0.03, seed=2.2, deep="#171614", crest="#2C2B28", alpha=1.0)
    rects = [g02_rect(i) for i in range(6)]
    hop = _g02_hop(a, f)
    on = None
    if hop is not None and hop[3] is not None:
        on = hop[1]
    with Stage(c, top, f, a, on=False):       # hard cut into the drop
        for i, ((name, film, *_), (x, y, w, h)) in enumerate(zip(G02_TILES, rects)):
            hit = 11 + i
            # the skeleton: all six frames draw in on b10 (already mid-motion on frame 0), a small hairline cross marks
            # each slot's centre until it fills
            rect_frame(c, f, (x, y, w, h), -2 + i * 1.3, dur=7)
            if f < a.BF(hit):
                ct = out_cubic(prog(f, 1 + i * 1.3, 5))
                if ct > 0:
                    cx, cy = x + w / 2, y + h / 2
                    rect(c, cx - 11 * ct, cy - 1, 22 * ct, 2, th["line2"])
                    rect(c, cx - 1, cy - 11 * ct, 2, 22 * ct, th["line2"])
            if film is None and f >= a.BF(hit):
                # the drawn tile: the factory on paper, stations hopping one per beat
                if _G02_ISO is None:
                    _G02_ISO = fit_iso(x + 34, y + 30, x + w - 34, y + h - 26)
                c.save()
                c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
                rect(c, x, y, w, h, CARD)
                factory(c, f, a, _G02_ISO, G02_FAC_MOVES, a.BF(hit) - 2)
                c.restore()
            # label, centred under the tile: the name only
            mr = shape("mono", name, 28, 500, ds.T_MONO, upper=True)
            lx = x + w / 2 - mr.width / 2
            ly = y + h + G02_LAB
            hl = 0.0
            if on == i:
                hl = out_cubic(prog(f, hop[3] - 1, 2))
            if hl > 0:
                rect(c, lx - 16, ly - mr.cap - 13, mr.width + 32, mr.cap + 26, PAPER, hl)
            word_in(c, mr, lx, ly, f, a.land(hit), color=mix_col(PAPER, INK, hl), rise=22)
            # the slam: a paper flash over the tile on the frame it pops (top layer), decaying over 3 frames
            if top is not None:
                F = a.BF(hit)
                if F <= f < F + 3:
                    rect(top, x, y, w, h, PAPER, 0.9 * (1 - (f - F) / 3) ** 2)
                if on == i and hop[3] is not None:
                    since = f - math.ceil(hop[3])
                    if 0 <= since < 2:
                        rect(top, x, y, w, h, PAPER, 0.35 * (1 - since / 3) ** 2)
        # the bracket corners hop tile to tile (b17 ... b19.75), kicking as they land
        if hop is not None:
            i0, i1, u, landed = hop
            pad = 20
            r0, r1 = rects[i0], rects[i1]
            X0 = lerp(r0[0], r1[0], u) - pad
            Y0 = lerp(r0[1], r1[1], u) - pad
            X1 = lerp(r0[0] + r0[2], r1[0] + r1[2], u) + pad
            Y1 = lerp(r0[1] + r0[3], r1[1] + r1[3], u) + pad
            grow = out_cubic(prog(f, a.B(G02_HOPS[0]) - 4, 4))
            kick = 0.0
            if landed is not None:
                kick = 1 - out_cubic(clamp((f - landed) / 5))
            brackets(top if top is not None else c, X0 - 8 * kick, Y0 - 8 * kick, X1 + 8 * kick, Y1 + 8 * kick,
                     arm=34 + 12 * kick, t=grow, color=PAPER)


# ====================================================================== G03 the reveal (20-30): the promise
# "Physical AI." slams on the drop; under it "In every stage:" and the four-stage index in the site's index type (mono
# numbers, Inter names, hairline rules). The stage cards' kickers reuse exactly these numbers and names.
G03_LEAF = 336
STAGES = [("01", "R&D"), ("02", "Manufacturing"), ("03", "Deployment"), ("04", "Operation")]
G03_HITS = [21.5, 22, 22.5, 23]
G03_RULES = [456 + round(121.5 * k) for k in range(5)]       # 456 ... 942; the window spans the same height
G03_COL1 = 896


def G03(c, f, a, top):
    th_d, th = DAY, NIGHT
    flash = [0.86, 0.36, 0.08][f] if f < 3 else 0.0
    fill(c, INK)
    win = a.windows[0]
    wx, wy, ww, wh = win.rect
    with Stage(c, top, f, a):
        # ---- paper title leaf: maker + mast
        rect(c, 0, 0, W, G03_LEAF, PAPER)
        size = 250
        mast = shape("sans", "Physical AI.", size, 500, -0.072)
        maker = shape("mono", "EXOWATT", 28, 500, 0.16)
        base = 258
        mx = L0 + maker.cap
        rule_x = mx + 14
        mast_x = rule_x + 2 + 34
        sc = lerp(1.07, 1.0, out_cubic(prog(f, 0, 7)))
        with Push(c, f, a, L0, base, amount=0.015, settle=0.0):
            c.save()
            c.translate(L0, base)
            c.scale(sc, sc)
            c.translate(-L0, -base)
            draw_run(c, mast, mast_x, base, paint(INK))
            vline(c, rule_x, base - mast.cap, base, th_d["line2"])
            c.save()
            c.translate(mx, base)
            c.rotate(-90)
            draw_run(c, maker, 0, 0, paint(th_d["fg2"]))
            c.restore()
            c.restore()
        # ---- the promise: "In every stage:" + the index (left), the hero film (right)
        hr = shape("sans", "In every stage:", 52, 400, -0.02)
        word_in(c, hr, L0, G03_RULES[0] - 38, f, a.land(21, 5), color=th["fg2"], rise=30, dur=5)
        for i, ((num, name), hit) in enumerate(zip(STAGES, G03_HITS)):
            ry = G03_RULES[i]
            lt = out_cubic(prog(f, a.land(hit) - 2, 8))
            hline(c, L0, L0 + (G03_COL1 - L0) * lt, ry, th["line2"] if i == 0 else th["line"])
            nr = shape("mono", num, 30, 500, 0.04)
            word_in(c, nr, L0, ry + 78, f, a.land(hit) - 1, color=th["fg3"], rise=24)
            mr = shape("sans", name, 64, 500, -0.035)
            word_in(c, mr, L0 + 100, ry + 80, f, a.land(hit), color=th["fg"], rise=34)
        lt = out_cubic(prog(f, a.land(G03_HITS[-1]), 8))
        hline(c, L0, L0 + (G03_COL1 - L0) * lt, G03_RULES[-1], th["line"])
        window_frame(c, f, a, win, 0, dur=a.B(21) - 1, label="")
        held_brackets(c, f, a, wx - 20, wy - 20, wx + ww + 20, wy + wh + 20, a.B(23.5) - 1, arm=34)
    if flash > 0:
        fill(c, PAPER, flash)


# ====================================================================== G12 the machine (30-38): what we build
# Static: no push-in, no scale change, no flash. The schematic slides in on the downbeat (translation only), the three
# parts are named on b30.5 / 31.25 / 32 (they come back later: the lenses in G06, the power block in G07), then it holds and whips out.
_P3 = None


def p3_image():
    """The P3 unit poster, levelled so its own background becomes paper, with feathered edges."""
    global _P3
    if _P3 is not None:
        return _P3
    from PIL import Image
    im = np.asarray(Image.open(SRC / "poster-unit-efc699db.jpg").convert("RGB")).astype(np.float32)
    bg = np.median(im[:40, :40].reshape(-1, 3), axis=0)
    paper = np.array([0xF4, 0xF1, 0xEB], np.float32)
    out = np.clip(im * (paper / bg), 0, 255)
    h, w = out.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 90.0
    al = np.clip(ex, 0, 1)
    al = al * al * (3 - 2 * al)
    rgba = np.dstack([out * al[..., None], al * 255]).astype(np.uint8)
    _P3 = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return _P3


P3_LABELS = [((292, 420), -300, "HIVE", "lenses over a mirror", 30.5),
             ((540, 488), -190, "RECEIVER", "takes the light in", 31.25),
             ((772, 642), 170, "POWER BLOCK", "stores the heat, makes power", 32)]
G12_K = 490


def G12(c, f, a, top):
    th = DAY
    fill(c, PAPER)
    with Stage(c, top, f, a):
        kicker(c, L0, G12_K, None, "What we build", th, reveal=prog(f, 1, 7), alpha=out_cubic(prog(f, -1, 3)))
        ur = shape("sans", "One P3 unit.", TITLE, 500, T_TITLE)
        word_in(c, ur, L0, G12_K + 54 + 40 + ur.cap, f, a.land(30), color=INK, rise=44)
        it = out_cubic(prog(f, -3, 10))
        if it <= 0:
            return
        img = p3_image()
        iw, ih = 1180, 885
        ix0 = 760 + (1 - it) * 420
        iy0 = 150
        pp = skia.Paint(AntiAlias=True)
        pp.setAlphaf(it)
        c.drawImageRect(img, skia.Rect.MakeXYWH(ix0, iy0, iw, ih), skia.SamplingOptions(skia.CubicResampler.Mitchell()), pp)
        sx = iw / 1280
        for (ax, ay), dy, ttl, cap, beat in P3_LABELS:
            lt = prog(f, a.BF(beat) - 7, 6)
            if lt <= 0:
                continue
            AX, AY = ix0 + ax * sx, iy0 + ay * sx
            e = out_cubic(lt)
            c.drawCircle(AX, AY, 7 * min(1, lt * 3), paint(INK))
            tr = shape("mono", ttl, 30, 500, 0.1)
            cr = shape("sans", cap, 44, 400, -0.012)
            at = out_quint(prog(f, a.BF(beat) - 3, 3))
            LY = AY + dy
            if dy < 0:
                seg(c, (AX, AY), (AX, AY + (LY + 26 - AY) * e), th["fg2"], 2.0)
                draw_run(c, tr, AX - tr.width / 2, LY - 50 + (1 - at) * 10, paint(INK, at))
                draw_run(c, cr, AX - cr.width / 2, LY + 4 + (1 - at) * 10, paint(th["fg2"], at))
            else:
                seg(c, (AX, AY), (AX, AY + (LY - 40 - AY) * e), th["fg2"], 2.0)
                draw_run(c, tr, AX - tr.width / 2, LY + (1 - at) * 10, paint(INK, at))
                draw_run(c, cr, AX - cr.width / 2, LY + 52 + (1 - at) * 10, paint(th["fg2"], at))


# ====================================================================== G04 01 R&D · robot arms (38-50)
# Context b38 (with the window; footage b38.5: the overhead pick at the dish) -> 10/10 b41 (counts to b41.75) with
# its label -> payoff b42.75 (7 words + a moving window need 7 beats) -> hold to 50.
def G04(c, f, a, top):
    th = NIGHT
    fill(c, INK)
    bg_wave(c, f, a, "g04", up=True, base=0.965, amp=0.02, seed=3.3, deep="#171614", crest="#2C2B28", alpha=1.0)
    win = a.windows[0]
    wx, wy, ww, wh = win.rect
    with Stage(c, top, f, a):
        stage_head(c, f, a, th, "01", "R&D \u00b7 Robot arms", "Robot arms, in our lab\u2019s 1:1 twin.", 38, PAPER)
        window_frame(c, f, a, win, -2, dur=a.B(38.5) + 1, th=th, label="")
        g = Giant("10/10", 280)
        lab_gap = 92
        nb = round(wy + wh / 2 + (g.cap - lab_gap) / 2)          # number + label centred on the window
        giant_count(c, f, a, g, L0 - 6, nb, a.BF(41), a.B(41.75), PAPER, clip_right=wx - 24)
        label_line(c, f, a, "sample transfers, on their own", L0, nb + lab_gap, 41, th["fg2"])
        held_brackets(c, f, a, L0 - 26, nb - g.cap - 28, L0 + g.run.width + 18, nb + 30, a.B(41.75) - 1, arm=30)
        payoff(c, f, a, th, "Dish to boat, with real lab fixtures.", 42.75, PAPER)


# ====================================================================== G06 01 R&D · physics (50-62)
# Context b50 (window: one P3 unit, the camera around the Hives, rays onto their lenses from ~b56.3) -> the race, bars
# to scale: "Time to solve" + ray tracer b51 (the bar grows to b52.5), our solver b52.5 (a sliver) with the giant
# 0.631 ms counting to b53.25 -> payoff b53.75 (8 words + a moving window need 8 beats) -> hold to 62.
P3_OPTICS_IN = 2.5       # 11.25 beats from 2.5 s end at 7.36 s (rays from ~5.0 s = b56.3; translucent from ~7.5 s)
G06_LC1 = 896            # the race column's right edge (the 0.45 window starts at 960)


def G06(c, f, a, top):
    """Night, like G04: the two R&D proofs share a ground (stage 01), and the p3-optics render's black stage sits in it."""
    th = NIGHT
    fill(c, INK)
    bg_wave(c, f, a, "g06", up=True, base=0.965, amp=0.02, seed=2.7, deep="#171614", crest="#2C2B28", alpha=1.0)
    win = a.windows[0]
    wx, wy, ww, wh = win.rect
    LC1 = G06_LC1
    FG = th["fg"]
    with Stage(c, top, f, a):
        stage_head(c, f, a, th, "01", "R&D \u00b7 Physics", "How sunlight hits our lenses.", 50, FG)
        window_frame(c, f, a, win, -2, dur=a.B(50.5) + 1, th=th, label="")
        figcaption(c, f, a, wx, wx + ww, CAP_Y, "Hive lenses", "One P3 unit", a.land(50.5) + 2, th=th)
        # the race (left column): header (what is measured), two lanes on one full-width scale
        h0 = a.land(51)
        hr = shape("sans", "Time to solve", 46, 400, ds.T_BODY)
        word_in(c, hr, L0, 350, f, a.land(51, 5) - 1, color=th["fg2"], rise=26, dur=5)
        tg = shape("mono", "TO SCALE", MONO_S, 500, ds.T_MONO)
        word_in(c, tg, LC1 - tg.width, 350, f, h0, color=th["fg3"], rise=18)
        gl = out_cubic(prog(f, h0 - 3, 9))
        hline(c, L0, L0 + (LC1 - L0) * gl, 374, th["line2"])
        lanes = [("Ray tracer", "4.2 hours", 440, 51), ("Our fast solver", None, 556, 52.5)]
        for i, (name, val, base, hit) in enumerate(lanes):
            nr = shape("sans", name, 46, 500, -0.03)
            word_in(c, nr, L0, base, f, a.land(hit), color=FG, rise=30)
            by = base + 24
            rect(c, L0, by, (LC1 - L0) * gl, 26, th["line"])
            if val:
                vr = shape("mono", val, 52, 500, -0.04)
                word_in(c, vr, LC1 - vr.width, base, f, a.land(hit), color=FG, rise=30)
                fr = in_out_cubic(prog(f, a.B(51), a.B(52.5) - a.B(51)))
                rect(c, L0, by, (LC1 - L0) * fr, 26, FG)
            else:
                pt = prog(f, a.B(hit) - 0.5, 2)
                if pt > 0:
                    hp = 26 + 14 * (1 - out_cubic(prog(f, a.B(hit) + 1, 4)))
                    rect(c, L0, by + 13 - hp / 2, 4, hp, FG)
        # our solver's time, as the giant: right under its sliver
        g = Giant("0.631", 220, "ms")
        gb = wy + wh
        giant_count(c, f, a, g, L0 - 6, gb, a.BF(52.5), a.B(53.25), FG, clip_right=LC1 + 40, slam=60)
        held_brackets(c, f, a, L0 - 26, gb - g.cap - 26, L0 + g.width + 22, gb + 26, a.B(53.25) - 1, arm=30)
        payoff(c, f, a, th, "A full sky of sun positions, in milliseconds.", 53.75, FG)


# ====================================================================== G10 02 manufacturing · factory (62-72)
# Context b62 -> payoff b63.75 (9 words need 8 beats) -> the image under it: the stations rearrange one at a time
# (b64, 65, 66, then slower: 68, 70) -> BUILT ON OPENUSD b67 -> hold to 72.
G10_MOVES = [64, 65, 66, 68, 70]
_G10_ISO = None


def G10(c, f, a, top):
    global _G10_ISO
    th = DAY
    fill(c, PAPER)
    if _G10_ISO is None:
        _G10_ISO = fit_iso(L0 + 100, 290, R0 - 100, 878)
    with Stage(c, top, f, a):
        stage_head(c, f, a, th, "02", "Manufacturing \u00b7 Factory", "Our factory, built in code.", 62, INK)
        factory(c, f, a, _G10_ISO, G10_MOVES, -6)
        payoff(c, f, a, th, "We change the line in code, station by station.", 63.75, INK)
        sw, sh = stamp_size("OPENUSD")
        bo = shape("mono", "BUILT ON", MONO_S, 500, ds.T_MONO)
        mid = PAY_BASE - 20
        word_in(c, bo, R0 - sw - 22 - bo.width, mid + bo.cap / 2, f, a.land(67), color=th["fg3"], rise=16)
        pop_stamp(c, f, a.land(67) - 1, R0 - sw, mid - sh / 2, "OPENUSD", th)


# ====================================================================== G07 03 deployment · field machines (72-86)
# Context b72 (window, left: one carrier lowering its frame onto one power block) -> 12,288 b75 (counts to b76.5) with
# its label, and its image: a field of 12,288 tiny squares, one per set-down, filling as the counter runs (one -> many)
# -> payoff b77.75 (8 weighted words + a moving window need 8 beats) -> hold to 86.
# The field: 48 tiles (12 x 4) of 16 x 16 squares = 12,288 squares, one per set-down. Squares 3 px on a 4 px pitch,
# tiles 63 px with a 5 px gutter: 811 x 267 px. On a phone the squares merge into tiles, so the field still reads as
# 48 crisp plots filling in, never as a progress bar.
TILE_N, TILE_COLS, TILE_ROWS, SQ_P, SQ, TILE_GUT = 16, 12, 4, 4, 3, 5
assert TILE_N * TILE_N * TILE_COLS * TILE_ROWS == 12288
TILE_W = TILE_N * SQ_P - (SQ_P - SQ)                     # 63
FIELD_W = TILE_COLS * (TILE_W + TILE_GUT) - TILE_GUT     # 811
FIELD_H = TILE_ROWS * (TILE_W + TILE_GUT) - TILE_GUT     # 267
FIELD_ON, FIELD_OFF = "#CFCAC3", "#33322E"
_FIELD = {}


def _field_layers():
    """(on rgba, off rgba, rank): rank[y, x] = fill order of the square under the pixel (-1 in gaps). Tiles fill column
    by column (top to bottom, left to right, like time running left to right); squares inside a tile row by row."""
    if not _FIELD:
        rank = np.full((FIELD_H, FIELD_W), -1, np.int32)
        k = 0
        for tc in range(TILE_COLS):
            for tr in range(TILE_ROWS):
                x0, y0 = tc * (TILE_W + TILE_GUT), tr * (TILE_W + TILE_GUT)
                for j in range(TILE_N):
                    for i in range(TILE_N):
                        rank[y0 + j * SQ_P:y0 + j * SQ_P + SQ, x0 + i * SQ_P:x0 + i * SQ_P + SQ] = k
                        k += 1
        assert k == 12288
        for key, col in (("on", FIELD_ON), ("off", FIELD_OFF)):
            arr = np.zeros((FIELD_H, FIELD_W, 4), np.uint8)
            r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
            arr[rank >= 0] = (r, g, b, 255)
            _FIELD[key] = arr
        _FIELD["rank"] = rank
    return _FIELD["on"], _FIELD["off"], _FIELD["rank"]


def draw_field(c, x, y, n: int, alpha=1.0):
    """The field with its first n squares (in fill order) lit."""
    on, off, rank = _field_layers()
    lit = (rank < int(clamp(n, 0, 12288)))[..., None]
    img = np.where(lit, on, off)
    sk = skia.Image.fromarray(np.ascontiguousarray(img), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    pp = skia.Paint()
    pp.setAlphaf(clamp(alpha))
    c.drawImage(sk, x, y, skia.SamplingOptions(), pp)


G07_C0, G07_C1 = 75, 76.5


def G07(c, f, a, top):
    th = NIGHT
    fill(c, GRAPHITE)
    bg_wave(c, f, a, "g07", up=True, base=0.965, amp=0.02, seed=4.1, deep="#24231F", crest="#3A3935", alpha=1.0)
    win = a.windows[0]
    wx, wy, ww, wh = win.rect
    FX, FY = R0 - FIELD_W, wy + wh - FIELD_H
    with Stage(c, top, f, a):
        stage_head(c, f, a, th, "03", "Deployment \u00b7 Field machines", "Our carrier sets an 18-ton power block.", 72, PAPER)
        window_frame(c, f, a, win, -2, dur=a.B(72.5) + 1, th=th, label="")
        cap_y = CAP_Y + 14          # both captions sit clear of the field's bracket corners
        figcaption(c, f, a, wx, wx + ww, cap_y, "MC-36 carrier \u00b7 power block", None, a.land(72.5) + 2, th=th)
        # right column: the number with its label beside it, then the field it fills
        g = Giant("12,288", 176)
        gb = wy + round(g.cap)
        c0, c1 = a.BF(G07_C0), a.B(G07_C1)
        right = giant_count(c, f, a, g, FX - 6, gb, c0, c1, PAPER)
        l1, l2 = shape("sans", "practice", 44, 400, ds.T_BODY), shape("sans", "set-downs", 44, 400, ds.T_BODY)
        lx = R0 - max(l1.width, l2.width)
        word_in(c, l1, lx, gb - 54, f, a.land(G07_C0, 5) - 1, color=th["fg2"], rise=24, dur=5)
        word_in(c, l2, lx, gb, f, a.land(G07_C0, 5), color=th["fg2"], rise=24, dur=5)
        ft = out_cubic(prog(f, c0 - 3, 5))
        if ft > 0:
            p = clamp((f - c0) / (c1 - c0))
            n = 12288 if p >= 1 else round(12288 * out_cubic(p))
            draw_field(c, FX, FY + (1 - ft) * 16, n, alpha=ft)
        lg = shape("mono", "1 square = 1 set-down", MONO_S, 500, ds.T_MONO, upper=True)
        word_in(c, lg, FX, cap_y + lg.cap, f, a.land(G07_C0) + 3, color=th["fg3"], rise=20)
        held_brackets(c, f, a, FX - 14, FY - 14, FX + FIELD_W + 14, FY + FIELD_H + 14, c1 - 1, arm=26)
        payoff(c, f, a, th, "In 25 seconds, before the real build.", 77.75, PAPER)


# ====================================================================== G08 04 operation · models (86-100)
# Context b86 -> the image: bars to scale under "Score on the same test" (ours b89, the frontier model b89.5, both grow to
# b90.5) -> ~49x b92.5 with "lower cost" -> hold to 100. No footage.
def G08(c, f, a, top):
    th = NIGHT
    fill(c, INK)
    bg_wave(c, f, a, "g08", up=True, base=0.965, amp=0.02, seed=5.2, deep="#171614", crest="#2C2B28", alpha=1.0)
    with Stage(c, top, f, a):
        stage_head(c, f, a, th, "04", "Operation \u00b7 Models", "Our own model, fine-tuned for the site.", 86, PAPER)
        h0 = a.land(89) - 3
        hr = shape("sans", "Score on the same test", 46, 400, ds.T_BODY)
        word_in(c, hr, L0, 372, f, h0, color=th["fg2"], rise=26, dur=5)
        tg = shape("mono", "TO SCALE", MONO_S, 500, ds.T_MONO)
        word_in(c, tg, R0 - tg.width, 372, f, h0 + 1, color=th["fg3"], rise=18)
        gl = out_cubic(prog(f, h0, 9))
        hline(c, L0, L0 + (R0 - L0) * gl, 398, th["line2"])
        lanes = [("Ours", "0.975", 0.975, PAPER, PAPER, 89, 90.5, 484),
                 ("Frontier model", "0.625", 0.625, "#8C877F", th["fg2"], 89.5, 90.5, 616)]
        for nm, val, frac, col, ncol, b0, b1, base in lanes:
            nr = shape("sans", nm, 52, 500, -0.03)
            word_in(c, nr, L0, base, f, a.land(b0), color=ncol, rise=30)
            by = base + 26
            rect(c, L0, by, (R0 - L0) * gl, 26, "#393935")
            if f >= a.B(b0) - 1:
                lt = prog(f, a.B(b0), a.B(b1) - a.B(b0))
                vt = out_quint(prog(f, a.B(b0) - 1, 3))
                s = val if lt >= 1 else f"{float(val) * out_cubic(lt):.3f}"
                vr = shape("mono", s, 72, 500, -0.055)
                fullw = shape("mono", val, 72, 500, -0.055).width
                draw_run(c, vr, R0 - fullw, base + 2, paint(ncol, clamp(vt * 2)))
                rect(c, L0, by, (R0 - L0) * frac * out_cubic(lt), 26, col)
        lt2 = out_cubic(prog(f, a.land(92.5) - 2, 9))
        hline(c, L0, L0 + (R0 - L0) * lt2, 712, th["line"])
        g = Giant("~49", 250, "\u00d7", unit_scale=0.3)
        gb = 760 + round(g.cap)
        right = giant_count(c, f, a, g, L0 - 8, gb, a.B(92.5), a.B(93.25), PAPER)
        lr = shape("sans", "lower cost", 64, 500, T_TITLE)
        word_in(c, lr, L0 - 8 + g.width + 36, gb, f, a.land(92.5), color=PAPER, rise=36)
        if right is not None:
            held_brackets(c, f, a, L0 - 30, gb - g.cap - 28, L0 + g.run.width + 10, gb + 28, a.B(93.25) - 1, arm=30)


# ====================================================================== G13 DROP 2 (100-112): the recap board, the chat
# (a) b100-106: the four stages again, in the G03 index type, each row with its proof (the same strings as on the stage
#     cards: recognition), the rows stacking in on sixteenths b100-100.75, then it holds with a slow push.
# (b) b106-112: the chat restates the mission: the question (already typed, sent 3 frames in), the answer types
#     b106.25-106.75, holds to 112.
TILE = (L0, T0, R0, B0)
TILE_BG = "#11100E"
BOARD = [("01", "R&D", [("10/10", None, "sample transfers"), ("0.631", "ms", "a full sky of sun")]),
         ("02", "Manufacturing", [("In code", None, "built on OpenUSD")]),
         ("03", "Deployment", [("12,288", None, "power-block set-downs")]),
         ("04", "Operation", [("~49", "\u00d7", "lower model cost")])]
BOARD_HITS = [100, 100.25, 100.5, 100.75]     # DROP 2: the four rows stack in on sixteenths
BOARD_CUT = 106          # the chat tile cuts in 1 frame before b106 so its question holds a full 6 beats
BOARD_ROW0, BOARD_ROW_H = 112, 216
BOARD_X = (148, 248, 760, 1300)      # number, name, first proof, second proof


def tile_shell(c, f, t0, label=None, th=NIGHT):
    """A brand-board tile filling the frame: rounded #11100E panel with a 2 px line."""
    x0, y0, x1, y1 = TILE
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 22, 22), paint(TILE_BG))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 1, y0 + 1, x1 - 1, y1 - 1), 21, 21), paint(th["line"], 1.0, stroke=2.0))
    if label:
        lt = out_cubic(prog(f, t0, 5))
        hline(c, x0 + 44, x0 + 44 + 40 * lt, y0 + 56, th["line2"])
        r = shape("mono", label, 28, 500, 0.16)
        word_in(c, r, x0 + 100, y0 + 56 + r.cap / 2 + 1, f, t0, color=th["fg3"], rise=14)


def _slam(c, f, t0, t1=None):
    """Each tile slams in from 1.035, then a slow 1.2% push while it holds (ambient motion only)."""
    s = lerp(1.035, 1.0, out_cubic(prog(f, t0 - 1, 5)))
    if t1 is not None:
        s += 0.012 * prog(f, t0, t1 - t0)
    c.translate(W / 2, H / 2)
    c.scale(s, s)
    c.translate(-W / 2, -H / 2)


def _board(c, f, a, t0):
    th = NIGHT
    tile_shell(c, f, t0)
    x0, y0, x1, y1 = TILE
    for i, ((num, name, proofs), hit) in enumerate(zip(BOARD, BOARD_HITS)):
        ry = BOARD_ROW0 + i * BOARD_ROW_H
        F = a.B(hit)
        if i > 0:
            lt = out_cubic(prog(f, F - 4, 6))
            hline(c, x0 + 44, x0 + 44 + (x1 - x0 - 88) * lt, ry, th["line"])
        base = ry + 136
        # the whole row is legible on its sixteenth (the numbers are a recap: they slam in at their final value)
        nr = shape("mono", num, 30, 500, 0.04)
        word_in(c, nr, BOARD_X[0], base, f, a.land(hit) - 1, color=th["fg3"], rise=24)
        mr = shape("sans", name, 64, 500, -0.035)
        word_in(c, mr, BOARD_X[1], base, f, a.land(hit), color=th["fg"], rise=34)
        for k, (val, unit, capt) in enumerate(proofs):
            X = BOARD_X[2 + k]
            g = Giant(val, 128, unit, unit_scale=0.42)
            giant_count(c, f, a, g, X - 4, base, a.BF(hit), a.BF(hit), PAPER, slam=34)
            cr = shape("sans", capt, 44, 400, ds.T_BODY)
            word_in(c, cr, X, base + 58, f, a.land(hit, 5), color=th["fg2"], rise=20, dur=5)


def _chat(c, f, a, t0):
    th = NIGHT
    tile_shell(c, f, t0, "CHAT")
    x0, y0, x1, y1 = TILE
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 22, 22), True)
    bg_wave(c, f, a, "g13chat", up=True, base=0.76, amp=0.07, seed=3.1, deep="#1E1D1B", crest="#55534E", alpha=1.0, speed=1.2)
    c.restore()
    bx0, bx1 = 360, 1560
    by1 = 940
    q = "What does the Physical AI team build?"
    ans = "Robots, drones, physics and models."
    QS, AS = 44, 52
    lines = ds.wrap(ans, bx1 - bx0 - 140, "sans", AS, 400, -0.01)
    ah = len(lines) * 66
    ans0, ans1 = a.B(BOARD_CUT + 0.25), a.B(BOARD_CUT + 0.75)
    sent = t0 + 3
    a_on = prog(f, ans0 - 4, 4)
    inner = 104 + (94 + 24) * out_cubic(prog(f, sent, 4)) + (ah + 30) * out_cubic(a_on)
    by0 = by1 - inner - 28
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by0, bx1, by1), 40, 40), paint("#161412", 0.92))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0 + 1, by0 + 1, bx1 - 1, by1 - 1), 39, 39), paint(th["line"], 1, stroke=2))
    iy0, iy1 = by1 - 28 - 96, by1 - 28
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0 + 28, iy0, bx1 - 28, iy1), 28, 28), paint("#050404", 0.7))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0 + 29, iy0 + 1, bx1 - 29, iy1 - 1), 27, 27), paint(th["line"], 1, stroke=2))
    typed = q if f < sent else ""
    if typed:
        r = shape("sans", typed, QS, 400, -0.01)
        draw_run(c, r, bx0 + 60, (iy0 + iy1) / 2 + r.cap / 2, paint(PAPER))
    elif f >= sent:
        r = shape("sans", "Ask about Physical AI", 44, 400, -0.01)
        draw_run(c, r, bx0 + 60, (iy0 + iy1) / 2 + r.cap / 2, paint(th["fg3"]))
    gx = bx1 - 28 - 48
    c.drawCircle(gx, (iy0 + iy1) / 2, 30, paint("#F4F1EB", 0.14 + 0.3 * prog(f, sent - 2, 2) * (1 - prog(f, sent, 2))))
    ap = paint(th["fg2"], 1, stroke=3.2)
    ap.setStrokeCap(skia.Paint.kRound_Cap)
    cy_ = (iy0 + iy1) / 2
    c.drawLine(gx, cy_ + 12, gx, cy_ - 12, ap)
    c.drawLine(gx - 10, cy_ - 2, gx, cy_ - 12, ap)
    c.drawLine(gx + 10, cy_ - 2, gx, cy_ - 12, ap)
    qt = out_cubic(prog(f, sent, 4))
    if qt > 0:
        r = shape("sans", q, QS, 400, -0.01)
        qw = r.width + 60
        qy0 = by0 + 30
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx1 - 30 - qw, qy0 + (1 - qt) * 20, bx1 - 30, qy0 + 84 + (1 - qt) * 20), 36, 36),
                    paint("#F4F1EB", 0.09 * qt))
        draw_run(c, r, bx1 - 30 - qw + 30, qy0 + 42 + r.cap / 2 + (1 - qt) * 20, paint(PAPER, qt))
    if a_on > 0:
        ay0 = by0 + 30 + 84 + 30
        mark_draw(c, bx0 + 40, ay0 + 6, 44, PAPER, alpha=clamp((a_on - 0.6) / 0.4))
        words_total = sum(len(l.split(" ")) for l in lines)
        nshow = int(words_total * clamp((f - ans0 + 1) / (ans1 - ans0)))
        k = 0
        for i, ln in enumerate(lines):
            ws = ln.split(" ")
            vis = max(0, min(len(ws), nshow - k))
            k += len(ws)
            if vis:
                r = shape("sans", " ".join(ws[:vis]), AS, 400, -0.01)
                draw_run(c, r, bx0 + 112, ay0 + 44 + i * 66, paint(PAPER))


def mark_draw(c, x, y, size, color, alpha=1.0, sweep=1.0):
    """The Exowatt ring mark (neutral, the site's own geometry) at top-left (x, y), `size` px tall; sweep 0..1 reveals it
    with a rotating wedge."""
    from mark_d import MARK_D
    p = ds.svg_path(MARK_D)
    s = size / 24.0
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.translate(-128, -32)
    if sweep < 1:
        wedge = skia.Path()
        cx, cy = 140.05, 44.0
        wedge.moveTo(cx, cy)
        wedge.arcTo(skia.Rect.MakeLTRB(cx - 20, cy - 20, cx + 20, cy + 20), 135, 360 * clamp(sweep), False)
        wedge.close()
        c.clipPath(wedge, skia.ClipOp.kIntersect, True)
    c.drawPath(p, paint(color, alpha))
    c.restore()


def G13(c, f, a, top):
    fill(c, BLACK)
    cut = a.BF(BOARD_CUT) - 1
    if f < cut:
        t0, t1, tile = a.BF(100), cut, _board
    else:
        t0, t1, tile = cut, a.n, _chat
    c.save()
    _slam(c, f, t0, t1)
    tile(c, f, a, t0)
    c.restore()


# ====================================================================== G14 the tagline over digit waves (112-116)
def G14(c, f, a, top):
    th = NIGHT
    fill(c, GRAPHITE)
    with Stage(c, top, f, a, dx=0, dy=-140):
        bg_wave(c, f, a, "g14", up=True, base=0.70, amp=0.10, seed=1.46, deep="#2A2926", crest="#8C877F",
                size=17, cw=13.0, ch=19.0, speed=0.9)
        size = 124
        capH = shape("sans", "H", size, 500).cap
        b1 = 150 + capH + 46
        b2 = b1 + size
        with Push(c, f, a, L0, b1, amount=0.025):
            # a 4-beat card: every word is up within its first 5 frames (already mid-motion on frame 0)
            for i, ln in enumerate(("Rehearsed in", "Isaac Sim first.")):
                lw = ds.line_words(ln, size=size, track=-0.045)
                for j, (wd, gx, run) in enumerate(lw):
                    word_in(c, run, 160 + gx, (b1, b2)[i], f, -4 + i * 0.6 + j * 0.4, color=th["fg"], rise=54)


# ====================================================================== G15 close + end card (116-128)
_ICON = None


def icon_image(px: int):
    global _ICON
    if _ICON is not None and _ICON[0] == px:
        return _ICON[1]
    from PIL import Image
    im = Image.open(SRC / "brand" / "icon-color.png").convert("RGBA").convert("RGBa").resize((px, px), Image.LANCZOS)
    img = skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType,
                               alphaType=skia.kPremul_AlphaType)
    _ICON = (px, img)
    return img


END_CX, END_CY, END_SQ = 960, 392, 300
G15_SIZE = 176
G15_LINES = [[("Physical", 116), ("AI,", 116.25)], [("in", 116.5), ("every", 116.625), ("stage.", 116.75)]]
G15_CUT = 122.5          # the line holds b117-122, whips out; the icon resolves on b122.5
ICON_FULL = 272          # png px; its visible rings are ~82.8% of that
ICON_RING = ICON_FULL * 0.828


def G15(c, f, a, top):
    th_d, th = DAY, NIGHT
    cut = a.BF(G15_CUT)
    if f < cut:
        fill(c, PAPER)
        # the line holds, then whips out left (3 frames) while the mark flies (4 frames) to the end-card spot
        fly = in_out_cubic(prog(f, cut - 4, 4))
        al = 1 - in_cubic(prog(f, cut - 5, 3))
        c.save()
        c.saveLayerAlpha(None, int(255 * clamp(al)))
        c.translate(-160 * (1 - al), 0)
        size = G15_SIZE
        cap = shape("sans", "H", size, 500).cap
        b1 = 540 + (cap - size) / 2
        with Push(c, f, a, L0, 540, amount=0.02):
            for li, words in enumerate(G15_LINES):
                lw = ds.line_words(" ".join(w_ for w_, _ in words), size=size, track=-0.05)
                for (wd, gx, run), (_, hit) in zip(lw, words):
                    word_in(c, run, L0 + gx, b1 + li * size * 1.0, f, a.land(hit), color=INK, rise=64)
        vline(c, 1300, 150, 150 + 780 * out_cubic(prog(f, 0, 10)), th_d["line2"],
              alpha=1 - in_cubic(prog(f, cut - 7, 3)))
        c.restore()
        msz0, mx0, my0 = 440, 1340 + 20, 540 - 220
        msz1 = ICON_RING
        mx1, my1 = END_CX - msz1 * 24.091 / 24 / 2, END_CY - msz1 / 2
        msz = lerp(msz0, msz1, fly)
        mx, my = lerp(mx0, mx1, fly), lerp(my0, my1, fly)
        mark_draw(c, mx, my, msz, "#373932", sweep=out_cubic(prog(f, 0, a.B(117.5))))
        return
    fill(c, BLACK)
    with Push(c, f, a, W / 2, 540, amount=0.02, settle=0.0):
        x0, y0 = END_CX - END_SQ / 2, END_CY - END_SQ / 2
        held_brackets(c, f, a, x0, y0, x0 + END_SQ, y0 + END_SQ, cut - 1, arm=36, grow=6)
        it = out_cubic(prog(f, cut - 1, 6))
        img = icon_image(ICON_FULL * 2)
        s = lerp(0.92, 1.0, it)
        d = ICON_FULL * s
        pp = skia.Paint(AntiAlias=True)
        pp.setAlphaf(clamp(0.35 + it))
        c.drawImageRect(img, skia.Rect.MakeXYWH(END_CX - d / 2, END_CY - d / 2, d, d),
                        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pp)
        t1 = shape("sans", "Exowatt Physical AI", 84, 500, T_TITLE)
        word_in(c, t1, END_CX - t1.width / 2, END_CY + END_SQ / 2 + 140, f, a.land(123), color=PAPER, rise=44)
        t2 = shape("mono", "exowatt.com", 32, 500, 0.04)
        word_in(c, t2, END_CX - t2.width / 2, END_CY + END_SQ / 2 + 140 + 84, f, a.land(123.5), color=th["fg3"], rise=22)


# ====================================================================== registry (film order, contiguous 0-128; v5 beats)
def _g01_windows():
    out = []
    for i, (b, film, ins, _, _) in enumerate(G01_SUBJ):
        if film is None:
            continue
        b1 = G01_SUBJ[i + 1][0] if i + 1 < len(G01_SUBJ) else G01_END
        out.append(Win(film, b, b1, *G01_WIN, ins))
    return out


CARDS = [
    Card("G01", 0, 10, G01, _g01_windows(), poster_beat=9.3),
    Card("G02", 10, 20, G02, [Win(film, 11 + i, 20, *g02_rect(i)[:2], 0.3, ins, fit=fit)
                              for i, (_, film, ins, fit) in enumerate(G02_TILES) if film], has_top=True, poster_beat=19.6),
    Card("G03", 20, 30, G03, [Win("reel", 21, 29.75, 960, G03_RULES[0], 0.45, 0.0)], poster_beat=28.0),
    Card("G12", 30, 38, G12, [], poster_beat=36.0),
    Card("G04", 38, 50, G04, [Win("pv-arms", 38.5, 49.75, 960, MID_TOP, 0.45, 3.1)], poster_beat=47.0),
    Card("G06", 50, 62, G06, [Win("p3-optics", 50.5, 61.75, 960, MID_TOP, 0.45, P3_OPTICS_IN)], poster_beat=58.5),
    Card("G10", 62, 72, G10, [], poster_beat=70.0),
    Card("G07", 72, 86, G07, [Win("staging-yard", 72.5, 85.75, L0, MID_TOP, 0.45, 2.5)], poster_beat=82.0),
    Card("G08", 86, 100, G08, [], poster_beat=97.0),
    Card("G13", 100, 112, G13, [], poster_beat=105.0),
    Card("G14", 112, 116, G14, [], poster_beat=115.0),
    Card("G15", 116, 128, G15, [], poster_beat=126),
]
for _c in CARDS:
    for _w in _c.windows:
        _w.check()
assert all(a_.b1 == b_.b0 for a_, b_ in zip(CARDS, CARDS[1:])) and CARDS[0].b0 == 0 and CARDS[-1].b1 == 128
BY_ID = {x.id: x for x in CARDS}
