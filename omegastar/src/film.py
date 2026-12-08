"""film.py: OmegaStar v5 full film plates (opus). skia + the OCL-trailer kit; cards are true perspective planes.

  python film.py still <shot> <local_frame> <out.png>
  python film.py plate <shot> [...]      -> ../plates/<shot>.mp4 (60 fps, 30 f handles, CRF 12, BT.709)
  python film.py list

Grid: Rainy Day 120 BPM at 60 fps, beat 30 f. Drop f240, lift f2400, stop/hit f2880, end f3024.
"""
import os, sys, math, subprocess, functools
import numpy as np
import skia
from look import (UI, mono, ui_text, mono_text, rrect, mix, desk, HANDLE)
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'plates')
SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())


# ================================================================== slides (OCL grammar)
class Slide:
    def __init__(self, text, used, size=150):
        self.used = used
        fs = font_spec(size, 680)
        w = text_width(text, fs)
        if w > 1640:
            size = size * 1640 / w
            fs = font_spec(size, 680)
        cap = cap_height(size, 680)
        self.block = Block(text, fs, (W / 2, 532 + cap / 2), 'center', valign='baseline')
        self.m = dict(LOOK['motion'], exit_frames=6, exit_stagger=0, stagger=2)
        self.t0, self.ex = -3, used - 6

    def draw(self, c, f):
        c.clear(hexc('#060708'))
        c.save(); push(c, f, self.t0, self.used, 0.02, W / 2, 532)
        draw_block_kinetic(c, self.block, f, self.m, self.t0, self.ex)
        c.restore()

    def fast(self, f):
        return -4 <= f <= 2 * self.block.n_words + 10 or f >= self.ex - 1


# ================================================================== 3D: pinhole camera + planar cards
D0 = 2000.0


class Cam:
    def __init__(self, x=960, y=540, dist=D0, yaw=0.0, pitch=0.0):
        self.x, self.y, self.d, self.yaw, self.pitch = x, y, dist, math.radians(yaw), math.radians(pitch)

    def proj(self, X, Y, Z):
        x, y, z = X - self.x, Y - self.y, Z
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        x, z = x * cy - z * sy, x * sy + z * cy
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        y, z = y * cp + z * sp, -y * sp + z * cp
        s = D0 / max(z + self.d, 1.0)
        return 960 + x * s, 540 + y * s, s


class Card:
    """A floating app card. Local coords 0..w x 0..h; placed at centre (X, Y, Z) with yaw/pitch (deg)."""
    def __init__(self, app, dot, rows, w=840, X=0, Y=0, Z=0, yaw=0.0, pitch=0.0):
        self.app, self.dot, self.rows, self.w = app, dot, rows, w
        self.h = 92 + len(rows) * 78 + 22
        self.X, self.Y, self.Z, self.yaw, self.pitch = X, Y, Z, yaw, pitch
        self.alpha = 1.0
        self.band = [0.0] * len(rows)       # quiet row highlight 0..1
        self.band_tone = ['neutral'] * len(rows)
        self.vis = [1.0] * len(rows)        # value visibility (for the Quality card filling in)
        self.title_alt, self.title_mix = None, 0.0

    def world(self, u, v):
        x, y = u - self.w / 2, v - self.h / 2
        a, b = math.radians(self.yaw), math.radians(self.pitch)
        x, z = x * math.cos(a), x * math.sin(a)
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
        return self.X + x, self.Y + y, self.Z + z

    def screen(self, cam, u, v):
        return cam.proj(*self.world(u, v))

    def matrix(self, cam):
        src = [skia.Point(0, 0), skia.Point(self.w, 0), skia.Point(self.w, self.h), skia.Point(0, self.h)]
        dst = [skia.Point(*self.screen(cam, u, v)[:2]) for u, v in ((0, 0), (self.w, 0), (self.w, self.h), (0, self.h))]
        m = skia.Matrix(); m.setPolyToPoly(src, dst)
        return m

    def row_y(self, i):
        return 92 + i * 78

    # anchors (local) for lines: right end of the value box / left end of the row
    def a_right(self, i):
        return self.w, self.row_y(i) + 29          # the card's right edge

    def a_left(self, i):
        return 0, self.row_y(i) + 29               # the card's left edge, 26 px before the label

    def draw(self, c, cam):
        if self.alpha <= 0.003:
            return
        c.save()
        c.concat(self.matrix(cam))
        if self.alpha < 1:
            c.saveLayerAlpha(None, int(255 * self.alpha))
        w, h = self.w, self.h
        # soft shadow (two layers) + card
        for off, blur, a in ((26, 34, 0.16), (4, 6, 0.08)):
            p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#0E1014', a))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(8, off, w - 16, h), 18, 18), p)
        rrect(c, 0, 0, w, h, 18, fill='card')
        rrect(c, 0.5, 0.5, w - 1, h - 1, 18, stroke='line', sw=1.0)
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(self.dot))
        c.drawRoundRect(skia.Rect.MakeXYWH(26, 26, 30, 30), 8, 8, p)
        if self.title_alt and self.title_mix > 0:
            m = self.title_mix                      # old name out, then the new one rises in (never both)
            if m < 0.5:
                ui_text(c, self.app, 70, 52, 30, 650, 'ink', alpha=1 - in_quad(m * 2))
            else:
                e = out_cubic(m * 2 - 1)
                ui_text(c, self.title_alt, 70, 52 + (1 - e) * 10, 30, 650, 'ink', alpha=e)
        else:
            ui_text(c, self.app, 70, 52, 30, 650, 'ink')
        lp = skia.Paint(); lp.setColor4f(hexc(UI['line'])); c.drawRect(skia.Rect.MakeXYWH(0, 80, w, 1.0), lp)
        for i, (lab, val) in enumerate(self.rows):
            y = self.row_y(i)
            b = self.band[i]
            if b > 0.002:
                tone = {'neutral': '#E9EEF6', 'green': '#E4F4EA'}[self.band_tone[i]]
                rrect(c, 12, y - 8, w - 24, 74, 12, fill=tone, alpha=b)
            ui_text(c, lab, 26, y + 38, 26, 520 + 40 * round(b * 3), mix(UI['muted'], UI['ink'], b))
            bx, bw, bh = 26 + 176, w - 26 - 176 - 24, 58
            rrect(c, bx, y, bw, bh, 10, fill='#FFFFFF')
            rrect(c, bx + 0.5, y + 0.5, bw - 1, bh - 1, 10, stroke=UI['line2'], sw=1.0)
            if self.vis[i] > 0.002:
                mono_text(c, val, bx + 18, y + 39, 29, 'ink', self.vis[i])
        if self.alpha < 1:
            c.restore()
        c.restore()


def line_between(c, cam, ca, i, cb, j, prog, tone, alpha=1.0, mark=0.0, width=2.6):
    """Thin line from card a's row i (right) to card b's row j (left), drawn to `prog`. mark 0..1 pops the join mark."""
    if prog <= 0 or alpha <= 0.003:
        return
    x0, y0, s0 = ca.screen(cam, *ca.a_right(i))
    x1, y1, s1 = cb.screen(cam, *cb.a_left(j))
    col = {'red': UI['red'], 'grey': '#A3A9B2', 'green': UI['green']}[tone]
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, alpha)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(width * (s0 + s1) / 2); p.setStrokeCap(skia.Paint.kRound_Cap)
    # end caps: small dots at both anchors
    e = clamp(prog)
    xe, ye = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    path = skia.Path(); path.moveTo(x0, y0); path.lineTo(xe, ye)
    c.drawPath(path, p)
    d = skia.Paint(AntiAlias=True); d.setColor4f(hexc(col, alpha))
    c.drawCircle(x0, y0, 5.0 * s0, d)
    if e >= 1:
        c.drawCircle(x1, y1, 5.0 * s1, d)
    if mark > 0:
        mx, my, sc = (x0 + x1) / 2, (y0 + y1) / 2, (s0 + s1) / 2
        k = out_back(clamp(mark)) if mark < 1 else 1.0
        r = 19 * sc * k
        bp = skia.Paint(AntiAlias=True); bp.setColor4f(hexc(col, alpha))
        c.drawCircle(mx, my, r, bp)
        wp = skia.Paint(AntiAlias=True); wp.setColor4f(hexc('#FFFFFF', alpha)); wp.setStyle(skia.Paint.kStroke_Style)
        wp.setStrokeWidth(2.6 * sc); wp.setStrokeCap(skia.Paint.kRound_Cap)
        q = r * 0.42
        if tone == 'green':
            path = skia.Path(); path.moveTo(mx - q, my + 0.05 * r); path.lineTo(mx - 0.12 * r, my + q * 0.95); path.lineTo(mx + q * 1.1, my - q * 0.9)
            c.drawPath(path, wp)
        else:
            c.drawLine(mx - q, my - q, mx + q, my + q, wp); c.drawLine(mx - q, my + q, mx + q, my - q, wp)


def out_back(t, k=1.6):
    t = clamp(t) - 1
    return 1 + (k + 1) * t ** 3 + k * t ** 2


def in_out_cubic(t):
    t = clamp(t)
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def ground(c):
    """Light studio ground with a soft centre lift."""
    c.clear(hexc('#E6E7EA'))
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(960, 470), 1250,
                [hexc('#F3F4F6').toColor(), hexc('#E2E3E7').toColor()], [0.0, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


# ------------------------------------------------------------------ the four apps (values drift)
ROWS = {
    'ExoTree':    [('Part', 'P3-QRSIM-KIT-PCU'), ('Serial', 'QRS1-E280-6894-0001-00A0'), ('Revision', 'C')],
    'Mini MES':   [('Part', 'P3-QRSIM-PCU'), ('Serial', 'QRS1-E280-6894-0001-0A0'), ('Revision', 'C')],
    'ExoLog':     [('Part', 'PCU-01'), ('Serial', 'QRS1-E280-6894-0001-00A0'), ('Revision', 'B')],
    'Parts.xlsx': [('Part', 'P3-QRSIM-KIT-PCU-01'), ('Serial', 'QRS1E28068940001'), ('Revision', 'C')],
}
DOTS = {'ExoTree': '#5B8DEF', 'Mini MES': '#D9B640', 'ExoLog': '#4BB3A8', 'Parts.xlsx': '#3FA66B',
        'Quality': '#8E7BEF', 'OmegaStar': '#16181C'}
# 2x2 grid: (X, Y, Z, yaw)
GRID = {'ExoTree': (500, 318, 0, 3.0), 'Mini MES': (1420, 318, 50, -3.0),
        'ExoLog': (500, 762, 25, 3.0), 'Parts.xlsx': (1420, 762, 75, -3.0)}
ORDER = ['ExoTree', 'Mini MES', 'ExoLog', 'Parts.xlsx']
PAIRS = [('ExoTree', 'Mini MES'), ('ExoLog', 'Parts.xlsx')]


def make_cards():
    cs = {}
    for n in ORDER:
        X, Y, Z, yaw = GRID[n]
        cs[n] = Card(n, DOTS[n], ROWS[n], 800, X, Y, Z, yaw, 0.0)
    return cs


def draw_cards(c, cam, cards):
    for k in sorted(cards, key=lambda n: -cards[n].Z):
        cards[k].draw(c, cam)


def same(a, b, i):
    return ROWS[a][i][1] == ROWS[b][i][1]


def lerpcam(f, n, a, b, ease=in_out_sine):
    t = ease(clamp(f / n))
    return Cam(*[lerp(x, y, t) for x, y in zip(a, b)])


# ------------------------------------------------------------------ S02: cards arrive one per beat
class Arrive:
    used = 150

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (960, 560, D0 + 260, 5.0, -2.0), (960, 540, D0 + 40, 1.5, -0.5))
        cards = make_cards()
        for i, n in enumerate(ORDER):
            t = (f - i * 30) / 30
            cd = cards[n]
            if t <= 0:
                cd.alpha = 0; continue
            e = out_expo(t)
            cd.alpha = clamp(t * 1.8)
            cd.Z += (1 - e) * 520
            cd.yaw += (1 - e) * (18 if cd.X < 960 else -18)
            cd.Y += (1 - e) * 40
        draw_cards(c, cam, cards)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ S03: same field, different values
LINE_ROWS = [(0, 20), (1, 88), (2, 156)]          # row index, local frame it lights


def lines_state(cards, f):
    """apply row highlights; return line draw list"""
    out = []
    for k, (ri, f0) in enumerate(LINE_ROWS):
        t = (f - f0) / 14
        if t <= 0:
            continue
        nxt = LINE_ROWS[k + 1][1] if k + 1 < len(LINE_ROWS) else 1e9
        dim = 1.0 - 0.55 * clamp((f - nxt) / 12)
        for n in ORDER:
            cards[n].band[ri] = max(cards[n].band[ri], out_cubic(t) * dim)
        for a, b in PAIRS:
            prog = out_cubic((f - f0 - 6) / 16)
            mark = (f - f0 - 22) / 10 if not same(a, b, ri) else 0
            out.append((a, ri, b, ri, prog, 'grey' if same(a, b, ri) else 'red', dim, mark))
    return out


class Lines:
    used = 240

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (960, 540, D0 + 40, 1.5, -0.5), (960, 545, D0 - 70, -1.5, 0.5))
        cards = make_cards()
        ls = lines_state(cards, f)
        draw_cards(c, cam, cards)
        for a, i, b, j, prog, tone, al, mark in ls:
            line_between(c, cam, cards[a], i, cards[b], j, prog, tone, al, mark)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ S05: elegant merge into one record
class Merge:
    used = 150

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (960, 545, D0 - 70, -1.5, 0.5), (960, 540, D0 - 330, 0.0, 0.0))
        cards = make_cards()
        ls = lines_state(cards, 400)                  # the end state of S03: every row lit, lines on
        g0, g1 = 8, 68                                # the glide: ~1 s, starts just after the cut
        t = in_out_cubic((f - g0) / (g1 - g0))
        for n in ORDER:
            cd = cards[n]
            X, Y, Z, yaw = GRID[n]
            cd.X, cd.Y = lerp(X, 960, t), lerp(Y, 540, t)
            cd.Z = lerp(Z, {'ExoTree': -60, 'Mini MES': 10, 'ExoLog': 30, 'Parts.xlsx': 50}[n], t)
            cd.yaw = lerp(yaw, 0.0, t)
            cd.band = [b * (1 - t) for b in cd.band]
            if n != 'ExoTree':
                cd.alpha = 1 - in_out_sine(clamp((t - 0.12) / 0.48))     # they converge, then dissolve into the record
        rec = cards['ExoTree']
        rec.title_alt, rec.title_mix = 'OmegaStar', clamp((f - g0 - 14) / 34)   # renamed while it glides
        rec.dot = mix(DOTS['ExoTree'], DOTS['OmegaStar'], rec.title_mix)
        # beat after the merge: the record's fields settle, green, top to bottom
        for i in range(3):
            gt = out_cubic((f - 72 - 8 * i) / 14)
            if gt > 0:
                rec.band[i] = gt * 0.9; rec.band_tone[i] = 'green'
        draw_cards(c, cam, cards)
        # every app now points at the one record: small chips below, thin green lines up into it
        names = ORDER
        cw, gap = 250, 26
        x0 = 960 - (len(names) * cw + (len(names) - 1) * gap) / 2
        ybot = 540 + rec.h / 2
        for k, n in enumerate(names):
            t = (f - 92 - 7 * k) / 16
            if t <= 0:
                continue
            e = out_expo(t)
            cx = x0 + k * (cw + gap) + cw / 2
            cy = ybot + 118 + (1 - e) * 26
            a = clamp(t * 1.7)
            xa, ya, sa = cam.proj(cx, ybot, -60)
            xb, yb, sb = cam.proj(cx, cy - 32, -60)
            lp = skia.Paint(AntiAlias=True); lp.setColor4f(hexc(UI['green'], a)); lp.setStrokeWidth(2.4 * sa)
            c.drawLine(xa, ya + 2, xa, ya + (yb - ya) * out_cubic(t), lp)
            dp = skia.Paint(AntiAlias=True); dp.setColor4f(hexc(UI['green'], a)); c.drawCircle(xa, ya + 2, 5 * sa, dp)
            px, py, ps = cam.proj(cx - cw / 2, cy - 32, -60)
            c.save(); c.translate(px, py); c.scale(ps, ps)
            sh = skia.Paint(AntiAlias=True); sh.setColor4f(hexc('#0E1014', 0.10 * a))
            sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(6, 10, cw - 12, 64), 16, 16), sh)
            rrect(c, 0, 0, cw, 64, 16, fill='card', alpha=a)
            rrect(c, 0.5, 0.5, cw - 1, 63, 16, stroke='line', sw=1.0, alpha=a)
            dp2 = skia.Paint(AntiAlias=True); dp2.setColor4f(hexc(DOTS[n], a))
            c.drawRoundRect(skia.Rect.MakeXYWH(20, 19, 26, 26), 7, 7, dp2)
            ui_text(c, n, 58, 42, 26, 600, 'ink', alpha=a)
            c.restore()
        la = 1 - clamp((f - g0) / 26)
        for a, i, b, j, prog, tone, al, mark in ls:
            line_between(c, cam, cards[a], i, cards[b], j, prog, tone, al * la, mark)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ S10: a new app reuses the record
QROWS = ROWS['ExoTree']


class Reuse:
    used = 150

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (940, 540, D0 - 40, 3.0, -1.0), (980, 540, D0 - 90, -1.0, 0.0))
        rec = Card('OmegaStar', DOTS['OmegaStar'], QROWS, 760, 510, 540, 0, 4.0)
        q = Card('Quality', DOTS['Quality'], QROWS, 760, 1410, 540, 40, -4.0)
        rec.band = [0.9] * 3; rec.band_tone = ['green'] * 3
        t = (f - 0) / 26
        e = out_expo(t) if t > 0 else 0
        q.alpha = clamp(t * 1.8); q.Z += (1 - e) * 480; q.yaw += (1 - e) * -16
        q.vis = [0.0] * 3
        lines = []
        for i in range(3):
            f0 = 34 + 24 * i
            prog = out_cubic((f - f0) / 16)
            if prog > 0:
                q.vis[i] = out_cubic((f - f0 - 12) / 10)
                q.band[i] = 0.9 * out_cubic((f - f0 - 12) / 10); q.band_tone[i] = 'green'
                lines.append((i, prog, (f - f0 - 16) / 10))
        rec.draw(c, cam); q.draw(c, cam)
        for i, prog, mark in lines:
            line_between(c, cam, rec, i, q, i, prog, 'green', 1.0, mark)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ v5.1: panels for the login and journey beats
def tick_mark(c, x, y, r, a):
    bp = skia.Paint(AntiAlias=True); bp.setColor4f(hexc(UI['green'], a)); c.drawCircle(x, y, r, bp)
    wp = skia.Paint(AntiAlias=True); wp.setColor4f(hexc('#FFFFFF', a)); wp.setStyle(skia.Paint.kStroke_Style)
    wp.setStrokeWidth(max(1.6, r * 0.17)); wp.setStrokeCap(skia.Paint.kRound_Cap); wp.setStrokeJoin(skia.Paint.kRound_Join)
    q = r * 0.42
    path = skia.Path(); path.moveTo(x - q, y + 0.05 * r); path.lineTo(x - 0.12 * r, y + q * 0.95); path.lineTo(x + q * 1.1, y - q * 0.9)
    c.drawPath(path, wp)


def link(c, cam, A, B, prog, a=1.0, col=None):
    """thin line between two world points, drawn to `prog`, with end dots"""
    if prog <= 0 or a <= 0.003:
        return
    col = col or UI['green']
    xa, ya, sa = cam.proj(*A); xb, yb, sb = cam.proj(*B)
    e = clamp(prog)
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStrokeWidth(2.4 * (sa + sb) / 2)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(xa, ya, xa + (xb - xa) * e, ya + (yb - ya) * e, p)
    d = skia.Paint(AntiAlias=True); d.setColor4f(hexc(col, a))
    c.drawCircle(xa, ya, 5 * sa, d)
    if e >= 1:
        c.drawCircle(xb, yb, 5 * sb, d)


class Panel(Card):
    """Small planar card: a header (dot + name) and either page rows (a team) or one value box (a journey step)."""
    def __init__(self, name, dot, pages=(), w=400, X=960, Y=540, Z=0, yaw=0.0, value=None):
        super().__init__(name, dot, [], w, X, Y, Z, yaw, 0.0)
        self.pages, self.value = list(pages), value
        if value is not None:
            self.h = 80 + 86
        elif self.pages:
            self.h = 80 + len(self.pages) * 66 + 12
        else:
            self.h = 78
        self.lit = [0.0] * max(1, len(self.pages))
        self.on, self.vis, self.tick = 1.0, 1.0, 0.0

    def draw(self, c, cam):
        if self.alpha <= 0.003:
            return
        c.save(); c.concat(self.matrix(cam))
        if self.alpha < 1:
            c.saveLayerAlpha(None, int(255 * self.alpha))
        w, h = self.w, self.h
        for off, blur, a in ((22, 28, 0.14), (4, 6, 0.08)):
            p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#0E1014', a))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(8, off, w - 16, h), 16, 16), p)
        rrect(c, 0, 0, w, h, 16, fill='card')
        rrect(c, 0.5, 0.5, w - 1, h - 1, 16, stroke='line', sw=1.0)
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(mix('#C9CDD3', self.dot, self.on)))
        c.drawRoundRect(skia.Rect.MakeXYWH(24, 25, 28, 28), 8, 8, p)
        ui_text(c, self.app, 66, 50, 28, 650, mix('#8A9099', UI['ink'], self.on))
        if self.tick > 0:
            k = out_back(clamp(self.tick)) if self.tick < 1 else 1.0
            tick_mark(c, w - 38, 39, 15 * k, clamp(self.tick * 2))
        if self.pages or self.value is not None:
            lp = skia.Paint(AntiAlias=True); lp.setColor4f(hexc(UI['line'])); c.drawRect(skia.Rect.MakeXYWH(0, 77.9, w, 1.2), lp)
        for i, pg in enumerate(self.pages):
            y = 88 + i * 66
            b = self.lit[i]
            if b > 0.002:
                rrect(c, 10, y, w - 20, 56, 11, fill='#E4F4EA', alpha=b)
            ui_text(c, pg, 28, y + 37, 26, 520 + 80 * round(b), mix(UI['muted'], UI['ink'], b))   # v5.2: no checkbox, the tick alone
            if b > 0.05:
                tick_mark(c, w - 38, y + 28, 12, b)
        if self.value is not None:
            b = self.lit[0]
            if b > 0.002:
                rrect(c, 10, 88, w - 20, 70, 12, fill='#E4F4EA', alpha=b)
            rrect(c, 20, 95, w - 40, 56, 10, fill='#FFFFFF')
            rrect(c, 20.5, 95.5, w - 41, 55, 10, stroke=UI['line2'], sw=1.0)
            if self.vis > 0.002:
                mono_text(c, self.value, 36, 95 + 37, 23, 'ink', self.vis)
        if self.alpha < 1:
            c.restore()
        c.restore()


# ------------------------------------------------------------------ v5.1 S12: one login, every team (drawn, no screenshot)
class Login:
    used = 150
    TEAMS = [('Engineering', '#5B8DEF', ['ExoTree', 'CAD viewer']),
             ('Manufacturing', '#D9B640', ['Work orders', 'Item Master']),
             ('Field Ops', '#4BB3A8', ['Deployments', 'Operations']),
             ('Finance', '#3FA66B', ['Procurement', 'Purchase requests'])]
    POS = [(306, 30, 4.0), (742, 0, 1.5), (1178, 0, -1.5), (1614, 30, -4.0)]

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (960, 548, D0 + 90, 2.5, -1.5), (960, 540, D0 - 80, -1.5, 0.5))
        top = Panel('OmegaStar', DOTS['OmegaStar'], w=330, X=960, Y=300, Z=0)
        top.alpha = clamp((f + 12) / 10)
        teams = []
        for k, (name, dot, pages) in enumerate(self.TEAMS):
            X, Z, yaw = self.POS[k]
            t = (f + 9 - 6 * k) / 24                      # already fanning out at the cut
            e = out_expo(t) if t > 0 else 0.0
            pn = Panel(name, dot, pages, 400, lerp(960, X, e), lerp(380, 710, e), lerp(260, Z, e), lerp(0, yaw, e))
            pn.alpha = clamp(t * 1.6)
            for i in range(len(pages)):
                pn.lit[i] = 0.9 * out_cubic((f - 50 - 12 * k - 10 * i) / 14)
            teams.append(pn)
        for k, pn in enumerate(teams):
            if pn.alpha > 0:
                link(c, cam, top.world(top.w / 2 + (k - 1.5) * 40, top.h), pn.world(pn.w / 2, 0),
                     out_cubic((f - 2 - 6 * k) / 18), 0.9 * pn.alpha)
        top.draw(c, cam)
        for pn in sorted(teams, key=lambda p: -p.Z):
            pn.draw(c, cam)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ v5.1 S17: follow one part (drawn journey on the lift)
class Journey:
    used = 240
    STEPS = [('Zip', '#7A6FF0'), ('NetSuite', '#3D7BD9'), ('Build', '#D9B640'), ('Field', '#4BB3A8')]
    POS = [(300, 30, 3.0), (740, 8, 1.0), (1180, 8, -1.0), (1620, 30, -3.0)]
    SERIAL = 'QRS1-E280-6894-0001-00A0'

    def draw(self, c, f):
        ground(c)
        cam = lerpcam(f + HANDLE, self.used + 2 * HANDLE, (960, 548, D0 + 70, 2.0, -1.0), (960, 540, D0 - 130, -1.0, 0.5))
        rec = Card('OmegaStar', DOTS['OmegaStar'], QROWS, 760, 960, 300, 0, 0.0)
        rec.band = [0.9] * 3; rec.band_tone = ['green'] * 3
        steps = []
        for k, (name, dot) in enumerate(self.STEPS):
            X, Z, yaw = self.POS[k]
            st = Panel(name, dot, w=400, X=X, Y=775, Z=Z, yaw=yaw, value=self.SERIAL)
            b = f - 60 * k                                   # one step every two beats, the first on the lift
            st.on = out_cubic((b - 8) / 14)
            st.vis = out_cubic((b - 12) / 14)
            st.lit[0] = 0.9 * st.vis
            st.tick = (b - 20) / 10
            steps.append((st, out_cubic(b / 14)))
        for k, (st, prog) in enumerate(steps):
            link(c, cam, rec.world(rec.w / 2 + (k - 1.5) * 110, rec.h), st.world(st.w / 2, 0), prog, 0.95)
        rec.draw(c, cam)
        # chevrons between the steps (the journey runs left to right)
        for k in range(3):
            xa = (self.POS[k][0] + 200 + self.POS[k + 1][0] - 200) / 2
            x, y, sc = cam.proj(xa, 775, 20)
            p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#A3A9B2')); p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(2.6 * sc); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
            path = skia.Path(); path.moveTo(x - 5 * sc, y - 10 * sc); path.lineTo(x + 5 * sc, y); path.lineTo(x - 5 * sc, y + 10 * sc)
            c.drawPath(path, p)
        for st, _ in sorted(steps, key=lambda s: -s[0].Z):
            st.draw(c, cam)

    def fast(self, f):
        return False


# ------------------------------------------------------------------ v5.2 S16: one bolt, from Zip to a P3 unit (2D diagram, 21.50-28.00)
def bolt_icon(c, x, y, s, a=1.0, col='#3A3F47', reveal=1.0):
    """clean line bolt, side view, head left; (x, y) = left middle; ~72 x 30 at s=1"""
    if a <= 0.003 or reveal <= 0:
        return
    c.save()
    if reveal < 1:
        c.clipRect(skia.Rect.MakeXYWH(x - 4 * s, y - 20 * s, 80 * s * reveal, 40 * s))
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(2.4 * s); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y - 15 * s, 17 * s, 30 * s), 3 * s, 3 * s, p)
    c.drawLine(x + 1 * s, y - 5 * s, x + 16 * s, y - 5 * s, p); c.drawLine(x + 1 * s, y + 5 * s, x + 16 * s, y + 5 * s, p)
    path = skia.Path()
    path.moveTo(x + 17 * s, y - 7 * s); path.lineTo(x + 68 * s, y - 7 * s); path.lineTo(x + 72 * s, y - 3 * s)
    path.lineTo(x + 72 * s, y + 3 * s); path.lineTo(x + 68 * s, y + 7 * s); path.lineTo(x + 17 * s, y + 7 * s)
    c.drawPath(path, p)
    p.setStrokeWidth(1.7 * s)
    for k in range(7):
        xx = x + (34 + 5 * k) * s
        c.drawLine(xx, y - 6 * s, xx + 3.5 * s, y + 6 * s, p)
    c.restore()


def pin_icon(c, x, y, s, a=1.0, col='#3A3F47'):
    """location pin; (x, y) = centre of its round head"""
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(2.4 * s); p.setStrokeJoin(skia.Paint.kRound_Join)
    r = 11 * s
    path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), 150, 240)
    path.lineTo(x, y + 20 * s); path.close()
    c.drawPath(path, p)
    c.drawCircle(x, y, 3.6 * s, p)


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * cc + t * t * t * d for a, b, cc, d in zip(p0, p1, p2, p3))


def seg_pts(seg, n=48):
    if len(seg) == 2:
        return [tuple(lerp(a, b, k / n) for a, b in zip(*seg)) for k in range(n + 1)]
    return [bez(*seg, k / n) for k in range(n + 1)]


def at_prog(sp, prog):
    n = len(sp) - 1
    e = clamp(prog) * n
    k = min(int(e), n - 1)
    fr = e - k
    return (sp[k][0] + (sp[k + 1][0] - sp[k][0]) * fr, sp[k][1] + (sp[k + 1][1] - sp[k][1]) * fr,
            sp[k][2] + (sp[k + 1][2] - sp[k][2]) * fr)


def draw_seg(c, cam, pts, prog, a=1.0, col=None, width=2.4):
    """thin line along world points, drawn to `prog`, with end dots; returns the screen head (x, y, s)"""
    if prog <= 0 or a <= 0.003:
        return None
    col = col or UI['green']
    sp = [cam.proj(*p) for p in pts]
    n = len(sp) - 1
    e = clamp(prog) * n
    k = int(e)
    path = skia.Path(); path.moveTo(sp[0][0], sp[0][1])
    for i in range(1, min(k, n) + 1):
        path.lineTo(sp[i][0], sp[i][1])
    hx, hy, hs = at_prog(sp, prog)
    path.lineTo(hx, hy)
    s = (sp[0][2] + sp[-1][2]) / 2
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(width * s); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(path, p)
    d = skia.Paint(AntiAlias=True); d.setColor4f(hexc(col, a))
    c.drawCircle(sp[0][0], sp[0][1], 5 * sp[0][2], d)
    if prog >= 1:
        c.drawCircle(sp[-1][0], sp[-1][1], 5 * sp[-1][2], d)
    return hx, hy, hs


def pulse(c, x, y, s, a):
    if a <= 0.003:
        return
    h = skia.Paint(AntiAlias=True); h.setColor4f(hexc(UI['green'], 0.16 * a)); c.drawCircle(x, y, 17 * s, h)
    w = skia.Paint(AntiAlias=True); w.setColor4f(hexc('#FFFFFF', a)); c.drawCircle(x, y, 7.5 * s, w)
    r = skia.Paint(AntiAlias=True); r.setColor4f(hexc(UI['green'], a)); r.setStyle(skia.Paint.kStroke_Style)
    r.setStrokeWidth(2.8 * s); c.drawCircle(x, y, 7.5 * s, r)


def bolt_chip(c, x, y, s, a):
    """the bolt itself travelling along a line: white pill, green ring, line bolt"""
    if a <= 0.003:
        return
    w, h = 96 * s, 48 * s
    sh = skia.Paint(AntiAlias=True); sh.setColor4f(hexc('#0E1014', 0.14 * a))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8 * s))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2 + 5 * s, w, h), h / 2, h / 2), sh)
    f = skia.Paint(AntiAlias=True); f.setColor4f(hexc('#FFFFFF', a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), h / 2, h / 2), f)
    r = skia.Paint(AntiAlias=True); r.setColor4f(hexc(UI['green'], a)); r.setStyle(skia.Paint.kStroke_Style)
    r.setStrokeWidth(2.4 * s)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), h / 2, h / 2), r)
    bolt_icon(c, x - 36 * s * 0.8, y, s * 0.8, a)


class Node(Card):
    """a product-style card: header (dot, name, tick) over a body drawn by `body(c, node)`"""
    HDR = 72

    def __init__(self, name, dot, w, h, X, Y, body, Z=0.0, yaw=0.0):
        super().__init__(name, dot, [], w, X, Y, Z, yaw, 0.0)
        self.h, self.body = h, body
        self.tick, self.bump, self.k = 0.0, 0.0, {}

    def draw(self, c, cam):
        if self.alpha <= 0.003:
            return
        c.save(); c.concat(self.matrix(cam))
        if self.alpha < 1:
            c.saveLayerAlpha(None, int(255 * self.alpha))
        w, h = self.w, self.h
        for off, blur, a in ((24, 30, 0.15), (4, 6, 0.08)):
            p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#0E1014', a))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(8, off, w - 16, h), 16, 16), p)
        rrect(c, 0, 0, w, h, 16, fill='card')
        rrect(c, 0.5, 0.5, w - 1, h - 1, 16, stroke='line', sw=1.0)
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(self.dot))
        c.drawRoundRect(skia.Rect.MakeXYWH(24, 22, 28, 28), 8, 8, p)
        ui_text(c, self.app, 66, 47, 30, 650, 'ink')
        if self.tick > 0:
            k = (out_back(clamp(self.tick)) if self.tick < 1 else 1.0) * (1 + 0.22 * self.bump)
            tick_mark(c, w - 38, 36, 15 * k, clamp(self.tick * 2))
        lp = skia.Paint(AntiAlias=True); lp.setColor4f(hexc(UI['line'])); c.drawRect(skia.Rect.MakeXYWH(0, self.HDR - 0.1, w, 1.2), lp)
        self.body(c, self)
        if self.alpha < 1:
            c.restore()
        c.restore()


def body_item(c, n):
    """Zip / NetSuite: the bolt and its spec"""
    g = n.k.get('glow', 0.0)
    if g > 0.002:
        rrect(c, 10, Node.HDR + 9, n.w - 20, n.h - Node.HDR - 18, 11, fill='#E4F4EA', alpha=g)
    cy = Node.HDR + (n.h - Node.HDR) / 2
    bolt_icon(c, 26, cy, 0.92, 1.0, reveal=n.k.get('icon', 1.0))
    ui_text(c, 'Bolt \u00b7 M10 \u00d7 40', 112, cy + 10, 29, 540, 'ink', alpha=n.k.get('text', 1.0))


def body_place(c, n):
    g = n.k.get('glow', 0.0)
    if g > 0.002:
        rrect(c, 10, Node.HDR + 9, n.w - 20, n.h - Node.HDR - 18, 11, fill='#E4F4EA', alpha=g)
    cy = Node.HDR + (n.h - Node.HDR) / 2
    pin_icon(c, 40, cy - 4, 1.0, n.k.get('text', 1.0))
    ui_text(c, 'Austin', 70, cy + 10, 29, 540, 'ink', alpha=n.k.get('text', 1.0))


KIT_ROWS = [('Part', 'P3-QRSIM-KIT-PCU'), ('Serial', 'QRS1-E280-6894-0001-00A0')]


def body_kit(c, n):
    for i, (lab, val) in enumerate(KIT_ROWS):
        y = Node.HDR + 14 + i * 62
        ui_text(c, lab, 24, y + 33, 25, 520, 'muted')
        bx, bw = 130, n.w - 130 - 22
        rrect(c, bx, y, bw, 48, 10, fill='#FFFFFF')
        rrect(c, bx + 0.5, y + 0.5, bw - 1, 47, 10, stroke=UI['line2'], sw=1.0)
        mono_text(c, val, bx + 16, y + 33, 26, 'ink', n.k.get('vals', 1.0))
    y = Node.HDR + 14 + 2 * 62 + 4                     # the bolt row: empty until the bolt arrives
    b = n.k.get('bolt', 0.0)
    rrect(c, 10, y - 6, n.w - 20, 60, 11, fill=mix('#F4F5F7', '#E4F4EA', b), alpha=0.9)
    if b > 0.002:
        e = out_cubic(b)
        c.save(); c.translate(0, (1 - e) * 8)
        bolt_icon(c, 24, y + 24, 0.8, e)
        ui_text(c, 'Bolt \u00b7 M10 \u00d7 40', 100, y + 34, 27, 560, 'ink', alpha=e)
        c.restore()
        tk = n.k.get('btick', 0.0)
        if tk > 0:
            kk = (out_back(clamp(tk)) if tk < 1 else 1.0) * (1 + 0.22 * n.k.get('bbump', 0.0))
            tick_mark(c, n.w - 40, y + 24, 13 * kk, clamp(tk * 2))


def body_unit(c, n):
    g = n.k.get('glow', 0.0)
    if g > 0.002:
        rrect(c, 10, Node.HDR + 8, n.w - 20, n.h - Node.HDR - 16, 12, fill='#E4F4EA', alpha=g)
    bx, by, bw, bh = 22, Node.HDR + 18, n.w - 44, 78
    rrect(c, bx, by, bw, bh, 12, fill='#FFFFFF')
    rrect(c, bx + 0.5, by + 0.5, bw - 1, bh - 1, 12, stroke=UI['line2'], sw=1.0)
    v = n.k.get('vals', 1.0)
    if v > 0.002:
        mono_text(c, 'P3-QRSIM-0001', bx + 26, by + 55 + (1 - out_cubic(v)) * 10, 46, 'ink', v, wght=560)
    if n.k.get('open', 0.0) > 0.002:
        unit_tree(c, n)


def poly_part(c, pts, t, col, a, width):
    """polyline drawn to fraction t of its length"""
    if t <= 0 or a <= 0.003:
        return
    segs = [math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(pts, pts[1:])]
    L, left = sum(segs), sum(segs) * clamp(t)
    path = skia.Path(); path.moveTo(*pts[0])
    for (x0, y0), (x1, y1), sl in zip(pts, pts[1:], segs):
        if left >= sl:
            path.lineTo(x1, y1); left -= sl
        else:
            k = left / sl if sl else 0
            path.lineTo(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k); break
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(width); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(path, p)


TREE = ['P3-QRSIM-KIT-PCU', 'P3-QRSIM-KIT-HARNESS', 'P3-QRSIM-KIT-TESS']


def unit_tree(c, n):
    """what's inside P3-QRSIM-0001: three kits; the PCU kit opens onto the bolt; the path lights green"""
    k = n.k
    ch, ra, dim = k.get('child', 0.0), k.get('ra', [1, 1, 1]), k.get('dim', 0.0)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 0, n.w, n.h - 3))
    ty, RH = 180, 56
    slots = [0, 1 + ch, 2 + ch]
    ym = [ty + sl * RH + RH / 2 for sl in slots]
    yb = ty + RH + RH / 2                                   # the bolt row (slot 1)
    # PCU band, bolt band
    rrect(c, 14, ym[0] - RH / 2 + 5, n.w - 28, RH - 10, 10, fill='#E4F4EA', alpha=k.get('lit', 0.0))
    if ch > 0.002:
        rrect(c, 14, yb - RH / 2 + 5, n.w - 28, RH - 10, 10, fill='#E4F4EA', alpha=k.get('blit', 0.0) * ch)
    # grey connectors
    grey = UI['line2']
    last = max(i for i in range(3) if ra[i] > 0.01) if ra[0] > 0.01 else 0
    poly_part(c, [(44, 170), (44, ym[last])], ra[last], '#B9BEC6', 1.0, 2.0)
    for i in range(3):
        poly_part(c, [(44, ym[i]), (60, ym[i])], ra[i], '#B9BEC6', 1.0, 2.0)
    cha = k.get('cha', 0.0)
    if cha > 0.002:
        poly_part(c, [(86, ym[0] + 14), (86, yb), (104, yb)], cha, '#B9BEC6', 1.0, 2.0)
    # the green path back to the bolt
    poly_part(c, [(44, 170), (44, ym[0]), (60, ym[0])], k.get('p1', 0.0), UI['green'], 1.0, 3.2)
    poly_part(c, [(86, ym[0] + 14), (86, yb), (104, yb)], k.get('p2', 0.0), UI['green'], 1.0, 3.2)
    for i, name in enumerate(TREE):
        if ra[i] > 0.002:
            a = ra[i] * (1 - 0.55 * dim * (i > 0))
            mono_text(c, name, 70, ym[i] + 9 + (1 - ra[i]) * 8, 25, 'ink', a)
    if cha > 0.002:
        bolt_icon(c, 112, yb, 0.66, cha)
        ui_text(c, 'Bolt \u00b7 M10 \u00d7 40', 172, yb + 9 + (1 - cha) * 8, 26, 580, 'ink', alpha=cha)
        tk = k.get('btick', 0.0)
        if tk > 0:
            kk = out_back(clamp(tk)) if tk < 1 else 1.0
            tick_mark(c, n.w - 40, yb, 13 * kk, clamp(tk * 2))
    c.restore()


def bumpf(f, f0, n=14):
    t = (f - f0) / n
    return math.sin(math.pi * t) if 0 < t < 1 else 0.0


class Chain:
    """21.50-28.00: a bolt ordered in Zip, the same item in NetSuite, received in Austin (the breath, quiet); on the
    lift the bolt flows into the kit, the kit into P3 unit P3-QRSIM-0001, which lands centre stage; hold with a drift.
    Local f 0 = 21.50; one beat = 30 f; the lift is f 150."""
    used = 390
    HDR = Node.HDR

    def __init__(self, trace=False):
        self.trace = trace

    def nodes(self):
        zip_ = Node('Zip', '#7A6FF0', 420, 150, 445, 200, body_item)
        ns = Node('NetSuite', '#3D7BD9', 420, 150, 985, 200, body_item)
        rc = Node('Received', '#8A94A6', 360, 150, 1505, 200, body_place)
        kit = Node('Kit', '#D9B640', 640, 276, 960, 520, body_kit)
        unit = Node('P3 unit', '#4BB3A8', 560, 186, 960, 840, body_unit)
        return zip_, ns, rc, kit, unit

    @staticmethod
    def arrive(n, f, f0, dur=24, dy=44, dz=200):
        t = (f - f0) / dur
        if t <= 0:
            n.alpha = 0.0; return
        e = out_back(clamp(t), 1.15)
        n.alpha = out_cubic(clamp(t * 1.6))
        n.Y += (1 - e) * dy
        n.Z += (1 - e) * dz

    def cam(self, f):
        A = (720, 214, D0 / 1.17, 1.2, -0.8)
        B = (975, 206, D0 / 1.21, 0.4, -0.3)
        C = (960, 536, D0 + 110, -0.2, 0.2)
        D = (960, 578, D0 - 20, -0.6, 0.4)
        E = (960, 930, D0 / 1.24, -0.5, 0.4)
        if f < 150:
            v = [lerp(a, b, in_out_sine(clamp((f + HANDLE) / (150 + HANDLE)))) for a, b in zip(A, B)]
        elif self.trace and f >= 280:
            v = [lerp(a, b, in_out_cubic(clamp((f - 280) / 110))) for a, b in zip([lerp(x, y, in_out_cubic(130 / 150)) for x, y in zip(B, C)], E)]
        elif self.trace or f < 300:
            v = [lerp(a, b, in_out_cubic(clamp((f - 150) / 150))) for a, b in zip(B, C)]
        else:
            v = [lerp(a, b, in_out_sine(clamp((f - 300) / (self.used + HANDLE - 300)))) for a, b in zip(C, D)]
        v[0] += (f - 195) * 0.08                       # the slow drift under everything
        return Cam(*v)

    def draw(self, c, f):
        ground(c)
        cam = self.cam(f)
        zip_, ns, rc, kit, unit = self.nodes()
        # ---- the breath: Zip -> NetSuite -> Received, one hop every two beats
        self.arrive(zip_, f, -6)
        zip_.k = dict(icon=out_cubic((f - 6) / 20), text=out_cubic((f - 14) / 12))
        self.arrive(ns, f, 36)
        ns.k = dict(icon=out_cubic((f - 52) / 14), text=out_cubic((f - 56) / 10), glow=0.9 * out_cubic((f - 60) / 12))
        ns.tick = (f - 60) / 10
        self.arrive(rc, f, 96)
        rc.k = dict(text=out_cubic((f - 112) / 12), glow=0.9 * out_cubic((f - 120) / 12))
        rc.tick = (f - 120) / 10
        # ---- the lift: the bolt flows into the kit, the kit into the unit
        self.arrive(kit, f, 156, dur=26, dy=60, dz=240)
        kit.k = dict(vals=out_cubic((f - 166) / 14), bolt=clamp((f - 208) / 12), btick=(f - 212) / 10)
        self.arrive(unit, f, 204, dur=28, dy=70, dz=260)
        unit.k = dict(vals=out_cubic((f - 236) / 16), glow=0.9 * out_cubic((f - 270) / 14))
        unit.tick = (f - 270) / 10
        # ---- the hold: one soft pulse runs the whole chain, each tick answers it
        P = [(288, 302), (306, 320), (324, 346), (352, 366)]
        if self.trace:                                   # 26.5: the unit opens; 27.0: PCU -> bolt; 27.5: the bolt lights
            P = []
            op = out_cubic(clamp((f - 298) / 18)); ch = out_cubic(clamp((f - 328) / 16))
            dy = unit.Y - 840
            unit.h = 186 + (3 * 56 + 14) * op + 56 * ch
            unit.Y = 747 + unit.h / 2 + dy
            unit.k.update(open=op, child=ch, ra=[out_cubic(clamp((f - 300 - 5 * i) / 12)) for i in range(3)],
                          p1=in_out_sine(clamp((f - 324) / 10)), lit=out_cubic(clamp((f - 330) / 10)),
                          p2=in_out_sine(clamp((f - 340) / 18)), blit=out_cubic(clamp((f - 356) / 10)),
                          btick=(f - 360) / 10, dim=clamp((f - 340) / 20), cha=out_cubic(clamp((f - 338) / 10)))
            unit.k['glow'] = unit.k.get('glow', 0.0) * (1 - op)
            kit.k['bbump'] = bumpf(f, 362)
        else:
            ns.bump = bumpf(f, P[0][1]); rc.bump = bumpf(f, P[1][1])
            kit.k['bbump'] = bumpf(f, P[2][1]); unit.bump = bumpf(f, P[3][1])
        # lines (world, Z 0), all ending on a card edge
        yb = 125 + self.HDR + (150 - self.HDR) / 2
        L = [seg_pts(((655, yb, 0), (775, yb, 0)), 12),
             seg_pts(((1195, yb, 0), (1325, yb, 0)), 12),
             seg_pts(((1505, 275, 0), (1505, 524, 0), (1430, 620, 0), (1280, 620, 0)), 48),
             seg_pts(((960, 658, 0), (960, 747, 0)), 12)]
        D = [(30, 60), (90, 120), (166, 210), (214, 240)]          # each hop lands on a beat: 22.5, 23.5, 25.0, 25.5
        for i, (pts, (d0, d1)) in enumerate(zip(L, D)):
            prog = in_out_sine((f - d0) / (d1 - d0)) if f > d0 else 0.0
            head = draw_seg(c, cam, pts, prog, 0.95)
            if head and i != 2:
                pulse(c, *head, clamp((d1 + 8 - f) / 8) * clamp((f - d0) / 4))
        # cards over the lines' ends
        for n in (zip_, ns, rc, kit):
            n.draw(c, cam)
        if self.trace and f > 336:                       # everything off the path steps back
            vp = skia.Paint(); vp.setColor4f(hexc('#ECEDF0', 0.42 * smooth(clamp((f - 336) / 24))))
            c.drawRect(skia.Rect.MakeWH(W, H), vp)
        unit.draw(c, cam)
        # the bolt itself travels Received -> Kit
        d0, d1 = D[2]
        if d0 < f < d1 + 6:
            sp = [cam.proj(*p) for p in L[2]]
            x, y, s = at_prog(sp, in_out_sine((f - d0) / (d1 - d0)))
            bolt_chip(c, x, y, s, clamp((f - d0) / 6) * clamp((d1 + 6 - f) / 6))
        for (p0, p1), pts in zip(P, L):
            if p0 < f < p1 + 6:
                sp = [cam.proj(*p) for p in pts]
                x, y, s = at_prog(sp, in_out_sine((f - p0) / (p1 - p0)))
                pulse(c, x, y, s, 0.9 * clamp((f - p0) / 4) * clamp((p1 + 6 - f) / 6))

    def fast(self, f):
        return False


# ================================================================== real UI, flat with eased moves
_img = {}


def img(name):
    if name not in _img:
        _img[name] = skia.Image.open(os.path.join(HERE, name))
    return _img[name]


def docs_img():
    if 'docs' not in _img:
        from PIL import Image
        im = np.asarray(Image.open(os.path.join(HERE, '90-docs-home-light.png')).convert('RGB')).copy()
        cut0, cut1, sbw = 250, 326, 494                 # 'Your personal space' row in the sidebar column
        h = im.shape[0]; dh = cut1 - cut0
        im[cut0:h - dh, :sbw] = im[cut1:h, :sbw]
        im = np.ascontiguousarray(im[:1130, :2270])     # Docs header, search, Recent; no user / Spaces / 'Edited by you'
        rgba = np.concatenate([im, np.full(im.shape[:2] + (1,), 255, np.uint8)], 2)
        _img['docs'] = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)
    return _img['docs']


def flat(c, im, src_a, src_b, t):
    """draw source rect (interpolated a->b) full-frame"""
    r = [lerp(x, y, t) for x, y in zip(src_a, src_b)]
    c.drawImageRect(im, skia.Rect.MakeLTRB(*r), skia.Rect.MakeWH(W, H), SAMP)


def label(c, text, f, x=72, y=1000, light=False):
    if isinstance(x, tuple):
        x, y = x
    """a small step label: dark pill, white Inter 600, rises in on the cut"""
    t = (f + 3) / 12
    if t <= 0:
        return
    e = out_expo(t)
    fs = dict(size=38.0, wght=620.0, track=-0.01, features=('cv11', 'ss03'))
    tw = text_width(text, fs)
    c.save(); c.translate(0, (1 - e) * 14)
    a = clamp(t * 1.6)
    sh = skia.Paint(AntiAlias=True); sh.setColor4f(hexc('#000000', 0.18 * a))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y - 62 + 6, tw + 52, 72), 36, 36), sh)
    rrect(c, x, y - 62, tw + 52, 72, 36, fill='#F5F6F8' if light else '#111317', alpha=0.94 * a)
    draw_text(c, text, x + 26, y - 62 + 49, fs, alpha=a, default_tone='#111317' if light else '#F5F6F8')
    c.restore()


class Flat:
    def __init__(self, name, used, a, b, lab=None, ease=in_out_sine, pos=(72, 1000)):
        self.name, self.used, self.a, self.b, self.lab, self.ease, self.pos = name, used, a, b, lab, ease, pos

    def draw(self, c, f):
        c.clear(hexc('#FFFFFF'))
        im = docs_img() if self.name == 'docs' else img(self.name)
        flat(c, im, self.a, self.b, self.ease(clamp((f + HANDLE) / (self.used + 2 * HANDLE))))
        if self.lab:
            label(c, self.lab, f, self.pos)

    def fast(self, f):
        return False


def fit(x0, y0, w):
    """a 16:9 source rect from its left/top and width"""
    return (x0, y0, x0 + w, y0 + w * 9 / 16)


class Shell:
    """S08: Work orders inside the OmegaStar shell; on beat 2 the shell slides away and the same app stands alone."""
    used = 180

    def __init__(self):
        self.content = None

    def layers(self):
        if self.content is None:
            from PIL import Image
            im = np.asarray(Image.open(os.path.join(HERE, '31-work-orders-light.png')).convert('RGB')).copy()
            side = np.ascontiguousarray(im[:1300, :500])
            top = np.ascontiguousarray(im[:76, 500:])
            im[:, :520] = 255                                  # the app on its own: white where the shell was
            im[:76, :] = 255
            to = lambda a: skia.Image.fromarray(np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], 2),
                                                colorType=skia.kRGBA_8888_ColorType)
            self.content, self.side, self.top = to(np.ascontiguousarray(im)), to(side), to(top)
        return self.content, self.side

    def draw(self, c, f):
        content, side = self.layers()
        c.clear(hexc('#FFFFFF'))
        t = in_out_cubic((f - 60) / 70)                       # beat 2: shell away, camera recentres on the app (slow)
        k = 1920 / 2200                                       # px per source px (DPR-2 source): 1.75 px per CSS px
        sx = lerp(0, 735, t) + 14 * clamp((f + HANDLE) / (self.used + 2 * HANDLE))   # slow drift + the recentre
        sy = 0.0
        c.save(); c.scale(k, k); c.translate(-sx, -sy)
        c.drawImage(content, 0, 0, SAMP)
        c.restore()
        # the shell: slides left faster than the camera, with a soft edge shadow
        ty = -90 * in_out_cubic(clamp((f - 60) / 36))
        c.save(); c.translate(-sx * k + 500 * k, ty); c.scale(k, k); c.drawImage(self.top, 0, 0, SAMP); c.restore()
        ox = -sx * k - 900 * in_out_cubic(clamp((f - 60) / 48))
        if ox > -600:
            c.save(); c.translate(ox, -sy * k); c.scale(k, k)
            p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#000000', 0.10 * t))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20))
            c.drawRect(skia.Rect.MakeXYWH(470, 0, 30, 1200), p)
            c.drawImage(side, 0, 0, SAMP)
            c.restore()
        if f < 62:
            c.save(); lp = skia.Paint(); lp.setAlphaf(1 - clamp((f - 50) / 12)); c.saveLayer(None, lp)
            label(c, 'In OmegaStar', f, (1300, 182)); c.restore(); c.restore()
        label(c, 'On its own', f - 128, (1100, 182))

    def fast(self, f):
        return False


class Strip:
    """Field: the Home journey strip on its own, big. Install > Commission > Operate fill ~85% of the width at the
    cut (centred on Commission), then an eased push lands on Operate. Only the strip band of the DPR-2 capture is
    used; both status pills are painted out with the cell's own white. Resampled per frame with Lanczos on a float
    box (sub-pixel motion) plus a light unsharp mask, so the upscale stays crisp."""
    CARD = (788, 2915)                     # card left/right border in the capture
    BAND = (368, 522)                      # strip card rows incl. its soft shadow
    PILLS = [(1253, 443, 1364, 482), (2647, 443, 2748, 482)]   # "1 stuck" (Build), "1 fault" (Operate)

    def __init__(self, used, lab):
        self.used, self.lab = used, lab
        self.canvas = None

    def _canvas(self):
        if self.canvas is None:
            from PIL import Image, ImageDraw
            src = Image.open(os.path.join(SRC, '01-home-light.png')).convert('RGB')
            cv = Image.new('RGB', (3800, 800), (255, 255, 255))
            box = (770, self.BAND[0], 2934, self.BAND[1])
            cv.paste(src.crop(box), box[:2])
            d = ImageDraw.Draw(cv)
            for x0, y0, x1, y1 in self.PILLS:
                d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 5), fill=(255, 255, 255))
            self.canvas = cv
        return self.canvas

    def draw(self, c, f):
        from PIL import Image, ImageFilter
        cv = self._canvas()
        c.clear(hexc('#FFFFFF'))
        ease = lambda u: 1 - (1 - u) ** 2.4                     # moving at the cut, lands at rest
        u0 = HANDLE / (self.used + HANDLE)
        q = (ease(clamp((f + HANDLE) / (self.used + HANDLE))) - ease(u0)) / (1 - ease(u0))
        s0 = 0.85 * 1920 / (self.CARD[1] - 1851)               # Install..Operate = 85% of the frame
        sc = lerp(s0, 1.80, q)
        cx = lerp((1851 + self.CARD[1]) / 2, 2700, q)          # Commission centre -> Operate
        H = 420
        box = (cx - 960 / sc, 445 - H / 2 / sc, cx + 960 / sc, 445 + H / 2 / sc)
        out = cv.resize((1920, H), Image.LANCZOS, box=box)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=1))
        rgba = np.dstack([np.asarray(out), np.full((H, 1920), 255, np.uint8)])
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType), 0, 540 - H // 2)
        label(c, self.lab, f, (72, 1010))

    def fast(self, f):
        return False


# ================================================================== plates from Dolly with a label on top
class Over:
    def __init__(self, src, used, lab, offset=0, pos=(72, 1032), light=True):
        self.src, self.used, self.lab, self.offset, self.lpos, self.light = src, used, lab, offset, pos, light
        self.proc, self.pos = None, -1

    def frame(self, k):
        if self.proc is None or k != self.pos + 1:
            if self.proc:
                self.proc.kill()
            self.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(OUT, self.src), '-vf',
                                          f'select=gte(n\\,{k})', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'],
                                         stdout=subprocess.PIPE)
            self.pos = k - 1
        buf = self.proc.stdout.read(W * H * 4)
        self.pos += 1
        if len(buf) < W * H * 4:                  # past the source's last frame (handle only): hold it
            return self.last
        self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 4)
        return self.last

    def draw(self, c, f):
        k = int(max(0, round(f + HANDLE + self.offset)))
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray(self.frame(k)), colorType=skia.kRGBA_8888_ColorType), 0, 0)
        label(c, self.lab, f, self.lpos, light=self.light)

    def fast(self, f):
        return False


# ================================================================== v5.3 S22: one app, everywhere (28.00-30.50)
MIP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def _sk(a):
    a = np.ascontiguousarray(a)
    rgba = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], 2)
    return skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


def desk_screen(name, docs=False):
    """a light desktop capture, top 16:9 (no user row), downsampled once"""
    from PIL import Image
    im = np.asarray(Image.open(os.path.join(HERE, name)).convert('RGB')).copy()
    if docs:                                           # no 'Your personal space' row, no 'Edited by you' / Spaces
        cut0, cut1, sbw = 250, 326, 494
        h = im.shape[0]; dh = cut1 - cut0
        im[cut0:h - dh, :sbw] = im[cut1:h, :sbw]
        im[1130:, 560:3150] = 255
    im = im[:1813]
    return _sk(np.asarray(Image.fromarray(im).resize((1600, 900), Image.LANCZOS)))


def phone_screen(name):
    from PIL import Image
    im = Image.open(os.path.join(HERE, name)).convert('RGB').resize((660, 1434), Image.LANCZOS)
    return _sk(np.asarray(im))


def dev_shadow(c, w, h, r):
    for off, blur, a in ((26, 36, 0.17), (5, 7, 0.09)):
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#0E1014', a))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(10, off, w - 20, h), r, r), p)


def stroke_paint(col, wdt, a=1.0):
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(col, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(wdt); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def win_frame(c, w, im, kind):
    """flat window chrome around a capture. kind: web | windows | macos. Returns the height."""
    bar = {'web': 0.074, 'windows': 0.062, 'macos': 0.058}[kind] * w
    r = {'web': 12, 'windows': 8, 'macos': 11}[kind]
    ch = w * 9 / 16
    h = bar + ch
    dev_shadow(c, w, h, r)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), r, r)
    c.save(); c.clipRRect(rr, True)
    fp = skia.Paint(AntiAlias=True); fp.setColor4f(hexc({'web': '#F1F2F4', 'windows': '#F3F3F3', 'macos': '#ECEDEF'}[kind]))
    c.drawRect(skia.Rect.MakeWH(w, bar + 1), fp)
    c.drawImageRect(im, skia.Rect.MakeXYWH(0, bar, w, ch), MIP)
    lp = skia.Paint(AntiAlias=True); lp.setColor4f(hexc('#DADDE1')); c.drawRect(skia.Rect.MakeXYWH(0, bar - 0.6, w, 1.0), lp)
    cy = bar / 2
    if kind == 'web':
        sp = stroke_paint('#8A9099', bar * 0.045)
        for k, x in enumerate((bar * 0.55, bar * 1.05)):
            q = bar * 0.12
            path = skia.Path(); path.moveTo(x + q * 0.5, cy - q); path.lineTo(x - q * 0.5, cy); path.lineTo(x + q * 0.5, cy + q)
            if k == 1:
                path = skia.Path(); path.moveTo(x - q * 0.5, cy - q); path.lineTo(x + q * 0.5, cy); path.lineTo(x - q * 0.5, cy + q)
            c.drawPath(path, sp)
        x = bar * 1.6
        arc = skia.Path(); arc.addArc(skia.Rect.MakeXYWH(x - bar * 0.13, cy - bar * 0.13, bar * 0.26, bar * 0.26), -60, 300)
        c.drawPath(arc, sp)
        pw, ph = w * 0.46, bar * 0.58
        px, py = (w - pw) / 2, cy - ph / 2
        rrect(c, px, py, pw, ph, ph / 2, fill='#FFFFFF')
        rrect(c, px + 0.5, py + 0.5, pw - 1, ph - 1, ph / 2, stroke='#D9DCE0', sw=1.0)
        fs = dict(size=bar * 0.31, wght=500.0, track=-0.005, features=('cv11', 'ss03'))
        tw = text_width('omegastar.exowatt.com', fs)
        lx = w / 2 - tw / 2 - bar * 0.16
        lk = stroke_paint('#6B7079', bar * 0.035)
        c.drawRoundRect(skia.Rect.MakeXYWH(lx - bar * 0.09, cy - bar * 0.02, bar * 0.18, bar * 0.14), bar * 0.02, bar * 0.02, lk)
        a2 = skia.Path(); a2.addArc(skia.Rect.MakeXYWH(lx - bar * 0.055, cy - bar * 0.12, bar * 0.11, bar * 0.2), 180, 180)
        c.drawPath(a2, lk)
        draw_text(c, 'omegastar.exowatt.com', w / 2 + bar * 0.08, cy + bar * 0.11, fs, align='center', default_tone='#5C616A')
    elif kind == 'windows':
        ui_text(c, 'Omega Star', bar * 0.45, cy + bar * 0.14, bar * 0.36, 500, '#1F2328')
        bw = bar * 1.5
        g = bar * 0.15
        sp = stroke_paint('#2B2D31', max(0.9, bar * 0.03))
        x = w - bw * 0.5                                  # close
        c.drawLine(x - g, cy - g, x + g, cy + g, sp); c.drawLine(x - g, cy + g, x + g, cy - g, sp)
        x = w - bw * 1.5                                  # maximize
        c.drawRoundRect(skia.Rect.MakeXYWH(x - g, cy - g, 2 * g, 2 * g), g * 0.2, g * 0.2, sp)
        x = w - bw * 2.5                                  # minimize
        c.drawLine(x - g, cy, x + g, cy, sp)
    else:
        rr_ = bar * 0.21
        for k, col in enumerate(('#FF5F57', '#FEBC2E', '#28C840')):
            x = bar * 0.72 + k * bar * 0.68
            pp = skia.Paint(AntiAlias=True); pp.setColor4f(hexc(col)); c.drawCircle(x, cy, rr_, pp)
            c.drawCircle(x, cy, rr_ - 0.4, stroke_paint('#000000', 0.8, 0.12))
        ui_text(c, 'Omega Star', w / 2, cy + bar * 0.15, bar * 0.4, 600, '#4A4F57', align='center')
    c.restore()
    rrect(c, 0.5, 0.5, w - 1, h - 1, r, stroke='#CDD1D6', sw=1.0)
    return h


def iphone(c, h, im):
    w = h * 0.481
    r = w * 0.18
    dev_shadow(c, w, h, r)
    rrect(c, 0, 0, w, h, r, fill='#141518')
    rrect(c, 0.8, 0.8, w - 1.6, h - 1.6, r, stroke='#3B3E44', sw=1.6)
    b = w * 0.04
    sr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(b, b, w - 2 * b, h - 2 * b), r - b, r - b)
    c.save(); c.clipRRect(sr, True)
    c.drawImageRect(im, skia.Rect.MakeXYWH(b, b, w - 2 * b, h - 2 * b), MIP)
    c.restore()
    iw, ih = w * 0.29, h * 0.036
    rrect(c, w / 2 - iw / 2, b + h * 0.013, iw, ih, ih / 2, fill='#0A0A0C')
    return w


class Apps:
    """28.00-30.50: one app on every surface. Web, Windows, macOS, iPhone land one per beat (the camera pulls back
    as each lands), then a beat with all four. Each shows a different real light capture; flat chrome drawn here."""
    used = 150
    LAB = ['Web', 'Windows', 'macOS', 'iPhone']
    BASE = 760

    def __init__(self):
        self.ims = None
        ws = [540, 470, 470, 480 * 0.481]
        x, self.xs = 960 - (sum(ws) + 3 * 38) / 2, []
        for w in ws:
            self.xs.append((x, w)); x += w + 38

    def load(self):
        if self.ims is None:
            self.ims = [desk_screen('20-item-master-light.png'), desk_screen('90-docs-home-light.png', docs=True),
                        desk_screen('81-admin-home-light.png'), phone_screen('ios-02-procurement-dashboard.png')]
        return self.ims

    def cam(self, f):
        cx = [x + w / 2 for x, w in self.xs]
        K = [(cx[0] - 12, 600, 1.9), (cx[1], 604, 1.9), (cx[2], 604, 1.9), (cx[3], 560, 1.2), (960, 532, 0.93)]
        if f >= 120:
            a, b = K[4], (960, 530, 0.90)
            return [lerp(x, y, clamp((f - 120) / 60)) for x, y in zip(a, b)]
        t = max(f, -30) / 30
        i = int(clamp(math.floor(t), 0, 3)) if f >= 0 else 0
        u = in_out_cubic(clamp((f - 30 * i - 6) / 22)) if f >= 0 else 0.0
        drift = (f - 30 * i) * 0.25
        p = [lerp(x, y, u) for x, y in zip(K[i], K[i + 1])]
        p[0] += drift * (1 - u) if i < 3 else 0
        return p

    def draw(self, c, f):
        ims = self.load()
        ground(c)
        cx, cy, z = self.cam(f)
        c.save(); c.translate(960 - cx * z, 540 - cy * z); c.scale(z, z)
        for k, ((x, w), im) in enumerate(zip(self.xs, ims)):
            t = (f - (30 * k - 14)) / 20
            if t <= 0:
                continue
            e = out_back(clamp(t), 1.2)
            a = out_cubic(clamp(t * 1.8))
            c.save(); c.translate(x + w / 2, self.BASE + (1 - e) * 64); c.scale(0.96 + 0.04 * e, 0.96 + 0.04 * e)
            if a < 1:
                c.saveLayerAlpha(None, int(255 * a))
            if k < 3:
                hh = w * 9 / 16 + {0: 0.074, 1: 0.062, 2: 0.058}[k] * w
                c.translate(-w / 2, -hh)
                win_frame(c, w, im, ['web', 'windows', 'macos'][k])
            else:
                c.translate(-w / 2, -480)
                iphone(c, 480, im)
            if a < 1:
                c.restore()
            c.restore()
            la = out_cubic(clamp((f - (30 * k - 6)) / 12))
            if la > 0:
                ui_text(c, self.LAB[k], x + w / 2, self.BASE + 62 + (1 - la) * 10, 34, 600, 'ink2', align='center', alpha=la)
        c.restore()
        ha = out_cubic(clamp((f + 4) / 14))
        ui_text(c, 'One app.', 960, 142 + (1 - ha) * 14, 66, 660, 'ink', align='center', alpha=ha)

    def fast(self, f):
        return False


# ================================================================== end card
class End:
    """'The Operating System.' then, on the stop (local f120), the Exowatt mark + OmegaStar; fades out by the end."""
    used = 240

    def __init__(self, tl=120):
        self.tl, self.used = tl, tl + 120
        self.title = Slide('The Operating System.', tl)
        fs = font_spec(150, 680)
        cap = cap_height(150, 680)
        self.mark_h = cap * 1.18
        mark_w = self.mark_h * MARK_VIEW[0] / MARK_VIEW[1]
        gap = self.mark_h * 0.42
        ww = text_width('OmegaStar', fs)
        x0 = W / 2 - (mark_w + gap + ww) / 2
        self.base = 532 + cap / 2
        self.mx, self.my = x0 + mark_w / 2, self.base - cap / 2
        self.word = Block('OmegaStar', fs, (x0 + mark_w + gap, self.base), 'left', valign='baseline')
        self.m = dict(LOOK['motion'], stagger=2)

    def draw(self, c, f):
        hit = self.tl
        if f < hit:
            self.title.draw(c, f); return
        c.clear(hexc('#060708'))
        out = clamp((f - (self.used - 30)) / 28)
        c.save()
        push(c, f, hit, self.used, 0.025, W / 2, 532)
        if out > 0:
            lp = skia.Paint(); lp.setAlphaf(1 - smooth(out)); c.saveLayer(None, lp)
        e = out_expo((f - hit) / 10)
        draw_mark(c, self.mx, self.my, self.mark_h, lerp(0.0, 1.0, clamp((f - hit + 2) / 5)), lerp(18, 0, e), lerp(1.08, 1.0, e))
        draw_block_kinetic(c, self.word, f, self.m, hit + 2)
        if out > 0:
            c.restore()
        c.restore()

    def fast(self, f):
        return self.tl - 6 <= f <= self.tl + 18 or (self.title.fast(f) and f < self.tl)


class Hold:
    """temporary stand-in for fable's 3D part shot (rough cut only)"""
    def __init__(self, used):
        self.used = used

    def draw(self, c, f):
        c.clear(hexc('#060708'))
        ui_text(c, '[ 3D part shot: fable, landing ]', 960, 548, 30, 500, '#5C616A', align='center')

    def fast(self, f):
        return False


# ================================================================== shots
SHOTS = {
    'S01-slide-every-team': Slide('Every team built its own app.', 90),
    'S02-cards-arrive': Arrive(),
    'S03-same-field': Lines(),
    'S04-slide-one-record': Slide('One record.', 90),
    'S05-merge': Merge(),
    'S06-slide-add-your-app': Slide('Add your app.', 90),
    'S10-reuse': Reuse(),
    'S11-slide-one-login': Slide('One login. Every team.', 90),
    'S12-login': Login(),
    'S12-login-v3': Login(),
    'S16-chain': Chain(),
    'S15-slide-follow': Slide('Follow one part.', 90),
    'S16-zip-part': Over('P3D-part-hero.mp4', 150, 'Zip', offset=30),
    'S17-journey': Journey(),
    'S20-traced': Over('d-genealogy.mp4', 120, 'Traced'),
    'S21-end': End(),
    'S16-chain-v3': Chain(trace=True),
    'S22-one-app': Apps(),
    'S21-end-v3': End(90),
}


def render(shot, f):
    sh = SHOTS[shot]

    def one(ff):
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        sh.draw(c, ff)
        return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32)
    if sh.fast(f):
        n = 8
        acc = sum(one(f + ((k + 0.5) / n - 0.5) * 0.75) for k in range(n)) / n
    else:
        acc = one(f)
    return np.clip(acc + 0.5, 0, 255).astype(np.uint8)


def plate(shot):
    os.makedirs(OUT, exist_ok=True)
    sh = SHOTS[shot]
    n = sh.used + 2 * HANDLE
    path = os.path.join(OUT, shot + '.mp4')
    tmp = path + '.tmp.mp4'
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080',
                            '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', tmp],
                           stdin=subprocess.PIPE)
    for k in range(n):
        enc.stdin.write(render(shot, float(k - HANDLE)).tobytes())
    enc.stdin.close(); enc.wait()
    os.replace(tmp, path)
    print(shot, n, 'frames ->', path, flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        img_ = render(sys.argv[2], float(sys.argv[3]))
        skia.Image.fromarray(np.concatenate([img_, np.full(img_.shape[:2] + (1,), 255, np.uint8)], 2),
                             colorType=skia.kRGBA_8888_ColorType).save(sys.argv[4], skia.kPNG)
    elif mode == 'plate':
        for s in sys.argv[2:] or SHOTS:
            plate(s)
    elif mode == 'list':
        for k, v in SHOTS.items():
            print(k, v.used)
