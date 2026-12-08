"""look.py: OmegaStar v5 look test plates (opus). Skia + the OCL-trailer kit (Inter, kinetic slide type).

  python look.py still <shot> <local_frame> <out.png>
  python look.py plate <shot> [<shot> ...]      -> ../plates/<shot>.mp4 (60 fps, 30 f handles each end, CRF 12, BT.709)
  python look.py list

Grid: 120 BPM at 60 fps (beat = 30 f). Shots (used frames): A slide 120, B apps 150, C slide 120, D drift 150,
E slide 120, F record 150, G slide 90, H new app 180  -> 1080 f = 18.0 s.
"""
import os, sys, math, subprocess, functools
import numpy as np
import skia
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'plates')
HANDLE = 30

# ------------------------------------------------------------------ palette (OmegaStar light UI)
UI = dict(desk='#E9EAEC', card='#FFFFFF', line='#E3E5E8', line2='#D5D8DD', ink='#16181C', ink2='#3F444C',
          muted='#6B7079', faint='#9AA0A8', field='#FAFAFB',
          red='#E5484D', red_fill='#FDECEC', red_ink='#B4232A',
          green='#2F9E62', green_fill='#E8F6EE', green_ink='#1D7A48')

MONO = os.path.join(HERE, 'fonts', 'JetBrainsMono-latin.ttf')


@functools.lru_cache(None)
def mono(size, wght=500):
    tf = skia.Typeface.MakeFromFile(MONO)
    f = skia.Font(tf, size)
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone)
    return f


def ui_text(c, s, x, y, size, wght=500, color='ink', align='left', alpha=1.0, track=-0.01):
    fs = dict(size=float(size), wght=float(wght), track=float(track), features=('cv11', 'ss03'))
    return draw_text(c, s, x, y, fs, align=align, alpha=alpha, default_tone=UI.get(color, color))


def mono_text(c, s, x, y, size, color='ink', alpha=1.0, wght=500):
    f = mono(size)
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(UI.get(color, color), alpha))
    c.drawString(s, x, y, f, p)
    return f.measureText(s)


def rrect(c, x, y, w, h, r, fill=None, stroke=None, sw=1.0, alpha=1.0, shadow=0.0):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    if shadow > 0:
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#1A1D22', 0.10 * shadow * alpha))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 10, w, h), r, r), p)
        p2 = skia.Paint(AntiAlias=True); p2.setColor4f(hexc('#1A1D22', 0.06 * shadow * alpha))
        p2.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 1.5, w, h), r, r), p2)
    if fill:
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(UI.get(fill, fill), alpha)); c.drawRRect(rr, p)
    if stroke:
        p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(UI.get(stroke, stroke), alpha))
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw); c.drawRRect(rr, p)


def mix(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]; cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02X%02X%02X' % tuple(int(round(x + (y - x) * clamp(t))) for x, y in zip(ca, cb))


# ------------------------------------------------------------------ the record every app keeps
FIELDS = [('Unit', 'P3-QRSIM-0001'), ('Part', 'P3-QRSIM-KIT-PCU'), ('Serial', 'QRS1-E280-6894-0001-00A0'),
          ('Revision', 'C')]
APPS = {
    'ExoTree': ('Engineering', '#5B8DEF'),
    'Mini MES': ('Manufacturing', '#E3A33B'),
    'ExoLog': ('Field service', '#4BB3A8'),
    'Quality': ('New app', '#8E7BEF'),
}


def field_row(c, x, y, w, s, label, value, state=0.0, tone='red', tag=None, tag_a=0.0, value_override=None, flip=0.0):
    """One labelled field. state 0..1 blends neutral -> tinted (red copy / green reused)."""
    lw = 170 * s
    ui_text(c, label, x, y + 37 * s, 25 * s, 520, 'muted')
    bx, bw, bh = x + lw, w - lw, 56 * s
    border = mix(UI['line2'], UI[tone], state); fill = mix(UI['field'], UI[tone + '_fill'], state)
    rrect(c, bx, y, bw, bh, 9 * s, fill=fill)
    rrect(c, bx + 0.5, y + 0.5, bw - 1, bh - 1, 9 * s, stroke=border, sw=1 + 1.0 * state)
    v = value_override if value_override is not None else value
    vy = y + 37.5 * s
    if flip > 0 and value_override is not None and flip < 1:
        # old value slides up and out, new value rises in (a quick, product-like state change)
        e = out_cubic(flip)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(bx, y, bw, bh))
        mono_text(c, value, bx + 18 * s, vy - 30 * s * e, 28 * s, 'ink', 1 - e)
        mono_text(c, v, bx + 18 * s, vy + 30 * s * (1 - e), 28 * s, UI['red_ink'], e)
        c.restore()
    else:
        mono_text(c, v, bx + 18 * s, vy, 28 * s, UI['red_ink'] if (value_override is not None and flip >= 1) else 'ink')
    if tag and tag_a > 0:
        tsz = 22 * s
        fs = dict(size=float(tsz), wght=600.0, track=-0.005, features=('cv11', 'ss03'))
        tw = text_width(tag, fs)
        tx = bx + bw - tw - 34 * s
        rrect(c, tx - 12 * s, y + 12 * s, tw + 24 * s, 32 * s, 16 * s, fill=UI[tone], alpha=tag_a)
        draw_text(c, tag, tx, y + 35 * s, fs, alpha=tag_a, default_tone='#FFFFFF')


def window(c, x, y, w, app, s=1.0, red=0.0, tags=0.0, alpha=1.0, drift=None, green=None, rows=FIELDS, h=None):
    """A clean light-mode app window. red: 0..1 copies state. drift: (flip 0..1). green: per-field 0..1 list."""
    sub, dot = APPS[app]
    hh = h or (88 * s + len(rows) * 74 * s + 26 * s)
    if alpha < 1:
        c.saveLayerAlpha(None, int(255 * alpha))
    rrect(c, x, y, w, hh, 16 * s, fill='card', shadow=1.0)
    rrect(c, x + 0.5, y + 0.5, w - 1, hh - 1, 16 * s, stroke='line', sw=1.0)
    # title bar: app mark dot, name, team
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc(dot))
    c.drawRoundRect(skia.Rect.MakeXYWH(x + 26 * s, y + 24 * s, 30 * s, 30 * s), 8 * s, 8 * s, p)
    nw = ui_text(c, app, x + 70 * s, y + 49 * s, 29 * s, 640, 'ink')
    ui_text(c, sub, x + 70 * s + nw + 14 * s, y + 49 * s, 24 * s, 500, 'faint')
    lp = skia.Paint(); lp.setColor4f(hexc(UI['line'])); c.drawRect(skia.Rect.MakeXYWH(x, y + 76 * s, w, 1.0), lp)
    fy = y + 100 * s
    for i, (lab, val) in enumerate(rows):
        st, tone, tag, ta, vo, fl = red, 'red', 'copy', tags, None, 0.0
        if green is not None:
            st, tone, tag, ta = green[i], 'green', 'from OmegaStar', green[i]
        if drift is not None and lab == 'Revision':
            vo, fl, tag, ta, st = 'B', drift, 'out of date', max(ta, out_cubic(drift)), max(st, 1.0)
        field_row(c, x + 26 * s, fy, w - 52 * s, s, lab, val, st, tone, tag, ta, vo, fl)
        fy += 74 * s
    if alpha < 1:
        c.restore()
    return hh


def arrive(f, f0, dur=14):
    """window arrival: fade + 24 px rise + slight scale settle (expo-out), on the beat"""
    t = (f - f0) / dur
    if t <= 0:
        return None
    e = out_expo(t)
    return clamp(t * 1.6), (1 - e) * 26, lerp(0.985, 1.0, e)


def with_arrival(c, f, f0, cx, cy, fn):
    st = arrive(f, f0)
    if st is None:
        return
    a, dy, sc = st
    c.save(); c.translate(0, dy); c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy)
    fn(a)
    c.restore()


def desk(c):
    c.clear(hexc(UI['desk']))


def cam(c, f, n, amount, cx, cy):
    s = 1 + amount * in_out_sine(clamp(f / n))
    c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy)


# ------------------------------------------------------------------ shots
class Slide:
    def __init__(self, text, used, size=128):
        self.used, self.text = used, text
        fs = font_spec(size, 680)
        lines = text.split('\n')
        cap = cap_height(size, 680)
        lh = size * 1.12
        top = 540 - (cap + lh * (len(lines) - 1)) / 2
        self.block = Block(text, fs, (W / 2, top + cap), 'center', line_height=1.12, valign='baseline')
        self.m = dict(LOOK['motion'], exit_frames=6, exit_stagger=0, stagger=2)
        self.t0, self.ex = -3, used - 6

    def draw(self, c, f):
        c.clear(hexc('#060708'))
        c.save(); push(c, f, self.t0, self.used, 0.02, W / 2, 540)
        draw_block_kinetic(c, self.block, f, self.m, self.t0, self.ex)
        c.restore()

    def fast(self, f):
        return -4 <= f <= 2 * self.block.n_words + 10 or f >= self.ex - 1


GRID4 = [('ExoTree', 60, 60), ('Mini MES', 980, 60), ('ExoLog', 60, 570), ('Sheet', 980, 570)]


def sheet_window(c, x, y, w, s, red, tags):
    """A spreadsheet holding the same row: Parts.xlsx"""
    hh = 88 * s + 4 * 74 * s + 26 * s
    rrect(c, x, y, w, hh, 16 * s, fill='card', shadow=1.0)
    rrect(c, x + 0.5, y + 0.5, w - 1, hh - 1, 16 * s, stroke='line', sw=1.0)
    p = skia.Paint(AntiAlias=True); p.setColor4f(hexc('#3FA66B'))
    c.drawRoundRect(skia.Rect.MakeXYWH(x + 26 * s, y + 24 * s, 30 * s, 30 * s), 8 * s, 8 * s, p)
    nw = ui_text(c, 'Parts.xlsx', x + 70 * s, y + 49 * s, 29 * s, 640, 'ink')
    ui_text(c, 'Shared spreadsheet', x + 70 * s + nw + 14 * s, y + 49 * s, 24 * s, 500, 'faint')
    lp = skia.Paint(); lp.setColor4f(hexc(UI['line'])); c.drawRect(skia.Rect.MakeXYWH(x, y + 76 * s, w, 1.0), lp)
    # grid: header row + 3 data rows, our row is row 2
    cols = [('Part', 300), ('Serial', 360), ('Rev', 168)]
    gx, gy, rh = x + 26 * s, y + 100 * s, 62 * s
    gw = sum(cw for _, cw in cols) * s
    hdr = skia.Paint(); hdr.setColor4f(hexc('#F3F4F6'))
    c.drawRect(skia.Rect.MakeXYWH(gx, gy, gw, rh), hdr)
    rows = [['P3-QRSIM-KIT-PCU', 'QRS1-E280-6894-0001-00A0', 'C'],
            ['P3-QRSIM-KIT-HARNESS', 'QRS1-E280-6894-0001-00A1', 'C'],
            ['P3-QRSIM-KIT-TESS', 'QRS1-E280-6894-0001-00A2', 'C']]
    cx = gx
    for name, cw in cols:
        ui_text(c, name, cx + 12 * s, gy + 40 * s, 24 * s, 600, 'ink2')
        cx += cw * s
    for ri, row in enumerate(rows):
        ry = gy + rh * (ri + 1)
        if ri == 0 and red > 0:
            rrect(c, gx, ry, gw, rh, 4 * s, fill=mix('#FFFFFF', UI['red_fill'], red))
            rrect(c, gx + 0.5, ry + 0.5, gw - 1, rh - 1, 4 * s, stroke=mix(UI['line2'], UI['red'], red), sw=1 + red)
        cx = gx
        for (name, cw), v in zip(cols, row):
            pp = skia.Paint(AntiAlias=True); pp.setColor4f(hexc(UI['ink'] if ri == 0 else UI['muted']))
            c.drawString(v, cx + 12 * s, ry + 40 * s, mono(23 * s), pp)
            cx += cw * s
    gp = skia.Paint(AntiAlias=True); gp.setColor4f(hexc(UI['line'])); gp.setStyle(skia.Paint.kStroke_Style); gp.setStrokeWidth(1)
    for ri in range(5):
        c.drawLine(gx, gy + rh * ri, gx + gw, gy + rh * ri, gp)
    cx = gx
    for _, cw in cols + [('', 0)]:
        c.drawLine(cx, gy, cx, gy + rh * 4, gp); cx += cw * s
    if tags > 0:
        fs = dict(size=22.0 * s, wght=600.0, track=-0.005, features=('cv11', 'ss03'))
        tw = text_width('copy', fs)
        tx, ty = gx + gw - tw - 22 * s, gy + rh + 15 * s
        rrect(c, tx - 12 * s, ty, tw + 24 * s, 32 * s, 16 * s, fill=UI['red'], alpha=tags)
        draw_text(c, 'copy', tx, ty + 23 * s, fs, alpha=tags, default_tone='#FFFFFF')
    return hh


class Apps:
    """B: four teams' apps arrive one per beat; once a second copy exists, the repeated fields light red."""
    used = 150

    def draw(self, c, f):
        desk(c)
        c.save(); cam(c, f, self.used + HANDLE, 0.04, W / 2, 540)
        red = out_cubic((f - 30) / 10)                  # second app lands on beat 1: every copy turns red together
        for i, (app, x, y) in enumerate(GRID4):
            f0 = i * 30
            w = 880
            def draw_one(a, app=app, x=x, y=y, i=i):
                r = red if f >= 30 else 0.0
                if app == 'Sheet':
                    c.saveLayerAlpha(None, int(255 * a)); sheet_window(c, x, y, w, 1.0, r, r); c.restore()
                else:
                    window(c, x, y, w, app, 1.0, red=r, tags=r, alpha=a)
            with_arrival(c, f, f0, x + w / 2, y + 225, draw_one)
        c.restore()

    def fast(self, f):
        return False


class Drift:
    """D: two copies side by side; on beat 2 one app's revision changes to B and no longer matches."""
    used = 150

    def draw(self, c, f):
        desk(c)
        c.save(); cam(c, f, self.used + HANDLE, 0.05, 1440, 790)
        s = 1.0
        window(c, 60, 335, 880, 'ExoTree', s, red=1.0, tags=1.0)
        window(c, 980, 335, 880, 'ExoLog', s, red=1.0, tags=1.0, drift=clamp((f - 30) / 12))
        c.restore()

    def fast(self, f):
        return False


class Record:
    """F: the one record, real ExoTree Genealogy at 1:1 source pixels (DPR 2), slow push onto 'What is inside'."""
    used = 150
    _img = None

    def draw(self, c, f):
        if Record._img is None:
            Record._img = skia.Image.open(os.path.join(HERE, '43-exotree-genealogy-light.png'))
        c.clear(hexc('#FFFFFF'))
        c.save(); cam(c, f, self.used + HANDLE, 0.06, 560, 560)
        X0, Y0 = 500, 14                               # 1:1 source pixels (DPR 2): body text ~26 px on the frame
        c.drawImageRect(Record._img, skia.Rect.MakeXYWH(X0, Y0, 1920, 1080), skia.Rect.MakeXYWH(0, 0, 1920, 1080),
                        skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        wp = skia.Paint(); wp.setColor4f(hexc('#FFFFFF'))   # the right-hand summary line would be cut by the frame edge
        c.drawRect(skia.Rect.MakeLTRB(2150 - X0, 495 - Y0, 1920, 532 - Y0), wp)
        g = out_cubic((f - 60) / 12)                   # beat 2: the same serial the apps copied, here once
        if g > 0:
            x, y, w, h = 586 - X0, 552 - Y0, 1012, 66
            c.save()
            fill = skia.Paint(AntiAlias=True); fill.setColor4f(hexc(UI['green_fill'], 0.85 * g))
            fill.setBlendMode(skia.BlendMode.kMultiply)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 10, 10), fill)
            rrect(c, x + 1, y + 1, w - 2, h - 2, 10, stroke='green', sw=2.0, alpha=g)
            c.restore()
        c.restore()

    def fast(self, f):
        return False


class NewApp:
    """H: a new app arrives and its fields fill from the one record, green, one per eighth."""
    used = 150

    def draw(self, c, f):
        desk(c)
        c.save(); cam(c, f, self.used + HANDLE, 0.035, W / 2, 540)
        s = 1.18
        w = 1160
        h = 88 * s + 4 * 74 * s + 26 * s
        x, y = (W - w) / 2, (1080 - h) / 2
        g = [out_cubic((f - (30 + 15 * i)) / 10) for i in range(4)]
        with_arrival(c, f, 0, x + w / 2, y + h / 2, lambda a: window(c, x, y, w, 'Quality', s, alpha=a, green=g))
        c.restore()

    def fast(self, f):
        return False


SHOTS = {
    'A-slide-every-team': Slide('Every team at Exowatt\nbuilt its own app.', 120),
    'B-apps-copies': Apps(),
    'C-slide-own-copy': Slide('Each one keeps its own copy\nof the same part.', 120),
    'D-drift': Drift(),
    'E-slide-one-record': Slide('OmegaStar keeps one record\nfor all of Exowatt.', 120),
    'F-record': Record(),
    'G-slide-reuse': Slide('New apps reuse the same fields.', 90),
    'H-new-app': NewApp(),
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
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080',
                            '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', path],
                           stdin=subprocess.PIPE)
    for k in range(n):
        enc.stdin.write(render(shot, float(k - HANDLE)).tobytes())
    enc.stdin.close(); enc.wait()
    print(shot, n, 'frames ->', path, flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        img = render(sys.argv[2], float(sys.argv[3]))
        skia.Image.fromarray(np.concatenate([img, np.full(img.shape[:2] + (1,), 255, np.uint8)], 2),
                             colorType=skia.kRGBA_8888_ColorType).save(sys.argv[4], skia.kPNG)
    elif mode == 'plate':
        for s in sys.argv[2:] or SHOTS:
            plate(s)
    elif mode == 'list':
        for k, v in SHOTS.items():
            print(k, v.used)
