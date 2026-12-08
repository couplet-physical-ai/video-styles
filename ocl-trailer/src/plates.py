"""plates.py: the trailer's graphics plates (type overlay, feature slide, lockup). Each plate reads its timing/copy/numbers from specs/<name>.json.

A plate exposes: frames (int), alpha (bool: ProRes 4444 overlay vs opaque 422 HQ), ground, draw(c, f), fast(f).
f is a float frame (sub-frames are drawn for motion blur), 0 = first frame of the plate.
"""
import math
from kit import *


def in_out_cubic(t):
    t = clamp(t)
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def motion(spec):
    m = dict(LOOK['motion'])
    m.update(spec.get('motion', {}))
    return m


def secondary_fs(size):
    t = LOOK['type']
    return font_spec(size, t['secondary_wght'], t['secondary_track_em'])


# ============================================================== type moments (alpha overlays)
class TypePlate:
    alpha = True

    def __init__(self, name, spec):
        self.name, self.spec = name, spec
        self.m = m = motion(spec)
        self.ground = None
        self.handle = int(spec['handle_frames'])
        self.cut_in = self.handle
        self.cut_out = self.handle + int(round(beats(spec['beats'])))
        self.frames = self.cut_out + self.handle
        size = float(spec['size'])
        fs = font_spec(size, spec.get('wght'), spec.get('track_em'))
        widest = max(text_width(l, fs) for l in spec['text'].split('\n'))
        if widest > spec.get('max_width', 1640):          # auto-fit long copy, never below 120 px
            size = max(120.0, size * spec['max_width'] / widest)
            fs = font_spec(size, spec.get('wght'), spec.get('track_em'))
        self.size = size
        self.block = Block(spec['text'], fs, tuple(spec.get('anchor', (W / 2, H / 2))), spec.get('align', 'center'),
                           spec.get('line_height', 1.04))
        n = self.block.n_words
        self.enter_f0 = self.cut_in + spec.get('enter_at', -2)
        self.exit_f0 = self.cut_out + spec.get('exit_end', 0) - m['exit_frames'] - m['exit_stagger'] * (n - 1)

    def draw(self, c, f):
        b, m = self.block, self.m
        c.save()
        push(c, f, self.enter_f0, self.cut_out, m['push'], b.cx, b.cy)
        env = block_envelope(b, f, m, self.enter_f0, self.exit_f0)
        s = self.spec.get('scrim', 0.0)
        if s > 0 and env > 0:
            scrim(c, b.cx, b.cy, b.width * 0.5 + b.fs['size'] * 1.7, (b.bottom - b.top) * 0.5 + b.fs['size'] * 1.4, s * env)
        g = self.spec.get('glow', 0.0)
        if g > 0:                                   # tight soft shadow under the glyphs: edge contrast on bright footage
            draw_block_kinetic(c, b, f, m, self.enter_f0, self.exit_f0,
                               alpha_mul=g, tone_override='#000000', extra_blur=0.07 * b.fs['size'])
        draw_block_kinetic(c, b, f, m, self.enter_f0, self.exit_f0)
        c.restore()

    def fast(self, f):
        m, n = self.m, self.block.n_words
        if self.enter_f0 - 1 <= f <= self.enter_f0 + m['stagger'] * (n - 1) + m['enter_frames'] * 0.7:
            return True
        return self.exit_f0 - 1 <= f <= self.cut_out + 1

    def info(self):
        return f'size {self.size:.0f}px, width {self.block.width:.0f}px, cut {self.cut_in}-{self.cut_out}'


# ============================================================== lockup (opaque)
class LockupPlate:
    alpha = False

    def __init__(self, name, spec):
        self.name, self.spec = name, spec
        self.m = motion(spec)
        self.ground = spec.get('ground', '#000000')
        self.frames = int(spec['frames'])
        self.hit = spec['hit_frame']
        ws, l2, mk = spec['wordmark'], spec['line2'], spec['mark']
        fs = font_spec(ws['size'])
        cap = cap_height(ws['size'], fs['wght'])
        self.mark_h = cap * mk['height_k']
        mark_w = self.mark_h * MARK_VIEW[0] / MARK_VIEW[1]
        gap = self.mark_h * mk['gap_k']
        word_w = text_width(ws['text'], fs)
        gx0 = W / 2 - (mark_w + gap + word_w) / 2
        mark_top_off = (self.mark_h - cap) / 2               # mark is centred on the cap height
        top_extent = cap + mark_top_off
        total = top_extent + l2['gap']                        # mark top .. line2 baseline
        top = spec.get('center_y', H / 2) - total / 2
        self.base1 = top + top_extent
        self.base2 = self.base1 + l2['gap']
        self.mark_cx, self.mark_cy = gx0 + mark_w / 2, self.base1 - cap / 2
        tx = gx0 + mark_w + gap
        self.word = Block(ws['text'], fs, (tx, self.base1), 'left', valign='baseline')
        self.line2 = Block(l2['text'], secondary_fs(l2['size']), (tx, self.base2), 'left', valign='baseline',
                           default_tone='secondary')
        self.l2_f0 = self.hit + l2['delay_frames']
        self.cx, self.cy = W / 2, (top + self.base2) / 2
        self.mk = mk

    def mark_state(self, f):
        mk, hit = self.mk, self.hit
        if f < hit:                                           # already there on frame 0, drifting in its blur
            u = in_out_sine(f / hit)
            return lerp(mk['alpha0'], 0.62, u), lerp(mk['blur0'], mk['blur_mid'], u), lerp(mk['scale0'], 1 + (mk['scale0'] - 1) * 0.55, u)
        e = out_expo((f - hit) / mk['snap_frames'])            # snaps into focus on the hit
        return lerp(0.62, 1.0, e), lerp(mk['blur_mid'], 0.0, e), lerp(1 + (mk['scale0'] - 1) * 0.55, 1.0, e)

    def draw(self, c, f):
        sp = self.spec
        out = sp['out']
        to = clamp((f - out['start']) / out['frames'])
        if to >= 1:
            return
        c.save()
        push(c, f, self.hit, out['start'] + out['frames'], sp['push'], self.cx, self.cy)
        if to > 0:
            lp = skia.Paint(); lp.setAlphaf(1 - smooth(to))
            b = 14 * to * to
            if b > 0.25:
                lp.setImageFilter(skia.ImageFilters.Blur(b, b))
            c.saveLayer(None, lp)
        a, bl, sc = self.mark_state(f)
        draw_mark(c, self.mark_cx, self.mark_cy, self.mark_h, a, bl, sc)
        draw_block_kinetic(c, self.word, f, dict(self.m, stagger=2), self.hit - 1)
        draw_block_kinetic(c, self.line2, f, dict(self.m, stagger=2, rise_em=0.4), self.l2_f0)
        if to > 0:
            c.restore()
        c.restore()

    def fast(self, f):
        return self.hit - 2 <= f <= self.l2_f0 + 10

    def info(self):
        return f'mark {self.mark_h:.0f}px, wordmark {self.word.width:.0f}px, hit f{self.hit}, black from f{self.spec["out"]["start"] + self.spec["out"]["frames"]}'


# ============================================================== feature slides (opaque): one centred title, no subtitle
class SlidePlate:
    alpha = False

    def __init__(self, name, spec):
        self.name, self.spec = name, spec
        self.m = m = motion(spec)
        self.ground = spec.get('ground', 'ground')
        self.handle = int(spec.get('handle_frames', 30))
        self.cut_in = self.handle
        self.cut_out = self.handle + int(spec.get('used_frames', 90))
        self.frames = self.cut_out + self.handle
        mw = spec.get('max_width', 1700)
        size = float(spec.get('size', 150))
        wght = spec.get('wght', 680)
        fs = font_spec(size, wght, spec.get('track_em'))
        w = text_width(spec['title'], fs)
        if w > mw:                                     # auto-fit a long title, never below min_size
            size = max(float(spec.get('min_size', 120)), size * mw / w)
            fs = font_spec(size, wght, spec.get('track_em'))
        self.size = size
        cap = cap_height(size, wght)
        top = spec.get('center_y', 532) - cap / 2      # cap height centred on center_y (optical centre)
        base = top + cap
        align = spec.get('align', 'center')
        ax = W / 2 if align == 'center' else spec.get('margin_x', 150)
        self.title = Block(spec['title'], fs, (ax, base), align, valign='baseline')
        self.cx, self.cy = (self.title.left + self.title.right) / 2, top + cap / 2
        self.t_f0 = self.cut_in + spec.get('enter_at', -3)
        self.mt = dict(m, exit_frames=spec.get('exit_frames', 6), exit_stagger=0, stagger=spec.get('stagger', 2))
        self.exit_f0 = self.cut_out - self.mt['exit_frames']

    def draw(self, c, f):
        c.save()
        push(c, f, self.t_f0, self.cut_out, self.spec.get('push', 0.02), self.cx, self.cy)
        draw_block_kinetic(c, self.title, f, self.mt, self.t_f0, self.exit_f0)
        c.restore()

    def fast(self, f):
        if self.t_f0 - 1 <= f <= self.t_f0 + self.mt['stagger'] * (self.title.n_words - 1) + self.m['enter_frames'] * 0.7:
            return True
        return self.exit_f0 - 1 <= f <= self.cut_out + 1

    def info(self):
        return f'title {self.size:.0f}px w{self.title.width:.0f}, cy {self.cy:.0f}, cut {self.cut_in}-{self.cut_out}'


KINDS = {'type': TypePlate, 'lockup': LockupPlate, 'slide': SlidePlate}


def load_plate(name):
    spec = load_json(f'{name}.json')
    return KINDS[spec['kind']](name, spec)
