"""Graft launch film v5: cards. Film frame f (60 fps), film beat b = f / BEAT. Music = mk126 from beat 8."""
from lib import *

def tf(f, b):  # frames since beat b
    return f - B(b)

# ============================================================ C1 HOOK  b0-10  (night)
# steady stream: one question every half beat from b1; each one is a slow 1.6 s round trip
C1_E = [1 + 0.5 * i for i in range(16)] + [9.0, 9.25, 9.5, 9.75]
C1_E = sorted(set(C1_E))
AG = (250, 640); AG_S = 132
BM = (1440, 640); BM_R = 290
OUT = 48            # 0.8 s each way: 1.6 s round trip (Opus p50 ~1.6 s)
PK1 = 44            # packet size
LANE = 30           # out lane above the axis, return lane below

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

def card_c1(c, f):
    b0, b1 = 0, 10
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(GRAPH))
    digit_field(c, f, N_FG3, 0.075)
    c.save(); push(c, fl, tot, 0.045, cy=AG[1]); whip(c, fl, tot, direction=-1)
    hline_draw(c, 96, 1824, 96, N_LINE, prog(f, 0, 18))
    x0, x1 = AG[0] + AG_S / 2, BM[0] - BM_R
    yo, yb = AG[1] - LANE, AG[1] + LANE
    hline_draw(c, x0, x1, yo, N_LINE2, prog(f, B(0.5), 14), 1, 3)
    hline_draw(c, x0, x1, yb, N_LINE, prog(f, B(0.6), 14), 1, 2)
    arrivals = [B(e) + OUT for e in C1_E]
    returns = [B(e) + 2 * OUT for e in C1_E]
    big_model(c, BM[0], BM[1], BM_R, f, B(0.25), N_LINE2, NIGHT, N_LINE, arrivals)
    agent(c, AG[0], AG[1], f, 0, N_LINE2, NIGHT, N_FG, returns, N_FG3, size=AG_S)
    # token pile under the wire: every hit dumps a block of tokens, the pile jumps
    gx0, gy0, pitch, cell, rows = 330, 820, 20, 15, 8
    cols = int((1100 - gx0) // pitch)
    cap = rows * cols
    n = 0
    for a in arrivals:
        if f < a: break
        k = clamp((f - a) / 7)
        for j in range(24):
            idx = n + j
            if idx >= cap: break
            cx_, cy_ = gx0 + (idx // rows) * pitch, gy0 + (rows - 1 - idx % rows) * pitch
            pop = out_back(k, 2.2)
            sz = cell * (0.4 + 0.6 * pop)
            col = N_FG if f - a < 8 else N_FG3
            rect(c, cx_ + (cell - sz) / 2, cy_ + (cell - sz) / 2 - (1 - k) * 14, sz, sz, col, 0.9 if f - a < 8 else 0.6)
        n += 24
    for e in C1_E:
        t = f - B(e)
        if 0 <= t < OUT:
            k = in_out_sine(t / OUT)
            px = lerp(x0 + PK1 / 2, x1 - PK1 / 2, k)
            # token train dragged behind
            for i in range(1, 22):
                tx = px - PK1 / 2 - i * 16
                if tx < x0 + 4: break
                rect(c, tx - 5, yo - 5 + ((i * 7) % 5 - 2) * 5, 10, 10, N_FG3, 0.65 * (1 - i / 22))
            packet(c, px, yo, PK1, N_FG)
        elif OUT <= t < 2 * OUT:
            k = in_out_sine((t - OUT) / OUT)
            px = lerp(x1 - PK1 / 2, x0 + PK1 / 2, k)
            packet(c, px, yb, PK1 - 8, N_FG2, hollow=True)
    rise_text(c, 'Every question.', 96, 250, 132, N_FG, f, B(2))
    rise_text(c, 'Full price.', 96, 392, 132, N_FG2, f, B(4))
    c.restore()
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

def collapse_s(f):
    s = 0.0
    prev = 0.0
    for b, v in STAGES:
        k = out_expo(prog(f, B(b), 9))
        s = lerp(prev, v, k) if f >= B(b) else s
        if f >= B(b): prev = v
    return s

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

def card_c2(c, f):
    b0, b1 = 10, 20
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(BLACK))
    digit_field(c, f, N_FG3, 0.05)
    c.save(); push(c, fl, tot, 0.025)
    s = collapse_s(f)
    scan_x = lerp(FX0 - 20, FX0 + 76 * TILE_P + 20, in_out_sine(prog(f, B(15.5), B(2))))
    scanning = B(15.5) <= f < B(17.5)
    for (bi, o, x, y, col, tx, ty, rnd) in TILES:
        start = B(10.5 + bi * 0.45) + (o / max(1, BLOCK_N[bi])) * 10
        k = prog(f, start, 5)
        if k <= 0: continue
        a = 0.35 + 0.65 * k
        cc = col
        if f >= B(15.5) and x < scan_x:
            cc = N_FG2 if rnd < 0.5 else N_FG3
        if scanning and abs(x - scan_x) < 26:
            cc = N_FG
        sz = lerp(TILE, 3.5, s)
        px = lerp(x + TILE / 2, tx, s ** (0.8 + rnd * 0.5)); py = lerp(y + TILE / 2, ty, s ** (0.8 + rnd * 0.5))
        if s >= 0.999: continue
        rect(c, px - sz / 2, py - sz / 2, sz, sz, cc, a)
    if scanning:
        line(c, scan_x, FY0 - 24, scan_x, FY0 + 30 * TILE_P + 18, N_FG, 0.9, 2)
    # the file
    fe = out_back(prog(f, B(19.5) - 2, 10), 1.8)
    file_card(c, FILE_C[0], FILE_C[1], FILE_W, FILE_H, fe, mark_size=104)
    brackets(c, FILE_C[0] - FILE_W / 2 - 34, FILE_C[1] - FILE_H / 2 - 34, FILE_C[0] + FILE_W / 2 + 34,
             FILE_C[1] + FILE_H / 2 + 34, N_FG, prog(f, B(19.5), 7), arm=30)
    w1 = rise_text(c, 'Your repo,', 96, 236, 120, N_FG, f, B(11))
    if w1 == 0: w1 = text_width('Your repo,', 'inter', 120)
    rise_text(c, 'in one file.', 96 + w1 + 34, 236, 120, N_FG2, f, B(14))
    c.restore()
    # white flash into the drop
    k = prog(f, B(20) - 7, 7)
    if k > 0:
        rect(c, 0, 0, W, H, PAPER, in_cubic(k))

# ============================================================ C3 DROP "Graft."  b20-34 (paper + night panel)
P3 = dict(x=96, y=380, w=1728, h=628)
A3 = (240, 700); CH3 = (590, 700); BM3 = (1500, 700); BM3_R = 250
AS3, CS3 = 120, 196          # agent / chip box sizes
PK = 40                       # packet size
LN3 = 26                      # out lane above axis, return lane below
T_HOP = 6                     # agent <-> chip: ~0.1 s
T_UP = 48                     # chip <-> big model: 0.8 s each way
# bursts: 4 per beat on the drop (b20.5-22), then 3 per beat; ~1 in 3 is unsure (illustrative density)
E3 = []
for bb in range(21, 34):
    n = 4 if bb < 23 else 3
    for j in range(n):
        E3.append(bb + j * (0.75 / n) - 0.0)
E3 = [e for e in E3 if e < 33.6]
U3 = {i for i in range(len(E3)) if i % 3 == 2}

def card_c3(c, f):
    b0, b1 = 20, 34
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(PAPER))
    scan_line(c, f, B(4), 96, 1824, 60, 360, D_LINE2, 0.0, vertical=True)
    c.save(); push(c, fl, tot, 0.045, cy=700); whip(c, fl, tot, direction=1)
    me = slam(fl, 8)
    c.save(); c.translate(0, (1 - me) * 40)
    mark(c, 172, 196, 156, ivory=INK)
    c.restore()
    rise_text(c, 'Graft.', 276, 282, 250, INK, f, B(20) + 1, pre=3, dur=7, wght=500, track=-0.05)
    hline_draw(c, 96, 1824, 336, D_LINE2, prog(f, B(20), 16))
    # scanning hairline over the mast area (paper ambient)
    sx = lerp(980, 1824, (f % B(4)) / B(4))
    line(c, sx, 110, sx, 320, D_LINE2, 0.6, 1)
    pe = slam(fl - 2, 8)
    c.save(); c.translate(0, (1 - pe) * 30)
    rect(c, P3['x'], P3['y'], P3['w'], P3['h'], NIGHT)
    y = A3[1]
    yo, yb = y - LN3, y + LN3
    xa, xc0, xc1, xb = A3[0] + AS3 / 2, CH3[0] - CS3 / 2, CH3[0] + CS3 / 2, BM3[0] - BM3_R
    hline_draw(c, xa, xc0, yo, N_LINE2, prog(f, B(20.2), 8), 1, 3)
    hline_draw(c, xa, xc0, yb, N_LINE2, prog(f, B(20.25), 8), 1, 3)
    hline_draw(c, xc1, xb, yo, N_LINE2, prog(f, B(20.3), 12), 1, 3)
    hline_draw(c, xc1, xb, yb, N_LINE, prog(f, B(20.35), 12), 1, 2)
    pulses, chip_fl, local_done, agent_fl = [], [], [], []
    for i, e in enumerate(E3):
        s0 = B(e)
        if i in U3:
            pulses.append(s0 + T_HOP + 8 + T_UP)
            agent_fl.append(s0 + T_HOP + 8 + 2 * T_UP)
        else:
            chip_fl.append(s0 + T_HOP); local_done.append(s0 + 2 * T_HOP + 2)
    big_model(c, BM3[0], BM3[1], BM3_R, f, B(20.05), N_LINE2, '#2c2c29', N_LINE, pulses)
    agent(c, A3[0], A3[1], f, B(20.05), N_LINE2, '#2c2c29', N_FG, agent_fl, N_FG3, size=AS3)
    for d in local_done:
        if 0 <= f - d < 10:
            cs = AS3 * 0.42
            rect(c, A3[0] - cs / 2, A3[1] - cs / 2, cs, cs, SAGE)
    # graft chip: flash + bump on every local answer
    ce = out_back(0.3 + 0.7 * prog(f, B(20.1), 10))
    if ce > 0:
        lit = 0.0
        for x in chip_fl:
            k = (f - x) / 10
            if 0 <= k <= 1: lit = max(lit, 1 - k)
        s_ = CS3 * ce * (1 + 0.05 * lit)
        rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, '#2c2c29')
        if lit > 0:
            rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, SAGE, 0.22 * lit)
            rect(c, CH3[0] - s_ / 2 - 10 * (1 - lit), CH3[1] - s_ / 2 - 10 * (1 - lit), s_ + 20 * (1 - lit), s_ + 20 * (1 - lit), SAGE, 0.6 * lit, 2)
        rect(c, CH3[0] - s_ / 2, CH3[1] - s_ / 2, s_, s_, SAGE if lit > 0.3 else N_LINE2, 1, 3)
        mark(c, CH3[0], CH3[1], 132 * ce * (1 + 0.05 * lit))
    # answered-locally counter grid under the chip
    gx, gy, gp, gc, gcols = CH3[0] - CS3 / 2, 830, 24, 18, 8
    done = [x for x in local_done if f >= x]
    for j, d in enumerate(done):
        k = clamp((f - d) / 6)
        sz = gc * out_back(k, 2.0)
        cx_, cy_ = gx + (j % gcols) * gp, gy + (j // gcols) * gp
        rect(c, cx_ + (gc - sz) / 2, cy_ + (gc - sz) / 2, sz, sz, SAGE if k >= 1 else N_FG, 1.0)
    for i, e in enumerate(E3):
        t = f - B(e)
        if t < 0: continue
        if i not in U3:
            if t < T_HOP:
                px = lerp(xa + PK / 2, xc0 - PK / 2, out_cubic(t / T_HOP))
                packet(c, px, yo, PK, N_FG, trail_dx=14, trail_n=3)
            elif T_HOP <= t < T_HOP + 2:
                pass
            elif t < 2 * T_HOP + 2:
                px = lerp(xc0 - PK / 2, xa + PK / 2, out_cubic((t - T_HOP - 2) / T_HOP))
                packet(c, px, yb, PK, SAGE, trail_dx=-18, trail_n=4)
        else:
            t1 = T_HOP + 8
            if t < T_HOP:
                px = lerp(xa + PK / 2, xc0 - PK / 2, out_cubic(t / T_HOP))
                packet(c, px, yo, PK, N_FG, trail_dx=14, trail_n=3)
            elif t < t1:
                wob = math.sin((t - T_HOP) * 1.7) * 5
                packet(c, xc1 + PK / 2 + 6, yo + wob, PK, N_FG3, hollow=True)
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
    # labels
    elbow(c, gx - 22, gy + 9, gx, 966, N_LINE2, prog(f, B(23), 6))
    if f >= B(23) + 4:
        k = out_cubic(prog(f, B(23) + 4, 6))
        boxed_label(c, 'ANSWERED LOCALLY', gx + 2 - 20 * (1 - k), 966, N_FG, N_LINE2, 30, k)
    ux = 980
    elbow(c, ux, yo - PK / 2 - 4, ux + 52, 470, N_LINE2, prog(f, B(25), 6))
    if f >= B(25) + 4:
        k = out_cubic(prog(f, B(25) + 4, 6))
        boxed_label(c, 'UNSURE', ux + 52 + 2 - 20 * (1 - k), 470, N_FG2, N_LINE2, 30, k)
    c.restore()
    c.restore()
# ============================================================ C4 SPEED  b34-48 (night)
X0, LEN = 300, 1400
LA, LB = 600, 820
BLK = LEN * 90 / 1600.0       # one ~90 ms local answer, to scale with a 1.6 s big-model round trip
BF = 90 * FPS / 1000.0        # 5.4 frames
RUN_F = 1.6 * FPS             # 96 frames
RACES = [35, 39.25, 43.5]

def card_c4(c, f):
    b0, b1 = 34, 48
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(GRAPH))
    digit_field(c, f, N_FG3, 0.07)
    c.save(); push(c, fl, tot, 0.03); whip(c, fl, tot, direction=-1)
    e = slam(fl, 8)
    for yy in (LA, LB):
        rect(c, X0, yy - 34, LEN * e, 68, '#242421')
    for i in range(17):
        x = X0 + LEN * i / 16
        hh = 16 if i % 4 == 0 else 8
        if f >= B(34) + i * 0.8:
            line(c, x, LB + 46, x, LB + 46 + hh, N_LINE2, 1, 2)
    ie = out_back(0.4 + 0.6 * prog(f, B(34), 10))
    mark(c, 190, LA, 104 * ie)
    if ie > 0:
        circle(c, 190, LB, 50 * ie, '#2c2c29')
        circle(c, 190, LB, 50 * ie, N_LINE2, 1, 2)
        circle(c, 190, LB, 32 * ie, N_LINE, 1, 2)
        circle(c, 190, LB, 14 * ie, N_LINE, 1, 2)
    run, nxt = None, None
    for j, r in enumerate(RACES):
        if f >= B(r): run = r; nxt = RACES[j + 1] if j + 1 < len(RACES) else None
    if run is not None:
        t = f - B(run)
        shrink = 1.0
        if nxt is not None and f >= B(nxt) - 7:
            shrink = 1 - in_cubic(prog(f, B(nxt) - 7, 7))
        for k_ in range(17):
            bt = t - k_ * BF
            if bt < 0: break
            g = clamp(bt / BF)
            x = X0 + k_ * BLK
            if x - X0 > LEN * shrink: break
            col = SAGE if g >= 1 else N_FG
            rect(c, x + 2, LA - 26, (BLK - 4) * g, 52, col)
        g = clamp(t / RUN_F) * shrink
        if g > 0:
            rect(c, X0 + 2, LB - 26, (LEN - 4) * g, 52, N_LINE2)
            rect(c, X0 + 2 + (LEN - 4) * g - 6, LB - 26, 6, 52, N_FG2 if t < RUN_F else N_FG3)
    k = prog(f, B(35) + BF, 8)
    if k > 0:
        c.save(); c.translate(0, (1 - out_cubic(k)) * 40)
        c.clipRect(skia.Rect.MakeLTRB(0, 180, W, 520))
        w = text(c, '~90', 96, 470, 250, N_FG, 'mono', 500, -0.075)
        text(c, 'ms', 96 + w + 20, 470, 80, N_FG2, 'mono', 500, 0)
        c.restore()
    k = prog(f, B(35) + RUN_F, 8)
    if k > 0:
        c.save(); c.translate(0, (1 - out_cubic(k)) * 24)
        text(c, '1.6 s', X0 + LEN, LB - 62, 80, N_FG2, 'mono', 500, -0.04, align='right')
        c.restore()
    c.restore()

# ============================================================ C5 TOKENS  b48-66 (paper)
GA = dict(x=270, y=344, cols=98, rows=12, n=1176)   # 117,647 prompt tokens: 1 cell ~ 100 tokens
GB = dict(x=270, y=690, cols=9, rows=12, n=106)     # 10,622
TP, TC = 14, 10
TESTS = 691

def token_grid(c, g, f, f0, dur, color, alpha=1.0):
    n_on = int(round(g['n'] * out_quart(prog(f, f0, dur))))
    for i in range(n_on):
        rect(c, g['x'] + (i // g['rows']) * TP, g['y'] + (i % g['rows']) * TP, TC, TC, color, alpha)
    return n_on

def test_field(c, x, y, f, f0, dur):
    """691 tests as a field of tiny cells: hollow until they pass, then filled."""
    n_on = int(round(TESTS * out_cubic(prog(f, f0, dur))))
    for i in range(TESTS):
        cx_, cy_ = x + (i // 28) * 6, y + (i % 28) * 6
        if i < n_on: rect(c, cx_, cy_, 4.4, 4.4, INK)
        else: rect(c, cx_, cy_, 4.4, 4.4, D_LINE)
    return n_on

def fmt(n): return f'{n:,}'

def card_c5(c, f):
    b0, b1 = 48, 64
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(PAPER))
    scan_line(c, f, B(4), 96, 1824, 120, 1000, D_LINE2, 0.45)
    c.save(); push(c, fl, tot, 0.035); whip(c, fl, tot, direction=1)
    k = slam(fl, 8)
    c.save(); c.translate(0, (1 - k) * 20)
    w = text(c, 'PROMPT TOKENS', 96, 168, 30, D_FG3, 'mono', 500, 0.08)
    hline_draw(c, 96 + w + 22, 96 + w + 22 + 170, 158, D_LINE2, prog(f, B(48), 10))
    c.restore()
    ie = out_back(prog(f, B(48.25), 12))
    if ie > 0:
        cy = GA['y'] + 6 * TP - 2
        circle(c, 170, cy, 50 * ie, D_LINE2, 1, 2); circle(c, 170, cy, 32 * ie, D_LINE, 1, 2); circle(c, 170, cy, 14 * ie, D_LINE, 1, 2)
        cy = GB['y'] + 6 * TP - 2
        mark(c, 146, cy, 78 * ie, ivory=INK)
        circle(c, 210, cy, 24 * ie, D_LINE2, 1, 2); circle(c, 210, cy, 10 * ie, D_LINE, 1, 2)
    nA = token_grid(c, GA, f, B(49), B(2.5), D_FG2)
    if f >= B(49):
        val = 117647 if nA >= GA['n'] else int(117647 * nA / GA['n'])
        text(c, fmt(val), GA['x'], GA['y'] - 28, 88, INK, 'mono', 500, -0.06)
    nB = token_grid(c, GB, f, B(52.5), B(0.75), D_FG2)
    if f >= B(52.5):
        val = 10622 if nB >= GB['n'] else int(10622 * nB / GB['n'])
        text(c, fmt(val), GB['x'], GB['y'] - 28, 88, INK, 'mono', 500, -0.06)
    k = prog(f, B(54.5) - 3, 8)
    if k > 0:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 560, 1500, 900))
        c.translate(0, (1 - out_cubic(k)) * 120)
        text(c, '\u221291%', 470, 862, 300, INK, 'mono', 500, -0.075)
        c.restore()
    # tests: same 691 pass in both runs
    if f >= B(56.5) - 4:
        ke = out_cubic(prog(f, B(56.5) - 4, 6))
        c.save(); c.translate((1 - ke) * 30, 0)
        nA2 = test_field(c, 1670, GA['y'], f, B(56.5), B(1.25))
        test_field(c, 1670, GB['y'], f, B(56.75), B(1.25))
        c.restore()
        k = prog(f, B(56.5) - 4, 7)
        c.save(); c.translate(0, (1 - out_cubic(k)) * 24)
        val = TESTS if nA2 >= TESTS else nA2
        tw_ = text_width('tests pass', 'inter', 64, 500, -0.03)
        nw = text_width('691/691', 'mono', 64, 500, -0.04)
        x0 = 1824 - tw_ - 24 - nw
        text(c, f'{val}/691', x0, 980, 64, INK, 'mono', 500, -0.04)
        c.restore()
        k = prog(f, B(57.5) - 4, 7)
        if k > 0:
            c.save(); c.translate(0, (1 - out_cubic(k)) * 24)
            text(c, 'tests pass', 1824, 980, 64, D_FG2, 'inter', 500, -0.03, align='right')
            c.restore()
    c.restore()

# ============================================================ C6 END  b66-84 (black)
def card_c6(c, f):
    b0, b1 = 64, 73
    fl, tot = f - B(b0), B(b1) - B(b0)
    c.clear(hexc(BLACK))
    digit_field(c, f, N_FG3, 0.045, drift=0.15)
    c.save(); push(c, fl, tot, 0.025)
    lw = 760; lh = lw * 128 / 335
    lx, ly = 960 - lw / 2 + 10, 400 - lh / 2
    e = slam(fl, 10)
    c.save(); c.translate(0, (1 - e) * 30)
    draw_svg(c, LOCKUP_SVG, lx, ly, lw, 335.0, clamp(e * 1.3))
    c.restore()
    brackets(c, 960 - 470, 400 - 200, 960 + 470, 400 + 200, N_FG2, prog(f, B(64.25), 8), arm=36)
    rise_text(c, 'Ask the big model less.', 960, 712, 80, N_FG, f, B(65), align='center')
    k = prog(f, B(65.5) - 3, 7)
    if k > 0:
        a = out_cubic(k)
        s = 'pip install graft-ml'
        w = text_width(s, 'mono', 40, 500, 0)
        bx = 960 - w / 2 - 26
        rect(c, bx, 768, w + 52, 68, N_LINE2, a, 2)
        text(c, s, 960, 816, 40, N_FG, 'mono', 500, 0, align='center', alpha=a)
    k = prog(f, B(66) - 3, 7)
    if k > 0:
        text(c, 'github.com/couplet-physical-ai/graft', 960, 900, 32, N_FG2, 'mono', 400, 0, align='center', alpha=out_cubic(k))
    k = prog(f, B(66.5) - 3, 7)
    if k > 0:
        text(c, 'Open source \u00b7 MIT', 960, 952, 28, N_FG3, 'mono', 400, 0.04, align='center', alpha=out_cubic(k))
    c.restore()

CARDS = [('C1', 0, 10, card_c1), ('C2', 10, 20, card_c2), ('C3', 20, 34, card_c3),
         ('C4', 34, 48, card_c4), ('C5', 48, 64, card_c5), ('C6', 64, 73, card_c6)]
