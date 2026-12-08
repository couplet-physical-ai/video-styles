"""Shared drawing kit for the Graft launch film v8 (skia-python, 1920x1080, 60 fps, 125 BPM beat grid)."""
import math, random, functools
import numpy as np
import skia

W, H = 1920, 1080
FPS = 60
BEAT = FPS * 60 / 125.0          # 28.8 frames per beat (mk134, 125 BPM)
import os
ROOT = os.environ.get('GRAFT_FILM_ROOT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # expects ROOT/fonts and ROOT/assets

def hexc(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color4f(r / 255, g / 255, b / 255, max(0.0, min(1.0, a)))

PAPER, CARD, INK, GRAPH, BLACK, NIGHT = '#F4F1EB', '#FAF8F4', '#11110F', '#1D1C1A', '#050404', '#242421'
N_FG, N_FG2, N_FG3, N_LINE, N_LINE2 = '#F4F1EB', '#CFCAC3', '#B7B3AA', '#393935', '#666660'
D_FG, D_FG2, D_FG3, D_LINE, D_LINE2 = '#11110F', '#373934', '#53564E', '#CECAC0', '#969990'
SAGE = '#7FC48F'

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def out_cubic(t): t = clamp(t); return 1 - (1 - t) ** 3
def out_quart(t): t = clamp(t); return 1 - (1 - t) ** 4
def out_expo(t):
    t = clamp(t); return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)
def in_cubic(t): t = clamp(t); return t ** 3
def in_out_cubic(t):
    t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def in_out_sine(t): t = clamp(t); return -(math.cos(math.pi * t) - 1) / 2
def out_back(t, s=1.4):
    t = clamp(t); t -= 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t

def prog(f, start_f, dur_f):
    if dur_f <= 0: return 1.0 if f >= start_f else 0.0
    return clamp((f - start_f) / dur_f)

def B(b):  # film beat -> film frame (float)
    return b * BEAT

# ---------------------------------------------------------------- fonts
@functools.lru_cache(None)
def face(name, wght):
    tf = skia.Typeface.MakeFromFile(f'{ROOT}/fonts/{name}.ttf')
    coord = skia.FontArguments.VariationPosition.Coordinate(0x77676874, float(wght))
    vp = skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([coord]))
    fa = skia.FontArguments()
    fa.setVariationDesignPosition(vp)
    return tf.makeClone(fa)

@functools.lru_cache(None)
def font(name, size, wght):
    f = skia.Font(face(name, wght), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    f.setLinearMetrics(True)
    return f

def _glyphs(s, name, size, wght, track):
    f = font(name, size, wght)
    gl = f.textToGlyphs(s)
    adv = f.getWidths(gl)
    xs, x = [], 0.0
    for a in adv:
        xs.append(x); x += a + track * size
    width = x - track * size if gl else 0
    return f, gl, xs, width

def text_width(s, name='inter', size=72, wght=500, track=-0.045):
    return _glyphs(s, name, size, wght, track)[3]

def text(c, s, x, y, size, color, name='inter', wght=500, track=-0.045, align='left', alpha=1.0):
    """Draw s with its baseline at y. Returns width."""
    f, gl, xs, width = _glyphs(s, name, size, wght, track)
    if align == 'center': x -= width / 2
    elif align == 'right': x -= width
    if not gl: return 0
    pts = [skia.Point(x + xx, y) for xx in xs]
    blob = skia.TextBlob.MakeFromPosText(s, pts, f)
    p = skia.Paint(AntiAlias=True, Color4f=color if isinstance(color, skia.Color4f) else hexc(color, alpha))
    if isinstance(color, skia.Color4f) and alpha < 1:
        cc = color; p.setColor4f(skia.Color4f(cc.fR, cc.fG, cc.fB, cc.fA * alpha))
    c.drawTextBlob(blob, 0, 0, p)
    return width

def cap_height(name, size, wght=500):
    m = font(name, size, wght).getMetrics()
    return m.fCapHeight if m.fCapHeight else size * 0.72

def rise_text(c, s, x, y, size, color, f, land_f, name='inter', wght=500, track=-0.045, align='left',
              dur=8, rise=0.55, pre=6):
    """Kinetic word: rises into a mask and lands on land_f (film frame). Draw nothing before."""
    t = (f - (land_f - pre)) / dur
    if t <= 0: return 0
    e = out_cubic(t)
    w = text_width(s, name, size, wght, track)
    x0 = x - (w / 2 if align == 'center' else w if align == 'right' else 0)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0 - size * 0.2, y - size * 1.05, x0 + w + size * 0.3, y + size * 0.3))
    text(c, s, x0, y + (1 - e) * size * rise * 1.9, size, color, name, wght, track, 'left')
    c.restore()
    return w

# ---------------------------------------------------------------- primitives
def paint(color, alpha=1.0, stroke=None, aa=True):
    p = skia.Paint(AntiAlias=aa)
    col = hexc(color, alpha) if isinstance(color, str) else color
    p.setColor4f(col)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
    return p

def rect(c, x, y, w, h, color, alpha=1.0, stroke=None):
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(color, alpha, stroke))

def line(c, x0, y0, x1, y1, color, alpha=1.0, wdt=2):
    p = paint(color, alpha, wdt); p.setStrokeCap(skia.Paint.kButt_Cap)
    c.drawLine(x0, y0, x1, y1, p)

def hline_draw(c, x0, x1, y, color, t, alpha=1.0, wdt=2):
    t = clamp(t)
    if t <= 0: return
    line(c, x0, y, lerp(x0, x1, t), y, color, alpha, wdt)

def circle(c, x, y, r, color, alpha=1.0, stroke=None):
    c.drawCircle(x, y, r, paint(color, alpha, stroke))

def arc(c, x, y, r, start_deg, sweep_deg, color, alpha=1.0, wdt=2):
    p = paint(color, alpha, wdt)
    c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), start_deg, sweep_deg, False, p)

def brackets(c, l, t, r, b, color, prog_, arm=32, wdt=2, alpha=1.0):
    """Four L corners whose arms grow with prog_ (0..1)."""
    a = arm * out_cubic(prog_)
    if a <= 0.5: return
    p = paint(color, alpha, wdt); p.setStrokeCap(skia.Paint.kSquare_Cap)
    for (x, y, sx, sy) in ((l, t, 1, 1), (r, t, -1, 1), (l, b, 1, -1), (r, b, -1, -1)):
        c.drawLine(x, y, x + sx * a, y, p)
        c.drawLine(x, y, x, y + sy * a, p)

def boxed_label(c, s, x, y, color, line_color, size=26, alpha=1.0, pad_x=14, pad_y=9, square=True, align='left'):
    """Mono uppercase stamp. (x, y) = left/centre of box. Returns box rect."""
    w = text_width(s, 'mono', size, 500, 0.08)
    capw = cap_height('mono', size, 500)
    sq = 12 if square else 0
    gap = 14 if square else 0
    bw = pad_x * 2 + sq + gap + w
    bh = capw + pad_y * 2 + 6
    if align == 'center': x -= bw / 2
    c.drawRect(skia.Rect.MakeXYWH(x, y - bh / 2, bw, bh), paint(line_color, alpha, 2))
    if square:
        c.drawRect(skia.Rect.MakeXYWH(x + pad_x, y - 6, 12, 12), paint(color, alpha, 2))
    text(c, s, x + pad_x + sq + gap, y + capw / 2, size, color, 'mono', 500, 0.08, alpha=alpha)
    return (x, y - bh / 2, bw, bh)

def elbow(c, x0, y0, x1, y1, color, t, wdt=2, alpha=1.0, horizontal_first=False):
    """Draw an elbow connector from (x0,y0) to (x1,y1), growing with t; outlined 6px square at the far end."""
    t = clamp(t)
    if t <= 0: return
    if horizontal_first:
        segs = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))]
    else:
        segs = [((x0, y0), (x0, y1)), ((x0, y1), (x1, y1))]
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    tot = sum(L) or 1
    d = tot * out_cubic(t)
    p = paint(color, alpha, wdt)
    for (a, b), l in zip(segs, L):
        if d <= 0: break
        k = min(1, d / l) if l else 1
        c.drawLine(a[0], a[1], lerp(a[0], b[0], k), lerp(a[1], b[1], k), p)
        d -= l
    if t >= 0.98:
        c.drawRect(skia.Rect.MakeXYWH(x0 - 4, y0 - 4, 8, 8), paint(color, alpha, 2))

# ---------------------------------------------------------------- graft mark / lockup (SVG)
MARK_SVG = open(f'{ROOT}/assets/graft-mark-dark.svg').read()
LOCKUP_SVG = open(f'{ROOT}/assets/graft-lockup-dark.svg').read()

_keep = []
@functools.lru_cache(None)
def _svg(src):
    d = skia.Data.MakeWithCopy(src.encode())
    _keep.append(d)
    return skia.SVGDOM.MakeFromStream(skia.MemoryStream(d))

def svg_variant(src, ivory=None, sage=None):
    s = src
    if ivory: s = s.replace('#F4F1EA', ivory)
    if sage: s = s.replace('#7FC48F', sage)
    return s

def draw_svg(c, src, x, y, size_w, native_w, alpha=1.0):
    dom = _svg(src)
    c.save()
    c.translate(x, y)
    sc = size_w / native_w
    c.scale(sc, sc)
    if alpha < 1:
        c.saveLayerAlpha(None, int(255 * alpha))
        dom.render(c)
        c.restore()
    else:
        dom.render(c)
    c.restore()

def mark(c, cx, cy, size, alpha=1.0, ivory=None, sage=None):
    """Graft mark centred at (cx, cy), drawn `size` px wide (128-unit viewBox)."""
    src = svg_variant(MARK_SVG, ivory, sage)
    draw_svg(c, src, cx - size / 2, cy - size / 2, size, 128.0, alpha)

# ---------------------------------------------------------------- ambient backgrounds
_rng = random.Random(7)
DIG = [[_rng.randrange(10) for _ in range(200)] for _ in range(80)]

def digit_field(c, f, color, base_alpha=0.10, pitch=30, size=18, drift=0.25, wave=0.6, region=None):
    """Drifting mono digit field with a slow brightness wave (alive but calm)."""
    fnt = font('mono', size, 400)
    yoff = (f * drift) % pitch
    cols = W // pitch + 2
    rows = H // pitch + 3
    for r in range(rows):
        y = r * pitch - yoff + size
        ri = (r + int(f * drift) // pitch) % 80
        # wave brightness per column chunk, blobs moving right
        s_parts = []
        for col in range(cols):
            s_parts.append(str(DIG[ri][(col + ri * 3) % 200]))
        for col in range(cols):
            x = col * pitch + 6
            if region and not (region[0] <= x <= region[2] and region[1] <= y <= region[3]):
                continue
            w = 0.5 + 0.5 * math.sin(col * 0.21 + r * 0.13 - f * 0.035 * wave) * math.sin(r * 0.09 - col * 0.05 + f * 0.02)
            a = base_alpha * (0.35 + 0.65 * max(0, w))
            if a < 0.012: continue
            p = paint(color, a)
            c.drawString(s_parts[col], x, y, fnt, p)

def scan_line(c, f, period_f, x0, x1, y0, y1, color, alpha=0.35, vertical=True):
    t = (f % period_f) / period_f
    if vertical:
        x = lerp(x0, x1, t); line(c, x, y0, x, y1, color, alpha, 1)
    else:
        y = lerp(y0, y1, t); line(c, x0, y, x1, y, color, alpha, 1)

def push(c, f, total_f, amount=0.025, cx=W / 2, cy=H / 2):
    s = 1 + amount * clamp(f / max(1, total_f))
    c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy)

def whip(c, f_local, total_f, n=5, dist=1400, direction=-1):
    """Content slides out fast in the last n frames."""
    k = f_local - (total_f - n)
    if k <= 0: return 1.0
    t = clamp(k / n)
    c.translate(direction * dist * in_cubic(t), 0)
    return 1 - t * 0.6

def slam(f_local, n=8):
    """0..1 entry progress already mid-motion on frame 0 (starts at 0.35)."""
    return out_cubic(0.35 + 0.65 * clamp(f_local / n))
