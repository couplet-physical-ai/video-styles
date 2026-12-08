"""Graft launch film v8: cards. 60 fps, Mixkit "Deep Techno Ambience" at 125 BPM (beat = 28.8 frames).
Film beat k = kick k (music in-point 7 frames). Each idea: an intro slide, then the titled graphic. Everything plays once.
The card table (CARDS) is at the bottom."""
from lib import *
import os

OUT = 48            # 0.8 s each way: 1.6 s big-model round trip (Opus mean p50 1575 ms)
PK1 = 44
LANE = 30

class Card:
    """Shared frame: background, ambient field, slow push, eased 8-frame exit (rise + fade, no whip)."""
    def __init__(self, c, f, b0, b1, bg, field=None, push_amt=0.025, cy=H / 2, exit_n=8):
        self.c, self.f, self.b0, self.b1 = c, f, b0, b1
        self.fl, self.tot = f - B(b0), B(b1) - B(b0)
        c.clear(hexc(bg))
        if field: digit_field(c, 0.0, field[0], field[1], drift=0.0, wave=0.0)   # static: idle = still
        c.save()
        push(c, self.fl, self.tot, push_amt, cy=cy)
        k = self.fl - (self.tot - exit_n)
        self.layer = False
        if exit_n and k > 0:
            e = in_out_sine(clamp(k / exit_n))
            c.translate(0, -26 * e)
            c.saveLayerAlpha(None, int(255 * (1 - e)))
            self.layer = True
    def L(self, lb):  # local beat -> film frame
        return B(self.b0 + lb)
    def done(self):
        if self.layer: self.c.restore()
        self.c.restore()

def kin(c, s, x, y, size, color, f, land_f, **kw):
    """Calm kinetic word: rises into its mask over 14 frames, landing on land_f."""
    kw.setdefault('dur', 14); kw.setdefault('pre', 10); kw.setdefault('rise', 0.45)
    return rise_text(c, s, x, y, size, color, f, land_f, **kw)

def fade_in(f, f0, n=12):
    return out_cubic(prog(f, f0, n))

def title_block(c, f, f0, title, sub=None, day=True, y_title=160, y_sub=None):
    """Graphic title only (Inter 76). No subtitles, ever."""
    kin(c, title, 96, y_title, 76, INK if day else N_FG, f, f0)

def mono_label(c, s, x, y, size, color, f, f0, align='left'):
    k = fade_in(f, f0, 10)
    if k > 0:
        c.save(); c.translate(0, (1 - k) * 12)
        text(c, s, x, y, size, color, 'mono', 500, 0.06, align=align, alpha=k)
        c.restore()

def big_model(c, cx, cy, r, f, appear_f, line_c, fill_c, ring_c, pulses=(), alpha=1.0, wdt=3):
    e = out_cubic(prog(f, appear_f, 14))
    if e <= 0: return
    bump = 0.0
    for pf in pulses:
        k = (f - pf) / 16
        if 0 <= k <= 1: bump = max(bump, (1 - k) ** 2)
    rr0 = r * (0.92 + 0.08 * e) * (1 + 0.035 * bump)
    circle(c, cx, cy, rr0, fill_c, alpha * e)
    if bump > 0:
        circle(c, cx, cy, rr0, N_FG2, alpha * 0.06 * bump)
    arc(c, cx, cy, rr0, -90, 360 * e, line_c, alpha, wdt)
    for i, rr in enumerate((0.76, 0.52, 0.28)):
        arc(c, cx, cy, rr0 * rr, 90, 360 * out_cubic(prog(f, appear_f + 4 + i * 3, 14)), ring_c, alpha, 2)
    circle(c, cx, cy, rr0 * 0.28, ring_c, alpha * (0.25 + 0.5 * bump))
    for pf in pulses:
        k = (f - pf) / 26
        if 0 <= k <= 1:
            circle(c, cx, cy, rr0 + 60 * out_cubic(k), N_FG2, alpha * 0.7 * (1 - k), 3)

def agent(c, x, y, f, appear_f, line_c, fill_c, core_c, flashes=(), flash_c=None, size=84):
    e = out_back(prog(f, appear_f, 12))
    if e <= 0: return
    s = size * e
    rect(c, x - s / 2, y - s / 2, s, s, fill_c)
    rect(c, x - s / 2, y - s / 2, s, s, line_c, 1, 3)
    core = core_c
    for ff in flashes:
        if 0 <= f - ff < 12 and flash_c: core = flash_c
    cs = size * 0.3 * e
    rect(c, x - cs / 2, y - cs / 2, cs, cs, core)

def packet(c, x, y, s, color, hollow=False, trail_dx=0.0, trail_n=0, alpha=1.0):
    """Square packet with a short motion trail behind it (trail_dx = px per ghost, signed)."""
    for i in range(trail_n, 0, -1):
        a = alpha * 0.28 * (1 - i / (trail_n + 1))
        ss = s * (1 - 0.12 * i)
        rect(c, x - trail_dx * i - ss / 2, y - ss / 2, ss, ss, color, a)
    if hollow:
        rect(c, x - s / 2 + 1.5, y - s / 2 + 1.5, s - 3, s - 3, color, alpha, 3)
    else:
        rect(c, x - s / 2, y - s / 2, s, s, color, alpha)


# ============================================================ C2 BUILD  b10-20  (black)
TILE_P, TILE = 18, 12
FX0 = (W - 76 * TILE_P) // 2
FY0 = 330
BLOCKS = [(0, 0, 20, 14), (21, 0, 14, 8), (21, 9, 14, 5), (36, 0, 22, 14), (59, 0, 17, 6), (59, 7, 17, 7),
          (0, 15, 12, 15), (13, 15, 25, 9), (13, 25, 25, 5), (39, 15, 16, 15), (56, 15, 20, 15)]
_r2 = random.Random(11)
TILES = []  # (block, order, x, y, color, tx, ty)
FILE_C = (960, 620); FILE_W, FILE_H = 176, 220
for bi, (bc, br, bw, bh) in enumerate(BLOCKS):
    o = 0
    for rr in range(bh):
        for cc in range(bw):
            if _r2.random() < 0.08: continue
            col = _r2.choices([N_LINE, N_LINE2, N_FG3, N_FG], [50, 35, 12, 3])[0]
            x = FX0 + (bc + cc) * TILE_P; y = FY0 + (br + rr) * TILE_P
            tx = FILE_C[0] + _r2.uniform(-FILE_W / 2 + 14, FILE_W / 2 - 14)
            ty = FILE_C[1] + _r2.uniform(-FILE_H / 2 + 14, FILE_H / 2 - 14)
            TILES.append((bi, o, x, y, col, tx, ty, _r2.random()))
            o += 1
BLOCK_N = [sum(1 for t in TILES if t[0] == i) for i in range(len(BLOCKS))]
STAGES = [(18, 0.30), (18.5, 0.55), (19, 0.76), (19.25, 0.9), (19.5, 1.0)]


def file_card(c, cx, cy, w, h, e, fill=CARD, mark_size=72):
    if e <= 0: return
    c.save(); c.translate(cx, cy); c.scale(e, e)
    fold = 30
    p = skia.Path()
    p.moveTo(-w / 2, -h / 2); p.lineTo(w / 2 - fold, -h / 2); p.lineTo(w / 2, -h / 2 + fold)
    p.lineTo(w / 2, h / 2); p.lineTo(-w / 2, h / 2); p.close()
    c.drawPath(p, paint(fill))
    q = skia.Path(); q.moveTo(w / 2 - fold, -h / 2); q.lineTo(w / 2 - fold, -h / 2 + fold); q.lineTo(w / 2, -h / 2 + fold); q.close()
    c.drawPath(q, paint(D_LINE))
    mark(c, 0, 8, mark_size, ivory=INK)
    c.restore()


# ============================================================ C1 HOOK  b0-12  (graphite)
AG = (250, 660); AG_S = 132
BM = (1440, 660); BM_R = 270
C1_E = [1, 2, 3, 4, 4.5, 5, 5.5]   # finite: last answer back at lb 8.8, then hold

def card_c1(c, f):
    K = Card(c, f, 0, 10, GRAPH, (N_FG3, 0.07), 0.035, cy=AG[1])
    x0, x1 = AG[0] + AG_S / 2, BM[0] - BM_R
    yo, yb = AG[1] - LANE, AG[1] + LANE
    hline_draw(c, x0, x1, yo, N_LINE2, prog(f, K.L(0.4), 18), 1, 3)
    hline_draw(c, x0, x1, yb, N_LINE, prog(f, K.L(0.5), 18), 1, 2)
    arrivals = sorted(K.L(e) + OUT for e in C1_E)
    returns = [K.L(e) + 2 * OUT for e in C1_E]
    big_model(c, BM[0], BM[1], BM_R, f, K.L(0.2), N_LINE2, NIGHT, N_LINE, arrivals)
    agent(c, AG[0], AG[1], f, K.L(0), N_LINE2, NIGHT, N_FG, returns, N_FG3, size=AG_S)
    mono_label(c, 'AGENT', AG[0], AG[1] + AG_S / 2 + 56, 36, N_FG3, f, K.L(1), align='center')
    mono_label(c, 'BIG MODEL', BM[0], BM[1] + BM_R + 62, 36, N_FG3, f, K.L(1.5), align='center')
    # token pile under the wire: every hit dumps a block of tokens
    gx0, gy0, pitch, cell, rows = 330, 790, 20, 15, 8
    cols = int((1100 - gx0) // pitch); cap = rows * cols; n = 0
    for a in arrivals:
        if f < a: break
        k = clamp((f - a) / 10)
        for j in range(26):
            idx = n + j
            if idx >= cap: break
            cx_, cy_ = gx0 + (idx // rows) * pitch, gy0 + (rows - 1 - idx % rows) * pitch
            sz = cell * (0.4 + 0.6 * out_back(k, 1.6))
            fresh = f - a < 12
            rect(c, cx_ + (cell - sz) / 2, cy_ + (cell - sz) / 2 - (1 - k) * 10, sz, sz, N_FG if fresh else N_FG3, 0.9 if fresh else 0.6)
        n += 26
    for e in C1_E:
        t = f - K.L(e)
        if 0 <= t < OUT:
            px = lerp(x0 + PK1 / 2, x1 - PK1 / 2, in_out_sine(t / OUT))
            for i in range(1, 22):
                tx = px - PK1 / 2 - i * 16
                if tx < x0 + 4: break
                rect(c, tx - 5, yo - 5 + ((i * 7) % 5 - 2) * 5, 10, 10, N_FG3, 0.6 * (1 - i / 22))
            packet(c, px, yo, PK1, N_FG)
        elif OUT <= t < 2 * OUT:
            px = lerp(x1 - PK1 / 2, x0 + PK1 / 2, in_out_sine((t - OUT) / OUT))
            packet(c, px, yb, PK1 - 8, N_FG2, hollow=True)
    kin(c, 'Every question.', 96, 230, 132, N_FG, f, K.L(2))
    kin(c, 'Full price.', 96, 372, 132, N_FG2, f, K.L(4))
    K.done()

# ============================================================ C2 REPO  b12-24  (black)
STAGES2 = [(5.75, 0.30), (6.25, 0.55), (6.75, 0.76), (7.1, 0.9), (7.5, 1.0)]   # local beats

def card_c2(c, f):
    K = Card(c, f, 10, 19, BLACK, (N_FG3, 0.05), 0.025)
    s, prev = 0.0, 0.0
    for b, v in STAGES2:
        if f >= K.L(b):
            s = lerp(prev, v, out_cubic(prog(f, K.L(b), 16))); prev = v
    scan_x = lerp(FX0 - 20, FX0 + 76 * TILE_P + 20, in_out_sine(prog(f, K.L(4.0), B(1.5))))
    scanning = K.L(4.0) <= f < K.L(5.5)
    for (bi, o, x, y, col, tx, ty, rnd) in TILES:
        start = K.L(0.25 + bi * 0.33) + (o / max(1, BLOCK_N[bi])) * 14
        k = prog(f, start, 8)
        if k <= 0 or s >= 0.999: continue
        cc = col
        if f >= K.L(4.0) and x < scan_x: cc = N_FG2 if rnd < 0.5 else N_FG3
        if scanning and abs(x - scan_x) < 26: cc = N_FG
        sz = lerp(TILE, 3.5, s)
        px = lerp(x + TILE / 2, tx, s ** (0.8 + rnd * 0.5)); py = lerp(y + TILE / 2, ty, s ** (0.8 + rnd * 0.5))
        rect(c, px - sz / 2, py - sz / 2, sz, sz, cc, 0.35 + 0.65 * k)
    if scanning:
        line(c, scan_x, FY0 - 24, scan_x, FY0 + 30 * TILE_P + 18, N_FG, 0.9, 2)
    fe = out_back(prog(f, K.L(7.5) - 2, 16), 1.4)
    file_card(c, FILE_C[0], FILE_C[1], FILE_W, FILE_H, fe, mark_size=104)
    brackets(c, FILE_C[0] - FILE_W / 2 - 34, FILE_C[1] - FILE_H / 2 - 34, FILE_C[0] + FILE_W / 2 + 34,
             FILE_C[1] + FILE_H / 2 + 34, N_FG, prog(f, K.L(7.75), 12), arm=30)
    w1 = kin(c, 'Your repo,', 96, 236, 120, N_FG, f, K.L(1))
    if w1 == 0: w1 = text_width('Your repo,', 'inter', 120)
    kin(c, 'in one file.', 96 + w1 + 34, 236, 120, N_FG2, f, K.L(3.5))
    K.done()


# ============================================================ intro slides
def intro_words(c, f, K, words, x, y, size, color, start_lb, step_lb, lines=None):
    """Words land one per step on a line (or explicit (x,y) per word), calm rise."""
    xx = x
    for i, w in enumerate(words):
        land = K.L(start_lb + i * step_lb)
        kin(c, w, xx, y, size, color(i) if callable(color) else color, f, land, dur=16, pre=12)
        xx += text_width(w, 'inter', size) + size * 0.26

def card_i3(c, f):
    """Intro: Graft answers first."""
    K = Card(c, f, 43, 47, PAPER, None, 0.03)
    # boxed kicker
    k = fade_in(f, K.L(0), 10)
    if k > 0:
        rect(c, 96, 250, 66, 50, D_LINE2, k, 2)
        text(c, '01', 129, 286, 26, INK, 'mono', 500, 0.04, align='center', alpha=k)
        hline_draw(c, 182, 182 + 180, 275, D_LINE2, prog(f, K.L(0), 18))
    me = out_back(prog(f, K.L(0.4) - 10, 16), 1.3)
    if me > 0: mark(c, 96 + 80, 520, 170 * me, ivory=INK)
    intro_words(c, f, K, ['Graft', 'answers', 'first.'], 300, 588, 160, INK, 0.4, 0.5)
    # what it means, as data: questions slide in, two of three come back sage
    for i in range(24):
        land = K.L(1.5 + i * 0.07)
        k = prog(f, land - 8, 10)
        if k <= 0: continue
        x = 96 + i * 72
        col = N_LINE2 if i % 3 == 2 else SAGE
        rect(c, x + (1 - out_cubic(k)) * -40, 800, 44, 44, col, out_cubic(k))
    K.done()

# ============================================================ C3 ROUTING  b30-46  (paper + night panel)
P3 = dict(x=96, y=230, w=1728, h=778)
A3 = (250, 590); CH3 = (610, 590); BM3 = (1480, 590); BM3_R = 260
AS3, CS3, PK, LN3 = 120, 196, 40, 26
T_HOP, T_UP = 6, 48          # agent <-> chip ~0.1 s; chip <-> big model 0.8 s each way
E3 = [1 + 0.5 * i for i in range(14)]          # 14 questions, lb 1 .. 7.5; last unsure back ~lb 10.4
U3 = {i for i in range(len(E3)) if i % 3 == 2}   # one in three unsure (illustrative density)

def card_c3(c, f):
    K = Card(c, f, 47, 59, PAPER, None, 0.03, cy=590)
    title_block(c, f, K.L(0), 'Sure? Answered here. Unsure? Sent on.')
    pe = out_cubic(0.4 + 0.6 * prog(f, K.L(0), 12))
    c.save(); c.translate(0, (1 - pe) * 30)
    rect(c, P3['x'], P3['y'], P3['w'], P3['h'], NIGHT)
    y = A3[1]; yo, yb = y - LN3, y + LN3
    xa, xc0, xc1, xb = A3[0] + AS3 / 2, CH3[0] - CS3 / 2, CH3[0] + CS3 / 2, BM3[0] - BM3_R
    hline_draw(c, xa, xc0, yo, N_LINE2, prog(f, K.L(0.2), 12), 1, 3)
    hline_draw(c, xa, xc0, yb, N_LINE2, prog(f, K.L(0.25), 12), 1, 3)
    hline_draw(c, xc1, xb, yo, N_LINE2, prog(f, K.L(0.3), 16), 1, 3)
    hline_draw(c, xc1, xb, yb, N_LINE, prog(f, K.L(0.35), 16), 1, 2)
    pulses, chip_fl, local_done, agent_fl = [], [], [], []
    for i, e in enumerate(E3):
        s0 = K.L(e)
        if i in U3:
            pulses.append(s0 + T_HOP + 8 + T_UP); agent_fl.append(s0 + T_HOP + 8 + 2 * T_UP)
        else:
            chip_fl.append(s0 + T_HOP); local_done.append(s0 + 2 * T_HOP + 2)
    big_model(c, BM3[0], BM3[1], BM3_R, f, K.L(0.1), N_LINE2, '#2c2c29', N_LINE, pulses)
    agent(c, A3[0], A3[1], f, K.L(0.05), N_LINE2, '#2c2c29', N_FG, agent_fl, N_FG3, size=AS3)
    for d in local_done:
        if 0 <= f - d < 12:
            cs = AS3 * 0.42; rect(c, A3[0] - cs / 2, A3[1] - cs / 2, cs, cs, SAGE)
    ce = out_back(0.3 + 0.7 * prog(f, K.L(0.15), 12))
    lit = 0.0
    for x in chip_fl:
        k = (f - x) / 14
        if 0 <= k <= 1: lit = max(lit, 1 - k)
    s_ = CS3 * ce * (1 + 0.04 * lit)
    rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, '#2c2c29')
    if lit > 0: rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, SAGE, 0.2 * lit)
    rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, SAGE if lit > 0.3 else N_LINE2, 1, 3)
    mark(c, CH3[0], CH3[1], 132 * ce * (1 + 0.04 * lit))
    mono_label(c, 'AGENT', A3[0], A3[1] + AS3 / 2 + 56, 36, N_FG3, f, K.L(0.75), align='center')
    mono_label(c, 'GRAFT', CH3[0], CH3[1] + CS3 / 2 + 56, 36, SAGE, f, K.L(1.0), align='center')
    mono_label(c, 'BIG MODEL', BM3[0], BM3[1] + BM3_R + 58, 36, N_FG3, f, K.L(1.25), align='center')
    # answered-locally counter under the chip label
    gx, gy, gp, gc, gcols = CH3[0] - CS3 / 2, 786, 25, 19, 8
    for j, d in enumerate([x for x in local_done if f >= x]):
        k = clamp((f - d) / 8)
        sz = gc * out_back(k, 1.6)
        rect(c, gx + (j % gcols) * gp + (gc - sz) / 2, gy + (j // gcols) * gp + (gc - sz) / 2, sz, sz, SAGE if k >= 1 else N_FG)
    mono_label(c, 'ANSWERED HERE', gx, 936, 32, N_FG2, f, K.L(2.0))
    mono_label(c, 'UNSURE: SENT ON', (xc1 + xb) / 2, yo - 60, 32, N_FG3, f, K.L(2.5), align='center')
    for i, e in enumerate(E3):
        t = f - K.L(e)
        if t < 0: continue
        if i not in U3:
            if t < T_HOP:
                packet(c, lerp(xa + PK / 2, xc0 - PK / 2, out_cubic(t / T_HOP)), yo, PK, N_FG, trail_dx=14, trail_n=3)
            elif T_HOP + 2 <= t < 2 * T_HOP + 2:
                packet(c, lerp(xc0 - PK / 2, xa + PK / 2, out_cubic((t - T_HOP - 2) / T_HOP)), yb, PK, SAGE, trail_dx=-18, trail_n=4)
        else:
            t1 = T_HOP + 10
            if t < T_HOP:
                packet(c, lerp(xa + PK / 2, xc0 - PK / 2, out_cubic(t / T_HOP)), yo, PK, N_FG, trail_dx=14, trail_n=3)
            elif t < t1:
                packet(c, xc1 + PK / 2 + 6, yo + math.sin((t - T_HOP) * 1.4) * 5, PK, N_FG3, hollow=True)
            elif t < t1 + T_UP:
                px = lerp(xc1 + PK / 2 + 6, xb - PK / 2, in_out_sine((t - t1) / T_UP))
                for q in range(1, 10):
                    tx = px - PK / 2 - q * 16
                    if tx < xc1 + 10: break
                    rect(c, tx - 5, yo - 5, 10, 10, N_FG3, 0.5 * (1 - q / 10))
                packet(c, px, yo, PK, N_FG3, hollow=True)
            elif t < t1 + 2 * T_UP:
                px = lerp(xb - PK / 2, xa + PK / 2, in_out_sine((t - t1 - T_UP) / T_UP))
                if not (xc0 - PK / 2 < px < xc1 + PK / 2):
                    packet(c, px, yb, PK - 8, N_FG2, hollow=True)
    c.restore()
    K.done()

# ============================================================ I4 intro  b46-52 (graphite)
def card_i4(c, f):
    K = Card(c, f, 59, 63, GRAPH, (N_FG3, 0.07), 0.03)
    k = fade_in(f, K.L(0), 10)
    if k > 0:
        rect(c, 96, 250, 66, 50, N_LINE2, k, 2)
        text(c, '02', 129, 286, 26, N_FG, 'mono', 500, 0.04, align='center', alpha=k)
        hline_draw(c, 182, 182 + 180, 275, N_LINE2, prog(f, K.L(0), 18))
    intro_words(c, f, K, ['Answers', 'in'], 96, 470, 170, N_FG, 0.4, 0.5)
    intro_words(c, f, K, ['milliseconds.'], 96, 650, 170, SAGE, 1.4, 1.0)
    # preview, in real time: local answers tick by every 90 ms
    t0 = K.L(1.9); bf = 90 * FPS / 1000.0
    for i in range(8):
        g = clamp((f - t0 - i * bf) / bf)
        if 96 + i * 86 > 1760: break
        if g <= 0: break
        rect(c, 96 + i * 86, 790, 80 * g, 48, SAGE if g >= 1 else N_FG)
    K.done()

# ============================================================ C4 SPEED  b52-66 (graphite)
X0, LEN = 300, 1440
LA, LB = 460, 790
BLK = LEN * 90 / 1600.0       # one ~90 ms local answer, to scale with a 1.6 s big-model round trip
BF = 90 * FPS / 1000.0        # 5.4 frames
RUN_F = 1.6 * FPS             # 96 frames
RACES4 = [1.25]               # one race, plays once and holds

def card_c4(c, f):
    K = Card(c, f, 50, 58, GRAPH, (N_FG3, 0.065), 0.025)
    title_block(c, f, K.L(0), 'Graft answers before the big model replies.', day=False)
    e = out_cubic(0.4 + 0.6 * prog(f, K.L(0), 12))
    for yy in (LA, LB):
        rect(c, X0, yy - 52, LEN * e, 104, '#242421')
    ie = out_back(0.4 + 0.6 * prog(f, K.L(0.25), 12))
    mark(c, 190, LA, 120 * ie)
    circle(c, 190, LB, 50 * ie, '#2c2c29'); circle(c, 190, LB, 50 * ie, N_LINE2, 1, 2)
    circle(c, 190, LB, 32 * ie, N_LINE, 1, 2); circle(c, 190, LB, 14 * ie, N_LINE, 1, 2)
    mono_label(c, 'GRAFT \u00b7 ~90 MS PER ANSWER', X0, LA - 82, 34, SAGE, f, K.L(0.5))
    mono_label(c, 'BIG MODEL (OPUS) \u00b7 1.6 S ROUND TRIP', X0, LB - 82, 34, N_FG3, f, K.L(0.75))
    # time axis under the big-model lane
    for i in range(17):
        x = X0 + LEN * i / 16
        if f >= K.L(0.5) + i * 1.2:
            line(c, x, LB + 66, x, LB + 66 + (18 if i % 4 == 0 else 9), N_LINE2, 1, 2)
    mono_label(c, '0 s', X0, LB + 124, 32, N_FG3, f, K.L(1))
    mono_label(c, '1.6 s', X0 + LEN, LB + 124, 32, N_FG3, f, K.L(1), align='right')
    run, nxt = None, None
    for j, r in enumerate(RACES4):
        if f >= K.L(r): run = r; nxt = RACES4[j + 1] if j + 1 < len(RACES4) else None
    if run is not None:
        t = f - K.L(run)
        shrink = 1.0
        if nxt is not None and f >= K.L(nxt) - 12:
            shrink = 1 - in_out_sine(prog(f, K.L(nxt) - 12, 12))
        nA = 0
        for k_ in range(17):
            bt = t - k_ * BF
            if bt < 0: break
            g = clamp(bt / BF)
            x = X0 + k_ * BLK
            if x - X0 > LEN * shrink: break
            rect(c, x + 2, LA - 42, (BLK - 4) * g, 84, SAGE if g >= 1 else N_FG)
            if g >= 1: nA += 1
        g = clamp(t / RUN_F) * shrink
        if g > 0:
            rect(c, X0 + 2, LB - 42, (LEN - 4) * g, 84, N_LINE2)
            rect(c, X0 + 2 + (LEN - 4) * g - 6, LB - 42, 6, 84, N_FG2 if t < RUN_F else N_FG3)
        if shrink > 0.99 and nA > 0:
            text(c, f'{nA} local answer' + ('s' if nA > 1 else ''), X0 + LEN, LA - 82, 34, N_FG, 'mono', 500, 0.02, align='right')
        if shrink > 0.99 and t >= RUN_F:
            k = fade_in(f, K.L(run) + RUN_F, 8)
            text(c, '1 reply', X0 + LEN, LB - 82, 34, N_FG, 'mono', 500, 0.02, align='right', alpha=k)
    K.done()

# ============================================================ I5 intro  b66-72 (paper)
def card_i5(c, f):
    K = Card(c, f, 71, 75, PAPER, None, 0.03)
    k = fade_in(f, K.L(0), 10)
    if k > 0:
        rect(c, 96, 200, 66, 50, D_LINE2, k, 2)
        text(c, '03', 129, 236, 26, INK, 'mono', 500, 0.04, align='center', alpha=k)
        hline_draw(c, 182, 182 + 180, 225, D_LINE2, prog(f, K.L(0), 18))
    # giant count 0 -> 91 %
    k = prog(f, K.L(0.3) - 6, B(1.2))
    if k > 0:
        v = int(round(91 * out_quart(k)))
        c.save(); c.translate(0, (1 - out_cubic(min(1, k * 3))) * 50)
        w = text(c, f'{v}%', 96, 560, 300, INK, 'mono', 500, -0.075)
        c.restore()
    intro_words(c, f, K, ['fewer', 'tokens', 'per', 'task.'], 96, 740, 130, INK, 1.1, 0.3)
    # the bar of tokens shrinks to 9 % as the count climbs
    k = out_quart(prog(f, K.L(0.3) - 6, B(1.2)))
    full = 1728
    wbar = full * (1 - 0.91 * k)
    if f >= K.L(0.25):
        for i in range(int(wbar // 16)):
            rect(c, 96 + i * 16, 840, 12, 40, D_FG2, 0.9)
    K.done()

# ============================================================ C5 TOKENS  b72-86 (paper)
TP, TC, TROWS = 14, 11, 10
GA = dict(x=96, y=332, n=1176)    # 117,647 prompt tokens, 1 cell ~ 100 tokens (118 cols)
GB = dict(x=96, y=652, n=106)     # 10,622

def token_grid(c, g, f, f0, dur, color):
    n_on = int(round(g['n'] * out_quart(prog(f, f0, dur))))
    for i in range(n_on):
        rect(c, g['x'] + (i // TROWS) * TP, g['y'] + (i % TROWS) * TP, TC, TC, color)
    return n_on

def check(c, x, y, s, color, e):
    if e <= 0: return
    rect(c, x, y, s, s, color, 1, 2)
    p = skia.Path(); p.moveTo(x + s * 0.24, y + s * 0.52); p.lineTo(x + s * 0.43, y + s * 0.70); p.lineTo(x + s * 0.78, y + s * 0.30)
    pm = skia.PathMeasure(p, False); q = skia.Path(); pm.getSegment(0, pm.getLength() * out_cubic(e), q, True)
    pp = paint(color, 1, 3); pp.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(q, pp)

def fmt(n): return f'{n:,}'

def row_head(c, f, f0, label, y, ck_f):
    k = fade_in(f, f0, 12)
    if k <= 0: return
    c.save(); c.translate(0, (1 - k) * 14)
    w = text(c, label, 96, y, 52, INK, 'inter', 500, -0.03, alpha=k)
    c.restore()
    check(c, 96 + w + 34, y - 36, 38, INK, prog(f, ck_f, 12))
    k2 = fade_in(f, ck_f, 10)
    if k2 > 0: text(c, '691/691 tests pass', 96 + w + 86, y - 4, 32, D_FG3, 'mono', 500, 0.02, alpha=k2)

def card_c5(c, f):
    K = Card(c, f, 75, 85, PAPER, None, 0.025)
    title_block(c, f, K.L(0), 'Same refactor. 91% fewer prompt tokens.')
    row_head(c, f, K.L(0.5), 'Opus alone', 300, K.L(4.5))
    nA = token_grid(c, GA, f, K.L(0.75), B(2.0), D_FG2)
    if f >= K.L(0.75):
        val = 117647 if nA >= GA['n'] else int(117647 * nA / GA['n'])
        text(c, fmt(val), 1748, 304, 96, INK, 'mono', 500, -0.06, align='right')
    row_head(c, f, K.L(2.75), 'Graft + Opus', 620, K.L(5.0))
    nB = token_grid(c, GB, f, K.L(3.0), B(0.75), D_FG2)
    if f >= K.L(3.0):
        val = 10622 if nB >= GB['n'] else int(10622 * nB / GB['n'])
        text(c, fmt(val), 1748, 624, 96, INK, 'mono', 500, -0.06, align='right')
    k = prog(f, K.L(4.0) - 8, 16)
    if k > 0:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 640, 1900, 1010))
        c.translate(0, (1 - out_cubic(k)) * 90)
        w = text(c, '\u221291%', 330, 880, 260, INK, 'mono', 500, -0.075)
        text(c, 'prompt tokens', 330 + w + 30, 880, 56, D_FG2, 'inter', 500, -0.03)
        c.restore()
    K.done()

# ============================================================ C6 END  b86-96 (black)
def card_c6(c, f):
    K = Card(c, f, 85, 93, BLACK, (N_FG3, 0.045), 0.025, exit_n=0)
    lw = 760; lh = lw * 128 / 335
    lx, ly = 960 - lw / 2 + 10, 400 - lh / 2
    e = out_cubic(0.3 + 0.7 * prog(f, K.L(0), 16))
    c.save(); c.translate(0, (1 - e) * 30)
    draw_svg(c, LOCKUP_SVG, lx, ly, lw, 335.0, clamp(e * 1.2))
    c.restore()
    brackets(c, 960 - 470, 400 - 200, 960 + 470, 400 + 200, N_FG2, prog(f, K.L(0.25), 14), arm=36)
    kin(c, 'Ask the big model less.', 960, 712, 80, N_FG, f, K.L(1), align='center')
    for lb, fn in ((1.75, 0), (2.25, 1), (2.75, 2)):
        k = fade_in(f, K.L(lb) - 4, 12)
        if k <= 0: continue
        if fn == 0:
            s = 'pip install graft-ml'; w = text_width(s, 'mono', 40, 500, 0)
            rect(c, 960 - w / 2 - 26, 768, w + 52, 68, N_LINE2, k, 2)
            text(c, s, 960, 816, 40, N_FG, 'mono', 500, 0, align='center', alpha=k)
        elif fn == 1:
            text(c, 'github.com/couplet-physical-ai/graft', 960, 900, 32, N_FG2, 'mono', 400, 0, align='center', alpha=k)
        else:
            text(c, 'Open source \u00b7 MIT', 960, 952, 28, N_FG3, 'mono', 400, 0.04, align='center', alpha=k)
    K.done()


# ============================================================ HOW IT COMPILES: four steps (graphite)
# Every fact below is from graft-ml 0.1.2 (docs/ARCHITECTURE.md, src/graft/{scanner,compiler}.py) and from a real
# `graft compile .` on graft's own src/ (src.graft.safetensors, read with safetensors.safe_open):
# 12 files, 5,210 SLOC, 244 encoded views (knn.embeddings_i8 I8 [244, 1024]), 593 14-line windows
# (fswin.win_labels I16 [593]), 4,974 keyword terms (bm25.idf F16 [4974]), 12 classes, 85 tensors, 4.01 MB.
# Qwen3-Embedding-0.6B: hidden size 1024, 28 layers (metadata total_layers=28), full trunk, no re-encode.
# N=244 < D/2 -> no whitening tensor in this file; ridge is the dual solve (Z Z^T + lam I) alpha = Y, W = Z^T alpha.
EXCERPT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'excerpt.txt')).read().rstrip('\n').split('\n')   # compiler.py lines 155-183
EX_L0 = 155
EX_X, EX_Y, EX_LH, EX_S = 96, 318, 21.5, 15
BIN_X = 1060
BINS = [('SYMBOLS', 360), ('COMMENTS', 520), ('ERROR STRINGS', 680), ('14-LINE WINDOWS', 840)]
# (source line, bin, chip text)
PIECES = [(155, 0, 'compile_from_examples'),
          (167, 1, 'Compile labeled examples into a .safetensors adapter'),
          (177, 2, 'Need at least 2 classes to compile a specialist')]
WINDOWS = [(155, 168), (162, 175), (169, 182)]
SCAN0, SCAN1 = 0.9, 3.4          # scanner sweep, local beats

def step_tag(c, f, K, n):
    mono_label(c, f'HOW IT COMPILES \u00b7 {n}/4', 1824, 150, 24, N_FG3, f, K.L(0.2), align='right')

def chip(c, s, x, y, size, color, line_c, a=1.0, maxw=740):
    w = text_width(s, 'mono', size, 500, 0.0)
    while w > maxw and len(s) > 4:
        s = s[:-2]; w = text_width(s + '\u2026', 'mono', size, 500, 0.0)
        if w <= maxw: s = s + '\u2026'; break
    rect(c, x, y - size * 1.05, w + 28, size * 1.6, '#2c2c29', a)
    rect(c, x, y - size * 1.05, w + 28, size * 1.6, line_c, a, 2)
    text(c, s, x + 14, y, size, color, 'mono', 500, 0.0, alpha=a)
    return w + 28

def line_y(ln):
    return EX_Y + (ln - EX_L0) * EX_LH

def card_k1(c, f):
    """Your code, in pieces: the scanner reads a real excerpt of compiler.py once, top to bottom."""
    K = Card(c, f, 19, 25, GRAPH, (N_FG3, 0.06), 0.02)
    title_block(c, f, K.L(0), 'Your code, in pieces.', day=False)
    step_tag(c, f, K, 1)
    mono_label(c, 'graft/compiler.py', EX_X, EX_Y - 40, 22, N_FG2, f, K.L(0.4))
    scan_y = lerp(line_y(EX_L0) - 20, line_y(EX_L0 + len(EXCERPT)) + 4, in_out_sine(prog(f, K.L(SCAN0), B(SCAN1 - SCAN0))))
    scanning = K.L(SCAN0) <= f < K.L(SCAN1) + 6
    hit = {p[0] for p in PIECES}
    for i, s in enumerate(EXCERPT):
        ln = EX_L0 + i
        a = prog(f, K.L(0.3) + i * 0.6, 8)
        if a <= 0: continue
        y = line_y(ln)
        text(c, f'{ln}', EX_X + 34, y, EX_S, N_LINE2, 'mono', 400, 0.0, align='right', alpha=a)
        col = N_FG3
        if ln in hit and f >= K.L(SCAN0) and scan_y > y - 10: col = N_FG
        text(c, s, EX_X + 52, y, EX_S, col, 'mono', 400, 0.0, alpha=a * (1.0 if col == N_FG else 0.75))
    if scanning:
        line(c, EX_X, scan_y, EX_X + 900, scan_y, SAGE, 0.9, 2)
    # windows: bracket drawn when the scanner reaches the window's last line
    for wi, (l0, l1) in enumerate(WINDOWS):
        t_land = f - K.L(SCAN0) - (B(SCAN1 - SCAN0) * ((l1 - EX_L0 + 1) / (len(EXCERPT) + 1)))
        if t_land < 0: continue
        x = EX_X - 22 - wi * 10 + 0
        k = prog(t_land, 0, 10)
        y0, y1 = line_y(l0) - 14, line_y(l1) + 6
        line(c, x, y0, x, lerp(y0, y1, out_cubic(k)), N_FG2, 0.9, 2)
    # bins
    for bi, (lab, y) in enumerate(BINS):
        mono_label(c, lab, BIN_X, y - 44, 24, N_FG3, f, K.L(0.6 + bi * 0.15))
        hline_draw(c, BIN_X, 1824, y + 34, N_LINE, prog(f, K.L(0.6 + bi * 0.15), 16), 1, 1)
    # chips fly from their source line to their bin once the scanner passes
    for (ln, bi, s_) in PIECES:
        frac = (ln - EX_L0 + 0.5) / (len(EXCERPT) + 1)
        t = f - (K.L(SCAN0) + B(SCAN1 - SCAN0) * frac)
        if t < 0: continue
        k = in_out_sine(clamp(t / 16))
        chip(c, s_, lerp(EX_X + 52, BIN_X, k), lerp(line_y(ln), BINS[bi][1], k), lerp(EX_S, 24, k), N_FG, N_LINE2)
    for wi, (l0, l1) in enumerate(WINDOWS):
        frac = (l1 - EX_L0 + 1) / (len(EXCERPT) + 1)
        t = f - (K.L(SCAN0) + B(SCAN1 - SCAN0) * frac) - 4
        if t < 0: continue
        k = in_out_sine(clamp(t / 16))
        x = lerp(EX_X - 22, BIN_X + wi * 254, k); y = lerp(line_y(l1), BINS[3][1], k)
        chip(c, f'lines {l0}\u2013{l1}', x, y, lerp(EX_S, 24, k), N_FG, N_LINE2)
    mono_label(c, "graft's own src/: 12 files \u00b7 5,210 lines \u00b7 244 pieces \u00b7 593 windows", 96, 1012, 24, N_FG2, f, K.L(4.0))
    K.done()


# ---------------------------------------------------------------- step 2: one pass through a frozen model
ENC2 = (720, 300, 300, 600)       # x, y, w, h  (28 layer lines)
Q2 = [('compile_from_examples', 0), ('Compile labeled examples\u2026', 1), ('Need at least 2 classes\u2026', 2), ('lines 155\u2013168', 3)]
MAT2 = (1240, 330, 584, 488)      # matrix: 61 drawn rows (4 pieces each) x 64 drawn cols (16 numbers each)
NROW2, NCOL2 = 61, 64
_r8 = random.Random(8)
VAL2 = [[_r8.random() for _ in range(NCOL2)] for _ in range(NROW2)]
STREAM0, STREAM_STEP = 1.6, 1.2  # local beat of the first row, frames per drawn row
VCOL = [N_LINE2, N_FG3, N_FG2, N_FG, SAGE]

def vec_color(v):
    return VCOL[min(4, int(v * 5))]

def card_k2(c, f):
    K = Card(c, f, 25, 31, GRAPH, (N_FG3, 0.06), 0.02)
    title_block(c, f, K.L(0), 'One pass through a frozen model.', day=False)
    step_tag(c, f, K, 2)
    ex, ey, ew, eh = ENC2
    e = out_cubic(prog(f, K.L(0.2), 14))
    rect(c, ex, ey + eh * (1 - e) / 2, ew, eh * e, '#2c2c29')
    rect(c, ex, ey + eh * (1 - e) / 2, ew, eh * e, N_LINE2, 1, 2)
    mono_label(c, 'QWEN3-EMBEDDING-0.6B', ex, ey + eh + 46, 24, N_FG2, f, K.L(0.5))
    mono_label(c, '28 LAYERS \u00b7 WEIGHTS FROZEN', ex, ey + eh + 84, 22, N_FG3, f, K.L(0.7))
    # which drawn row is inside the encoder right now: layers light in a band that follows it
    t_in = (f - K.L(STREAM0)) / STREAM_STEP
    live = 0 <= t_in < NROW2 + 6
    for q in range(28):
        y = ey + 22 + q * (eh - 44) / 27
        a = e
        col = N_LINE2
        if live: col = N_FG3      # busy only while pieces are passing through
        line(c, ex + 24, y, ex + ew - 24, y, col, a, 2)
    # four named pieces from step 1 wait on the left, then go in first
    for i, (s_, bi) in enumerate(Q2):
        y = 380 + i * 90
        go = K.L(STREAM0) + i * STREAM_STEP
        k = in_out_sine(prog(f, go - 14, 14))
        a = prog(f, K.L(0.3) + i * 3, 8)
        if a <= 0 or k >= 1: continue
        x = lerp(96, ex - 20, k)
        chip(c, s_, x, lerp(y, ey + eh / 2, k), lerp(24, 14, k), N_FG, N_LINE2, a * (1 - 0.6 * k), maxw=480)
    mono_label(c, 'PIECES IN: 244', 96, 830, 26, N_FG3, f, K.L(0.9))
    # one example vector, drawn large for the first piece: 1,024 numbers
    k = prog(f, K.L(STREAM0) + 6, 10)
    # matrix rows land one by one; each drawn row stands for 4 pieces
    mx, my, mw, mh = MAT2
    rh, cw = mh / NROW2, mw / NCOL2
    n_rows = int(clamp((f - K.L(STREAM0) - 8) / STREAM_STEP, 0, NROW2))
    for r in range(n_rows):
        for q in range(NCOL2):
            rect(c, mx + q * cw, my + r * rh, cw - 1.5, rh - 1.5, vec_color(VAL2[r][q]), 0.85)
    if n_rows < NROW2 and f >= K.L(STREAM0) + 8:
        # the row in flight from the encoder exit
        t = ((f - K.L(STREAM0) - 8) % STREAM_STEP) / STREAM_STEP
        x0 = lerp(ex + ew + 10, mx, out_cubic(t)); y0 = lerp(ey + eh / 2, my + n_rows * rh, out_cubic(t))
        for q in range(NCOL2):
            rect(c, x0 + q * cw, y0, cw - 1.5, rh - 1.5, vec_color(VAL2[n_rows][q]), 0.85)
    mono_label(c, 'EACH PIECE \u2192 1 VECTOR OF 1,024 NUMBERS'.replace('\u2192', '->'), mx, my - 30, 22, N_FG2, f, K.L(STREAM0))
    if f >= K.L(STREAM0) + 8:
        n = min(244, int(round(244 * n_rows / NROW2)))
        text(c, f'{n} \u00d7 1,024', mx + mw, my + mh + 64, 44, N_FG, 'mono', 500, -0.02, align='right')
    K.done()

# ---------------------------------------------------------------- step 3: solved, not trained
def sup_text(c, parts, x, y, size, color, alpha=1.0):
    """Inter formula with ('T'|'-1') superscripts: parts = [(text, is_sup)]."""
    xx = x
    for s_, sup in parts:
        if sup:
            xx += text(c, s_, xx + 2, y - size * 0.42, size * 0.58, color, 'inter', 500, 0.0, alpha=alpha) + 6
        else:
            xx += text(c, s_, xx, y, size, color, 'inter', 500, -0.01, alpha=alpha)
    return xx - x

FORMULA = [('W = Z', 0), ('T', 1), ('(ZZ', 0), ('T', 1), (' + \u03bbI)', 0), ('\u22121', 1), ('Y', 0)]

def mini_grid(c, x, y, cols, rows, cw, rh, f, f0, colorf, dur=10, alpha=1.0):
    k = out_back(prog(f, f0, dur), 1.3)
    if k <= 0: return
    for r in range(rows):
        for q in range(cols):
            sz = k
            rect(c, x + q * cw, y + r * rh, (cw - 1.5) * sz, (rh - 1.5) * sz, colorf(r, q), alpha)

def card_k3(c, f):
    K = Card(c, f, 31, 37, GRAPH, (N_FG3, 0.06), 0.02)
    title_block(c, f, K.L(0), 'Solved, not trained.', day=False)
    step_tag(c, f, K, 3)
    # Z (the stacked vectors) and Y (which file each piece came from)
    mono_label(c, 'Z \u00b7 244 \u00d7 1,024 VECTORS', 96, 318, 22, N_FG2, f, K.L(0.2))
    mini_grid(c, 96, 340, 32, 30, 10, 10, f, K.L(0.2), lambda r, q: vec_color(VAL2[r * 2][q * 2]), 12, 0.85)
    mono_label(c, 'Y \u00b7 244 \u00d7 12 FILE LABELS', 470, 318, 22, N_FG2, f, K.L(0.5))
    mini_grid(c, 470, 340, 12, 30, 14, 10, f, K.L(0.5),
              lambda r, q: SAGE if q == (r * 5 // 13) % 12 else '#2c2c29', 12)
    # the formula, as in compiler.py (_primal_or_dual_ridge, N <= D: dual solve)
    k = fade_in(f, K.L(1.0), 12)
    if k > 0:
        c.save(); c.translate(0, (1 - k) * 16)
        sup_text(c, FORMULA, 820, 520, 72, N_FG, k)
        c.restore()
    mono_label(c, 'RIDGE REGRESSION \u00b7 ONE np.linalg.solve', 820, 600, 24, N_FG3, f, K.L(1.5))
    # one solve: a single sweep under the formula
    s = prog(f, K.L(2.0), 20)
    if 0 < s:
        hline_draw(c, 820, 1500, 640, SAGE if s >= 1 else N_FG, s, 1, 4)
    # the result: W, 1,024 x 12 (one column per file)
    mono_label(c, 'W \u00b7 1,024 \u00d7 12', 1644, 318, 22, SAGE, f, K.L(2.6))
    mini_grid(c, 1644, 340, 12, 30, 15, 10, f, K.L(2.6) + 4, lambda r, q: vec_color(VAL2[r + 20][q * 3 + 1]), 14)
    # the two indexes, stored with it
    for i, (lab, sub, lb) in enumerate((('kNN INDEX', '244 vectors \u00b7 int8', 3.4), ('KEYWORD INDEXES', '4,974 + 2,910 terms \u00b7 593 windows', 3.8))):
        x = 96 + i * 620
        k = fade_in(f, K.L(lb), 12)
        if k <= 0: continue
        c.save(); c.translate(0, (1 - k) * 14)
        rect(c, x, 760, 560, 150, '#2c2c29', k)
        rect(c, x, 760, 560, 150, N_LINE2, k, 2)
        text(c, lab, x + 28, 820, 30, N_FG, 'mono', 500, 0.04, alpha=k)
        text(c, sub, x + 28, 870, 26, N_FG3, 'mono', 400, 0.0, alpha=k)
        c.restore()
    mono_label(c, '0 TRAINING EPOCHS \u00b7 0 GRADIENT STEPS', 820, 700, 24, N_FG2, f, K.L(4.3))
    K.done()

# ---------------------------------------------------------------- step 4: saved as tensors
TENSORS = [('knn.embeddings_i8', 'I8', '[244, 1024]'), ('knn.labels', 'I32', '[244]'),
           ('head.W_ridge', 'F16', '[1024, 12]'), ('head.proto', 'F16', '[12, 1024]'),
           ('bm25.weights', 'F16', '[9597]'), ('fswin.win_labels', 'I16', '[593]')]
FILE8 = (1560, 590)

def card_k4(c, f):
    K = Card(c, f, 37, 43, GRAPH, (N_FG3, 0.06), 0.02)
    title_block(c, f, K.L(0), 'Saved as tensors.', day=False)
    step_tag(c, f, K, 4)
    mono_label(c, 'NAME', 96, 330, 22, N_FG3, f, K.L(0.3))
    mono_label(c, 'DTYPE', 610, 330, 22, N_FG3, f, K.L(0.3))
    mono_label(c, 'SHAPE', 760, 330, 22, N_FG3, f, K.L(0.3))
    hline_draw(c, 96, 1060, 352, N_LINE2, prog(f, K.L(0.3), 16), 1, 1)
    for i, (nm, dt, sh) in enumerate(TENSORS):
        y = 412 + i * 74
        land = K.L(0.6 + i * 0.35)
        k = fade_in(f, land, 10)
        if k <= 0: continue
        c.save(); c.translate((1 - k) * -24, 0)
        text(c, nm, 96, y, 34, N_FG, 'mono', 500, 0.0, alpha=k)
        text(c, dt, 610, y, 34, SAGE, 'mono', 500, 0.0, alpha=k)
        text(c, sh, 760, y, 34, N_FG2, 'mono', 500, 0.0, alpha=k)
        c.restore()
        # each row's link to the file draws in once it lands
        ky = prog(f, land + 8, 14)
        if ky > 0:
            x1, y1 = FILE8[0] - FILE_W / 2 - 40, lerp(FILE8[1] - 80, FILE8[1] + 80, i / 5)
            e_ = out_cubic(ky)
            line(c, 1080, y - 12, lerp(1080, x1, e_), lerp(y - 12, y1, e_), N_LINE2, 1, 2)
    fe = out_back(prog(f, K.L(2.9), 16), 1.4)
    file_card(c, FILE8[0], FILE8[1], FILE_W, FILE_H, fe, mark_size=104)
    brackets(c, FILE8[0] - FILE_W / 2 - 30, FILE8[1] - FILE_H / 2 - 30, FILE8[0] + FILE_W / 2 + 30,
             FILE8[1] + FILE_H / 2 + 30, N_FG2, prog(f, K.L(3.1), 12), arm=26)
    mono_label(c, 'src.graft.safetensors', FILE8[0], FILE8[1] + FILE_H / 2 + 80, 30, N_FG, f, K.L(3.2), align='center')
    mono_label(c, '85 TENSORS \u00b7 4.01 MB', FILE8[0], FILE8[1] + FILE_H / 2 + 124, 26, N_FG2, f, K.L(3.4), align='center')
    mono_label(c, "graft compile . on graft's own src/ \u00b7 2.5 s on a MacBook", 96, 1000, 24, N_FG3, f, K.L(3.8))
    K.done()

# ---------------------------------------------------------------- C4 speed v8: one shared time axis
X8, LEN8 = 300, 1440
LA8, LB8 = 470, 690
RUN8 = 1.6 * FPS               # 96 frames: one Opus round trip (mean p50 1575 ms)
G8 = 0.09 * FPS                # 5.4 frames: one Graft answer (~90 ms)
RACE8 = 1.25

def card_c4v8(c, f):
    K = Card(c, f, 63, 71, GRAPH, (N_FG3, 0.065), 0.02)
    title_block(c, f, K.L(0), 'Graft answers before the big model replies.', day=False)
    e = out_cubic(0.4 + 0.6 * prog(f, K.L(0), 12))
    for yy in (LA8, LB8):
        rect(c, X8, yy - 48, LEN8 * e, 96, '#242421')
    ie = out_back(0.4 + 0.6 * prog(f, K.L(0.25), 12))
    mark(c, 190, LA8, 110 * ie)
    circle(c, 190, LB8, 46 * ie, '#2c2c29'); circle(c, 190, LB8, 46 * ie, N_LINE2, 1, 2)
    circle(c, 190, LB8, 29 * ie, N_LINE, 1, 2); circle(c, 190, LB8, 12 * ie, N_LINE, 1, 2)
    mono_label(c, 'GRAFT \u00b7 ONE ANSWER', X8, LA8 - 74, 30, SAGE, f, K.L(0.5))
    mono_label(c, 'BIG MODEL (OPUS) \u00b7 ONE REPLY', X8, LB8 - 74, 30, N_FG3, f, K.L(0.75))
    # one shared time axis for both lanes, with grid lines through both
    ax = LB8 + 96
    for i in range(17):
        x = X8 + LEN8 * i / 16
        if f >= K.L(0.5) + i * 1.0:
            line(c, x, ax, x, ax + (18 if i % 4 == 0 else 9), N_LINE2, 1, 2)
            if i % 4 == 0:
                line(c, x, LA8 - 48, x, LB8 + 48, N_LINE, 0.8, 1)
                text(c, f'{i * 0.1:.1f} s', x, ax + 56, 28, N_FG3, 'mono', 500, 0.0, align='center',
                     alpha=fade_in(f, K.L(0.5) + i * 1.0, 8))
    t = f - K.L(RACE8)
    sec = clamp(t / RUN8) * 1.6
    # clock (real time of the race, stops at 1.60 s)
    if f >= K.L(0.75):
        k = fade_in(f, K.L(0.75), 10)
        text(c, f'{sec:.2f} s', 1824, 300, 64, N_FG, 'mono', 500, -0.02, align='right', alpha=k)
    if t >= 0:
        # playhead through both lanes
        px = X8 + LEN8 * clamp(t / RUN8)
        if t < RUN8:
            line(c, px, LA8 - 60, px, LB8 + 60, N_FG2, 0.7, 2)
        # Graft: one sliver at 0.09 s, then done
        g = clamp(t / G8)
        gw = LEN8 * 0.09 / 1.6
        rect(c, X8, LA8 - 40, gw * g, 80, SAGE if g >= 1 else N_FG)
        if g >= 1:
            ck = prog(f, K.L(RACE8) + G8, 10)
            check(c, X8 + gw + 22, LA8 - 20, 40, SAGE, ck)
            k = fade_in(f, K.L(RACE8) + G8, 8)
            text(c, 'answered \u00b7 ~90 ms', X8 + gw + 84, LA8 + 11, 30, N_FG, 'mono', 500, 0.0, alpha=k)
        # Opus: keeps growing for the full 1.6 s
        o = clamp(t / RUN8)
        rect(c, X8, LB8 - 40, LEN8 * o, 80, N_LINE2)
        if o >= 1:
            k = fade_in(f, K.L(RACE8) + RUN8, 8)
            text(c, 'reply \u00b7 1.6 s', X8 + LEN8 - 24, LB8 + 11, 30, N_FG, 'mono', 500, 0.0, align='right', alpha=k)
    K.done()


CARDS = [('C1', 0, 10, card_c1), ('C2', 10, 19, card_c2), ('K1', 19, 25, card_k1), ('K2', 25, 31, card_k2),
         ('K3', 31, 37, card_k3), ('K4', 37, 43, card_k4), ('I3', 43, 47, card_i3), ('C3', 47, 59, card_c3),
         ('I4', 59, 63, card_i4), ('C4', 63, 71, card_c4v8), ('I5', 71, 75, card_i5), ('C5', 75, 85, card_c5),
         ('C6', 85, 93, card_c6)]
