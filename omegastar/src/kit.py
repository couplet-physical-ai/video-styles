"""kit.py: drawing kit for the Orb Cut Lite trailer graphics.

skia-python draws, uharfbuzz shapes (kerning + the app's Inter features), numpy averages sub-frames.
Everything is laid out in a 1920x1080 design space; SCALE=2 renders the same frame at 3840x2160.
"""
import os, re, json, math, functools
import numpy as np
import skia
import uharfbuzz as hb

SRC = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.join(SRC, 'specs')
FONT_DIR = os.path.join(SRC, 'fonts')
ASSET_DIR = os.path.join(SRC, 'assets')
W, H = 1920, 1080
SCALE = int(os.environ.get('SCALE', '1'))
OW, OH = W * SCALE, H * SCALE


def load_json(name):
    with open(os.path.join(SPECS, name)) as fh:
        return json.load(fh)


LOOK = load_json('look.json')
GRID = load_json('grid.json')
FPS = GRID['fps']
BEAT = FPS * 60.0 / GRID['bpm']          # frames per beat (30.0 at 120 BPM / 60 fps)


def beats(b):
    """beats -> frames (float)"""
    return b * BEAT


# ---------------------------------------------------------------- colour
def hexc(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color4f(r / 255, g / 255, b / 255, max(0.0, min(1.0, a)))


def tone(name):
    """A named colour from look.json (ink, secondary, agent, person0..5, ...) or a literal #hex."""
    if name.startswith('#'):
        return name
    return LOOK['colors'][name]


def paint(color, alpha=1.0, stroke=None, blur=0.0):
    p = skia.Paint(AntiAlias=True)
    p.setColor4f(hexc(tone(color), alpha))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
    if blur > 0.25:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def out_expo(t):
    t = clamp(t)
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)


def in_expo(t):
    t = clamp(t)
    return 0.0 if t <= 0 else 2 ** (10 * t - 10)


def in_out_expo(t):
    t = clamp(t)
    if t <= 0 or t >= 1:
        return t
    return 2 ** (20 * t - 10) / 2 if t < .5 else (2 - 2 ** (-20 * t + 10)) / 2


def out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def in_cubic(t):
    t = clamp(t)
    return t ** 3


def in_quad(t):
    t = clamp(t)
    return t * t


def in_out_sine(t):
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1) / 2


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- fonts + shaping
TTF = os.path.join(FONT_DIR, 'InterVariable.ttf')


def ensure_ttf():
    """skia cannot read woff2: convert the app's InterVariable.woff2 once (fontTools + brotli)."""
    if not os.path.exists(TTF):
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(FONT_DIR, 'InterVariable.woff2'))
        f.flavor = None
        f.save(TTF)


def _tag(s):
    return (ord(s[0]) << 24) | (ord(s[1]) << 16) | (ord(s[2]) << 8) | ord(s[3])


def opsz_for(size):
    # Inter's optical size axis runs 14 (text) .. 32 (display); everything in this film is display size
    return float(clamp(size, 14, 32))


@functools.lru_cache(None)
def sk_typeface(wght, opsz):
    ensure_ttf()
    tf = skia.Typeface.MakeFromFile(TTF)
    C = skia.FontArguments.VariationPosition.Coordinate
    coords = skia.FontArguments.VariationPosition.Coordinates([C(_tag('wght'), float(wght)), C(_tag('opsz'), float(opsz))])
    fa = skia.FontArguments()
    fa.setVariationDesignPosition(skia.FontArguments.VariationPosition(coords))
    return tf.makeClone(fa)


@functools.lru_cache(None)
def sk_font(size, wght, opsz):
    f = skia.Font(sk_typeface(wght, opsz), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    f.setLinearMetrics(True)
    return f


@functools.lru_cache(None)
def _hb(wght, opsz):
    ensure_ttf()
    face = hb.Face(hb.Blob.from_file_path(TTF))
    font = hb.Font(face)
    font.set_variations({'wght': float(wght), 'opsz': float(opsz)})
    return font, face.upem


@functools.lru_cache(8192)
def shape(text, wght, opsz, features):
    """-> ((gid, cluster_char_index, x_advance, x_offset, y_offset) ...), upem. Kerning on, app features on."""
    font, upem = _hb(wght, opsz)
    buf = hb.Buffer()
    buf.add_codepoints([ord(ch) for ch in text])
    buf.guess_segment_properties()
    feats = {'kern': True, 'liga': True, 'calt': True}
    for f in features:
        feats[f] = True
    hb.shape(font, buf, feats)
    out = tuple((i.codepoint, i.cluster, p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions))
    return out, upem


def font_spec(size, wght=None, track=None):
    t = LOOK['type']
    return dict(size=float(size), wght=float(wght if wght is not None else t['headline_wght']),
                track=float(track if track is not None else t['headline_track_em']),
                features=tuple(t['features']))


def cap_height(size, wght=600):
    m = sk_font(float(size), float(wght), opsz_for(size)).getMetrics()
    return m.fCapHeight if m.fCapHeight else size * 0.727


# ---------------------------------------------------------------- markup: "{agent:agents.}" colours a span
MARK_RE = re.compile(r'\{([a-z0-9#]+):([^}]*)\}')


def parse_markup(s, default_tone):
    plain, tones, i = [], [], 0
    for m in MARK_RE.finditer(s):
        for ch in s[i:m.start()]:
            plain.append(ch); tones.append(default_tone)
        for ch in m.group(2):
            plain.append(ch); tones.append(m.group(1))
        i = m.end()
    for ch in s[i:]:
        plain.append(ch); tones.append(default_tone)
    return ''.join(plain), tones


def strip_markup(s):
    return MARK_RE.sub(lambda m: m.group(2), s)


class Glyph:
    __slots__ = ('gid', 'x', 'y', 'adv', 'tone', 'word', 'ch')

    def __init__(self, gid, x, y, adv, tone_, word, ch):
        self.gid, self.x, self.y, self.adv, self.tone, self.word, self.ch = gid, x, y, adv, tone_, word, ch


def layout_line(markup, fs, default_tone='ink', word_offset=0):
    """Shape one line. Returns (glyphs, width, n_words). Glyph x is from the line's left edge."""
    plain, tones = parse_markup(markup, default_tone)
    size, wght, track = fs['size'], fs['wght'], fs['track']
    gl, upem = shape(plain, wght, opsz_for(size), fs['features'])
    k = size / upem
    # word index per character
    widx, w, prev_space = [], word_offset - 1, True
    for ch in plain:
        if ch.isspace():
            prev_space = True
            widx.append(-1)
        else:
            if prev_space:
                w += 1
            prev_space = False
            widx.append(w)
    out, x = [], 0.0
    for gid, cl, adv, xo, yo in gl:
        ch = plain[cl] if cl < len(plain) else ' '
        a = adv * k
        if not ch.isspace():
            out.append(Glyph(gid, x + xo * k, -yo * k, a, tones[cl], widx[cl], ch))
        x += a + track * size
    width = x - track * size if gl else 0.0
    n_words = (w - word_offset + 1)
    return out, width, n_words


def text_width(markup, fs):
    return layout_line(markup, fs)[1]


class Block:
    """A multi-line text block laid out around an anchor. lines split on '\\n'."""

    def __init__(self, markup, fs, anchor, align='center', line_height=1.04, default_tone='ink', valign='center'):
        self.fs = fs
        self.lines = []
        nwords = 0
        for ln in markup.split('\n'):
            g, w, n = layout_line(ln, fs, default_tone, nwords)
            self.lines.append((g, w))
            nwords += n
        self.n_words = nwords
        size = fs['size']
        ch = cap_height(size, fs['wght'])
        lh = size * line_height
        n = len(self.lines)
        total_h = ch + lh * (n - 1)
        ax, ay = anchor
        if valign == 'center':
            top = ay - total_h / 2
        elif valign == 'baseline':     # anchor y = first baseline
            top = ay - ch
        else:
            top = ay
        self.glyphs = []
        self.width = max(w for _, w in self.lines) if self.lines else 0
        for i, (g, w) in enumerate(self.lines):
            base = top + ch + i * lh
            x0 = ax - w / 2 if align == 'center' else ax - w if align == 'right' else ax
            for gg in g:
                self.glyphs.append(Glyph(gg.gid, x0 + gg.x, base + gg.y, gg.adv, gg.tone, gg.word, gg.ch))
        self.top, self.bottom = top, top + total_h
        xs = [g.x for g in self.glyphs] + [g.x + g.adv for g in self.glyphs]
        self.left, self.right = (min(xs), max(xs)) if xs else (ax, ax)
        self.cx, self.cy = (self.left + self.right) / 2, (self.top + self.bottom) / 2
        # per word bounds (for per-word transforms)
        self.words = {}
        for g in self.glyphs:
            b = self.words.setdefault(g.word, [1e9, 1e9, -1e9, -1e9])
            b[0] = min(b[0], g.x); b[2] = max(b[2], g.x + g.adv)
            b[1] = min(b[1], g.y - ch); b[3] = max(b[3], g.y)


def draw_glyphs(c, glyphs, fs, color_alpha=1.0, blur=0.0, tone_override=None):
    """Draw a set of glyphs (one run per tone)."""
    if not glyphs or color_alpha <= 0.002:
        return
    font = sk_font(fs['size'], fs['wght'], opsz_for(fs['size']))
    runs = {}
    for g in glyphs:
        runs.setdefault(tone_override or g.tone, []).append(g)
    for tn, gs in runs.items():
        b = skia.TextBlobBuilder()
        b.allocRunPos(font, [g.gid for g in gs], [skia.Point(g.x, g.y) for g in gs])
        c.drawTextBlob(b.make(), 0, 0, paint(tn, color_alpha, blur=blur))


def draw_text(c, markup, x, y, fs, align='left', alpha=1.0, default_tone='ink', blur=0.0):
    """Single line, baseline at y. Returns width."""
    g, w, _ = layout_line(markup, fs, default_tone)
    x0 = x - w / 2 if align == 'center' else x - w if align == 'right' else x
    moved = [Glyph(q.gid, x0 + q.x, y + q.y, q.adv, q.tone, q.word, q.ch) for q in g]
    draw_glyphs(c, moved, fs, alpha, blur)
    return w


def draw_tabular(c, s, x, y, fs, align='left', alpha=1.0, color='ink'):
    """Digits in fixed cells (a counting clock must not jitter). ':' and spaces keep their own width."""
    font = sk_font(fs['size'], fs['wght'], opsz_for(fs['size']))
    cell = max(font.measureText(d) for d in '0123456789')
    widths = [cell if ch.isdigit() else font.measureText(ch) for ch in s]
    total = sum(widths)
    x0 = x - total / 2 if align == 'center' else x - total if align == 'right' else x
    p = paint(color, alpha)
    for ch, wd in zip(s, widths):
        cw = font.measureText(ch)
        c.drawString(ch, x0 + (wd - cw) / 2, y, font, p)
        x0 += wd
    return total


# ---------------------------------------------------------------- kinetic words
def word_state(f, wi, m, size, enter_f0, exit_f0=None):
    """Per-word envelope: rise out of a soft blur with a small scale settle (expo-out), leave fast.
    Returns (alpha, dx_px, dy_px, scale, blur_px) or None when the word is not on screen."""
    t = (f - (enter_f0 + wi * m['stagger'])) / m['enter_frames']
    if t <= 0:
        return None
    p = out_expo(t)
    alpha = out_cubic(min(1.0, t * 1.7))
    dy = (1 - p) * m['rise_em'] * size
    sc = lerp(m['scale_from'], 1.0, p)
    blur = (1 - p) * m['blur_em'] * size
    dx = 0.0
    if exit_f0 is not None:
        te = (f - (exit_f0 + wi * m['exit_stagger'])) / m['exit_frames']
        if te >= 1:
            return None
        if te > 0:
            q = in_cubic(te)
            dirx, diry = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1)}[m['exit_dir']]
            dx += dirx * m['exit_dist_px'] * q
            dy += diry * m['exit_dist_px'] * q
            blur += m['exit_blur_em'] * size * smooth(te)
            alpha *= 1 - in_quad(te)
    return alpha, dx, dy, sc, blur


def block_envelope(block, f, m, enter_f0, exit_f0=None):
    env = 0.0
    for wi in block.words:
        st = word_state(f, wi, m, block.fs['size'], enter_f0, exit_f0)
        if st is not None:
            env = max(env, st[0])
    return env


def draw_block_kinetic(c, block, f, m, enter_f0, exit_f0=None, alpha_mul=1.0, tone_override=None, extra_blur=0.0):
    """Draw a Block with per-word rise/blur/settle and the fast exit."""
    size = block.fs['size']
    by_word = {}
    for g in block.glyphs:
        by_word.setdefault(g.word, []).append(g)
    for wi, gs in sorted(by_word.items()):
        st = word_state(f, wi, m, size, enter_f0, exit_f0)
        if st is None:
            continue
        a, dx, dy, sc, bl = st
        l, t, r, b = block.words[wi]
        cx, cy = (l + r) / 2, (t + b) / 2
        c.save()
        c.translate(dx, dy)
        c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy)
        draw_glyphs(c, gs, block.fs, a * alpha_mul, bl + extra_blur, tone_override)
        c.restore()


def push(c, f, f0, f1, amount, cx=W / 2, cy=H / 2):
    s = 1 + amount * clamp((f - f0) / max(1.0, f1 - f0))
    c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy)


def scrim(c, cx, cy, rx, ry, alpha):
    """A soft dark falloff behind words that sit over footage (no shape edge, never a box)."""
    if alpha <= 0.003:
        return
    c.save()
    c.translate(cx, cy); c.scale(rx, ry)
    shader = skia.GradientShader.MakeRadial(
        skia.Point(0, 0), 1.0,
        [skia.Color4f(0, 0, 0, alpha).toColor(), skia.Color4f(0, 0, 0, alpha * 0.82).toColor(),
         skia.Color4f(0, 0, 0, alpha * 0.35).toColor(), skia.Color4f(0, 0, 0, 0).toColor()],
        [0.0, 0.5, 0.78, 1.0])
    p = skia.Paint(AntiAlias=True, Shader=shader)
    c.drawCircle(0, 0, 1.0, p)
    c.restore()


# ---------------------------------------------------------------- Exowatt mark (official SVG, colour only here)
_keep = []


@functools.lru_cache(None)
def _svg(path):
    raw = open(path, 'rb').read()
    d = skia.Data.MakeWithCopy(raw)
    _keep.append(d)                       # SVGDOM needs the bytes alive
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(d))
    if dom is None:
        raise RuntimeError(f'could not parse {path}')
    return dom


MARK_PATH = os.path.join(ASSET_DIR, 'exowatt-mark.svg')
MARK_VIEW = (24.091, 24.0)


def draw_mark(c, cx, cy, size, alpha=1.0, blur=0.0, scale=1.0):
    """Exowatt colour mark centred at (cx, cy), `size` px tall."""
    if alpha <= 0.002:
        return
    dom = _svg(MARK_PATH)
    vw, vh = MARK_VIEW
    k = size / vh * scale
    c.save()
    lp = skia.Paint()
    lp.setAlphaf(clamp(alpha))
    if blur > 0.25:
        lp.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    c.saveLayer(None, lp)
    c.translate(cx - vw * k / 2, cy - vh * k / 2)
    c.scale(k, k)
    dom.setContainerSize(skia.Size(vw, vh))
    dom.render(c)
    c.restore()
    c.restore()


# ---------------------------------------------------------------- small shapes
def capsule(c, x0, x1, cy, h, color, alpha=1.0):
    if x1 - x0 <= 0.2:
        return
    r = min(h / 2, (x1 - x0) / 2)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, cy - h / 2, x1, cy + h / 2), r, r), paint(color, alpha))


def pointer(c, x, y, size, alpha=1.0, fill='ink', edge='ground'):
    """A plain arrow cursor with its tip at (x, y); size = height in px."""
    pts = [(0, 0), (0, 16.2), (4.1, 12.4), (6.9, 18.9), (9.4, 17.8), (6.7, 11.6), (12.0, 11.6)]
    k = size / 19.0
    path = skia.Path()
    path.moveTo(x + pts[0][0] * k, y + pts[0][1] * k)
    for px, py in pts[1:]:
        path.lineTo(x + px * k, y + py * k)
    path.close()
    e = paint(edge, alpha, stroke=max(2.0, size * 0.085))
    e.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(path, e)
    c.drawPath(path, paint(fill, alpha))
