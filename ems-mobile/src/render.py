#!/usr/bin/env python3
"""Device-trailer plate renderer: 2.5D device + kinetic type, numpy/cv2.
Renders one plate (a shot) to an mp4 at 1920x1080@60. The edit happens in Orb Cut Lite."""
import math, os, subprocess, sys, collections
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 60
F = 1920 * 1.15                    # focal length in px
ROOT = os.environ.get('TRAILER_ROOT', os.path.abspath('work'))   # cfr/ captures in, plates/ out
CFR = f'{ROOT}/cfr'
FONT = '/System/Library/Fonts/HelveticaNeue.ttc'
FI = {'regular': 0, 'bold': 1, 'medium': 10, 'light': 7, 'condblack': 9}

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def e_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def e_out5(x): x = clamp(x); return 1 - (1 - x) ** 5
def e_in(x): x = clamp(x); return x ** 3
def e_io(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def e_expo_out(x): x = clamp(x); return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def e_expo_in(x): x = clamp(x); return 0 if x <= 0 else 2 ** (10 * x - 10)
def e_expo_io(x):
    x = clamp(x)
    if x <= 0 or x >= 1: return x
    return 2 ** (20 * x - 10) / 2 if x < .5 else (2 - 2 ** (-20 * x + 10)) / 2
def lerp(a, b, k): return a + (b - a) * k
def key(t, pts, ease=e_io):
    """pts: [(t, v), ...] piecewise; ease per segment (callable or list)."""
    if t <= pts[0][0]: return pts[0][1]
    for i in range(len(pts) - 1):
        t0, v0 = pts[i]; t1, v1 = pts[i + 1]
        if t <= t1:
            e = ease[i] if isinstance(ease, (list, tuple)) else ease
            k = e((t - t0) / max(t1 - t0, 1e-9))
            if isinstance(v0, (tuple, list)):
                return tuple(lerp(a, b, k) for a, b in zip(v0, v1))
            return lerp(v0, v1, k)
    return pts[-1][1]

# ---------------------------------------------------------------- sources
class Src:
    """Sequential CFR 60 fps reader of a capture, with a small frame cache."""
    def __init__(self, name, scale=1.0):
        self.path = f'{CFR}/{name}.mp4'
        info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                               'stream=width,height', '-of', 'csv=p=0', self.path],
                              capture_output=True, text=True).stdout.strip().split(',')
        self.w0, self.h0 = int(info[0]), int(info[1])
        self.w, self.h = int(self.w0 * scale) // 2 * 2, int(self.h0 * scale) // 2 * 2
        self.proc = None; self.idx = -1; self.start = 0
        self.cache = collections.OrderedDict()
    def _open(self, idx):
        if self.proc: self.proc.kill()
        t = idx / FPS
        self.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t:.4f}', '-i', self.path,
                                      '-vf', f'scale={self.w}:{self.h}:flags=area', '-f', 'rawvideo',
                                      '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        self.idx = idx - 1
    def frame(self, t):
        idx = max(0, int(round(t * FPS)))
        if idx in self.cache: return self.cache[idx]
        if self.proc is None or idx <= self.idx - 0 and idx not in self.cache or idx > self.idx + 240:
            if not (self.proc and self.idx < idx <= self.idx + 240):
                self._open(idx)
        fr = None
        n = self.w * self.h * 3
        while self.idx < idx:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                fr = self.cache[next(reversed(self.cache))] if self.cache else np.zeros((self.h, self.w, 3), np.uint8)
                self.idx = idx; self.cache[idx] = fr; return fr
            self.idx += 1
            fr = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.cache[self.idx] = fr
            while len(self.cache) > 24: self.cache.popitem(last=False)
        return self.cache[idx]

_SRCS = {}
def src(name):
    if name not in _SRCS: _SRCS[name] = Src(name)
    return _SRCS[name]

# ---------------------------------------------------------------- phone model
BZ = 46          # bezel px (texture units = capture px)
CR_IN = 168      # screen corner radius
def rrect_mask(w, h, r, ss=2):
    m = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

class PhoneTex:
    def __init__(self, sw=1320, sh=2868):
        self.sw, self.sh = sw, sh
        self.tw, self.th = sw + 2 * BZ, sh + 2 * BZ
        self.outer = rrect_mask(self.tw, self.th, CR_IN + BZ)
        inner = np.zeros((self.th, self.tw), np.float32)
        inner[BZ:BZ + sh, BZ:BZ + sw] = rrect_mask(sw, sh, CR_IN)
        self.inner = inner
        # rim: outer ring ~9 px, metallic gradient
        ring_in = np.zeros_like(self.outer)
        rb = 9
        ring_in[rb:self.th - rb, rb:self.tw - rb] = rrect_mask(self.tw - 2 * rb, self.th - 2 * rb, CR_IN + BZ - rb)
        self.rim = np.clip(self.outer - ring_in, 0, 1)
        yy, xx = np.mgrid[0:self.th, 0:self.tw].astype(np.float32)
        self.u = xx / self.tw; self.v = yy / self.th
        g = 0.55 + 0.45 * np.cos((self.u * 0.8 + self.v * 0.6) * 6.0)
        self.rimcol = (np.stack([g * 150 + 40, g * 152 + 40, g * 158 + 44], -1)).astype(np.float32)
        # dynamic island
        isl = np.zeros_like(self.outer)
        iw, ih, iy = 378, 112, 34
        pill = rrect_mask(iw, ih, ih // 2)
        x0 = (self.tw - iw) // 2
        isl[BZ + iy:BZ + iy + ih, x0:x0 + iw] = pill
        self.island = isl
    def level(self, scale):
        q = max(0.06, min(1.0, round(scale / 0.04) * 0.04))
        if not hasattr(self, '_lv'): self._lv = {}
        if q not in self._lv:
            tw, th = max(8, int(self.tw * q)), max(8, int(self.th * q))
            rs = lambda a: cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA) if q != 1.0 else a
            L = dict(q=q, tw=tw, th=th, outer=rs(self.outer), inner=rs(self.inner)[..., None],
                     rim=rs(self.rim)[..., None], rimcol=rs(self.rimcol), island=rs(self.island)[..., None],
                     u=rs(self.u), v=rs(self.v))
            L['bz'] = BZ * q
            L['sx0'], L['sy0'] = int(round(BZ * tw / self.tw)), int(round(BZ * th / self.th))
            L['sw'], L['sh'] = max(4, int(round(self.sw * tw / self.tw))), max(4, int(round(self.sh * th / self.th)))
            self._lv[q] = L
        return self._lv[q]
    def build(self, screen_bgr, sweep=None, glare=0.0, scale=1.0):
        """Returns (rgb float32 premult, alpha) at texture size * scale."""
        L = self.level(scale)
        tw, th = L['tw'], L['th']
        scr = cv2.resize(screen_bgr, (L['sw'], L['sh']), interpolation=cv2.INTER_AREA)
        col = np.empty((th, tw, 3), np.float32); col[:] = (5, 5, 6)
        y0, x0 = L['sy0'], L['sx0']
        col[y0:y0 + L['sh'], x0:x0 + L['sw']] = scr[:th - y0, :tw - x0]
        inner = L['inner']
        col = col * inner + (1 - inner) * np.float32(5)
        isl = L['island']
        col = col * (1 - isl) + isl * np.float32(2)
        rim = L['rim']
        col = col * (1 - rim) + rim * L['rimcol']
        if glare:
            col += glare * 255 * 0.25 * np.clip(1 - (L['u'] * 0.7 + L['v'] * 0.5), 0, 1)[..., None]
        if sweep is not None:
            pos, width, inten = sweep
            d = (L['u'] * 0.55 + L['v'] * 0.45) - pos
            band = np.exp(-(d / width) ** 2) * inten + np.exp(-((d - width * 2.2) / (width * 0.35)) ** 2) * inten * 0.6
            col += (band[..., None] * 255) * (0.65 + 0.35 * rim)
        np.clip(col, 0, 255, out=col)
        a = L['outer']
        return col * a[..., None], a

_PT = None
def phone_tex():
    global _PT
    if _PT is None: _PT = PhoneTex()
    return _PT

def rot(rx, ry, rz):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

def project(P):
    return np.stack([W / 2 + F * P[:, 0] / P[:, 2], H / 2 + F * P[:, 1] / P[:, 2]], 1)

def draw_phone(canvas, p):
    """p: dict(screen=bgr, cx, cy, z, rx, ry, rz, focus=(u,v), sweep, glare, thick, dim, opacity)
    Phone height = 1 world unit. cx,cy = where the focus point lands (frame fractions)."""
    pt = phone_tex()
    hw = 1.0
    ww = pt.tw / pt.th
    R = rot(p.get('rx', 0), p.get('ry', 0), p.get('rz', 0))
    z = p['z']
    fu, fv = p.get('focus', (0.5, 0.5))
    # focus is in screen-fraction coords -> local phone coords
    lx = ((BZ + fu * pt.sw) / pt.tw - 0.5) * ww
    ly = ((BZ + fv * pt.sh) / pt.th - 0.5) * hw
    target = np.array([(p['cx'] * W - W / 2) * z / F, (p['cy'] * H - H / 2) * z / F, z])
    C = target - R @ np.array([lx, ly, 0.0])
    corners = np.array([[-ww / 2, -hw / 2, 0], [ww / 2, -hw / 2, 0], [ww / 2, hw / 2, 0], [-ww / 2, hw / 2, 0]])
    def proj_at(dz):
        P = (R @ (corners + np.array([0, 0, dz])).T).T + C
        if np.any(P[:, 2] < 0.05): return None
        return project(P)
    front = proj_at(0)
    if front is None: return
    # texture scale ~ projected size * 1.25
    edge = max(np.linalg.norm(front[0] - front[3]), np.linalg.norm(front[1] - front[2]))
    sc = clamp(edge * 1.3 / pt.th, 0.08, 1.0)
    col, a = pt.build(p['screen'], p.get('sweep'), p.get('glare', 0.0), sc)
    th_, tw_ = a.shape
    src_pts = np.float32([[0, 0], [tw_, 0], [tw_, th_], [0, th_]])
    op = p.get('opacity', 1.0)
    # side wall (thickness), back to front -- work inside the bbox only
    thick = p.get('thick', 0.052)
    n_l = 10
    quads = []
    for i in range(n_l, 0, -1):
        q = proj_at(thick * i / n_l)
        if q is not None: quads.append((i, q))
    allp = np.concatenate([front] + [q for _, q in quads])
    x0 = int(max(0, math.floor(allp[:, 0].min()) - 2)); x1 = int(min(W, math.ceil(allp[:, 0].max()) + 2))
    y0 = int(max(0, math.floor(allp[:, 1].min()) - 2)); y1 = int(min(H, math.ceil(allp[:, 1].max()) + 2))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    bw, bh = x1 - x0, y1 - y0
    Tr = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64)
    sub = canvas[y0:y1, x0:x1]
    am = cv2.resize(a, (max(8, tw_ // 2), max(8, th_ // 2)), interpolation=cv2.INTER_AREA)
    sp2 = np.float32([[0, 0], [am.shape[1], 0], [am.shape[1], am.shape[0]], [0, am.shape[0]]])
    ry = p.get('ry', 0); rx = p.get('rx', 0)
    for i, q in quads:
        M = Tr @ cv2.getPerspectiveTransform(sp2, np.float32(q))
        m = cv2.warpPerspective(am, M, (bw, bh), flags=cv2.INTER_LINEAR)
        shade = 0.30 + 0.25 * (1 - i / n_l) + 0.25 * abs(math.sin(math.radians(ry))) + 0.1 * abs(math.sin(math.radians(rx)))
        c = np.array([88, 90, 96], np.float32) * shade
        m = m[..., None] * op
        sub *= (1 - m); sub += m * c
    M = Tr @ cv2.getPerspectiveTransform(src_pts, np.float32(front))
    wc = cv2.warpPerspective(col, M, (bw, bh), flags=cv2.INTER_LINEAR)
    wa = cv2.warpPerspective(a, M, (bw, bh), flags=cv2.INTER_LINEAR)[..., None]
    dim = p.get('dim', 1.0)
    sub *= (1 - wa * op); sub += wc * op * dim

# ---------------------------------------------------------------- type
_FONTS = {}
def font(size, weight='bold'):
    k = (size, weight)
    if k not in _FONTS: _FONTS[k] = ImageFont.truetype(FONT, size, index=FI[weight])
    return _FONTS[k]

_WCACHE = {}
def word_img(word, size, weight, color):
    k = (word, size, weight, color)
    if k in _WCACHE: return _WCACHE[k]
    f = font(size, weight)
    l, t, r, b = f.getbbox(word)
    asc, desc = f.getmetrics()
    pad = int(size * 0.35)
    w = int(r - l) + 2 * pad; h = asc + desc + 2 * pad
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((pad - l, pad), word, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    res = (a, pad, asc, f.getlength(word))
    _WCACHE[k] = res
    return res

def draw_text(canvas, item, t):
    """item: dict(words=[...], size, weight, color(bgr), x, y (frame px of line anchor), align,
    starts=[t per word], style, dur, out=(t_out, style), tracking)"""
    words = item['words']; size = item['size']; wt = item.get('weight', 'bold')
    color = np.array(item.get('color', (255, 255, 255)), np.float32)
    space = font(size, wt).getlength(' ') * item.get('space', 1.0)
    imgs = [word_img(w, size, wt, tuple(color)) for w in words]
    total = sum(i[3] for i in imgs) + space * (len(words) - 1)
    align = item.get('align', 'left')
    x = item['x'] - (total / 2 if align == 'center' else (total if align == 'right' else 0))
    y = item['y']
    xs = []
    for im in imgs:
        xs.append(x); x += im[3] + space
    style = item.get('style', 'rise'); dur = item.get('dur', 0.32)
    gscale = item.get('scale', 1.0)
    out_t, out_style = item.get('out', (None, None))
    for i, (im, wx) in enumerate(zip(imgs, xs)):
        st = item['starts'][i]
        if t < st: continue
        k = clamp((t - st) / dur)
        a_img, pad, asc, adv = im
        dx = dy = 0.0; s = 1.0; blur = 0.0; alpha = 1.0
        if style == 'rise':
            e = e_expo_out(k); dy = (1 - e) * size * 0.55; alpha = clamp(k * 2.5); blur = (1 - e) * size * 0.10
        elif style == 'slam':
            e = e_expo_out(k); s = 1 + (1 - e) * 0.9; alpha = clamp(k * 3); blur = (1 - e) * size * 0.12
        elif style == 'zip':
            e = e_expo_out(k); dx = (1 - e) * size * 2.2; alpha = clamp(k * 3); blur = (1 - e) * size * 0.18
        elif style == 'drop':
            e = e_expo_out(k); dy = -(1 - e) * size * 0.8; alpha = clamp(k * 3); blur = (1 - e) * size * 0.08
        if out_t is not None and t >= out_t:
            ko = clamp((t - out_t) / item.get('out_dur', 0.22))
            eo = e_expo_in(ko) if out_style != 'fade' else ko
            if out_style == 'blurup':
                s *= 1 + eo * 0.35; alpha *= 1 - eo; blur += eo * size * 0.25
            elif out_style == 'whipleft':
                dx -= eo * W * 1.3; blur += eo * size * 0.4; alpha *= 1 - eo * eo
            elif out_style == 'whipup':
                dy -= eo * H * 0.9; blur += eo * size * 0.35; alpha *= 1 - eo * eo
            elif out_style == 'fade':
                alpha *= 1 - eo
        if alpha <= 0.002: continue
        h_, w_ = a_img.shape
        # word anchor: baseline-left at (wx, y); global scale about line anchor
        cxw = wx + adv / 2; cyw = y - asc * 0.35
        gcx, gcy = item.get('pivot', (item['x'], y))
        cxw = gcx + (cxw - gcx) * gscale; cyw = gcy + (cyw - gcy) * gscale
        S = s * gscale
        M = np.float32([[S, 0, cxw + dx - S * (pad + adv / 2)],
                        [0, S, cyw + dy - S * (pad + asc * 0.65)]])
        warped = cv2.warpAffine(a_img, M, (W, H), flags=cv2.INTER_LINEAR)
        if item.get('motion_blur_x') or (style == 'zip' and k < 1) or (out_style and out_style.startswith('whip') and out_t is not None and t >= out_t):
            pass
        if blur > 0.6:
            kx = int(blur) * 2 + 1
            if style == 'zip' or (out_style == 'whipleft' and out_t is not None and t >= out_t):
                warped = cv2.blur(warped, (kx * 3, 1))
            elif out_style == 'whipup' and out_t is not None and t >= out_t:
                warped = cv2.blur(warped, (1, kx * 3))
            else:
                warped = cv2.GaussianBlur(warped, (0, 0), blur * 0.5)
        m = (warped * alpha)[..., None]
        canvas *= (1 - m); canvas += m * color

def draw_image(canvas, img_rgba, cx, cy, scale, alpha=1.0, blur=0.0):
    """img_rgba float32 premult (rgb*a, a) at native size."""
    rgb, a = img_rgba
    h, w = a.shape
    M = np.float32([[scale, 0, cx - scale * w / 2], [0, scale, cy - scale * h / 2]])
    wr = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR)
    wa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    if blur > 0.6:
        wr = cv2.GaussianBlur(wr, (0, 0), blur); wa = cv2.GaussianBlur(wa, (0, 0), blur)
    canvas *= (1 - wa[..., None] * alpha); canvas += wr * alpha

def load_rgba(path, max_w=None):
    im = Image.open(path).convert('RGBA')
    if max_w and im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    a = arr[..., 3] / 255
    bgr = arr[..., [2, 1, 0]] * a[..., None]
    return bgr, a

# ---------------------------------------------------------------- background
_BG = None
def background(level=1.0):
    global _BG
    if _BG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.75)) ** 2)
        g = np.clip(1 - d, 0, 1) ** 1.6
        bg = np.stack([g * 20 + 2, g * 20 + 2, g * 22 + 2], -1)
        _BG = bg.astype(np.float32)
    return _BG * level

# ---------------------------------------------------------------- render loop
def render(shot, out, dur, handles=(0.0, 0.0), mb=None, crf=12):
    """shot(t) -> list of draw ops. t in seconds (plate-local, 0 = cut-in point).
    The file starts at -handles[0] and ends at dur + handles[1]."""
    t0 = -handles[0]; n = int(round((dur + handles[0] + handles[1]) * FPS))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
                            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    for i in range(n):
        t = t0 + i / FPS
        nsub = mb(t) if callable(mb) else (mb or 1)
        acc = None
        for s in range(nsub):
            ts = t + ((s + 0.5) / nsub - 0.5) / FPS * 0.9 if nsub > 1 else t
            c = shot(ts)
            acc = c if acc is None else acc + c
        frame = acc / nsub
        grain = rng.normal(0, 1.1, (H // 2, W // 2)).astype(np.float32)
        frame += cv2.resize(grain, (W, H))[..., None]
        enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
        if i % 60 == 0: print(f'{out}: {i}/{n}', flush=True)
    enc.stdin.close(); enc.wait()
