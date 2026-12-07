#!/usr/bin/env python3
"""Shot specs for the EMS mobile trailer. Usage: shots.py NAME [NAME...]  (renders plates/NAME.mp4)"""
import sys, os, math
import numpy as np
from render import *

B = 0.65196          # beat (s) at 92.03 bpm
E8 = B / 2
PL = f'{ROOT}/plates'
WHITE = (255, 255, 255); GRAY = (150, 148, 145); DIM = (105, 104, 102)

def bg(): return background().copy()

def scr(name, t):
    return src(name).frame(t)

def sweep_at(t, t0, t1, width=0.07, inten=0.28):
    if t < t0 - 0.2 or t > t1 + 0.2: return None
    return (key(t, [(t0, -0.35), (t1, 1.35)], e_io), width, inten)

SHOTS = {}
def shot(name, dur, handles=(0.2, 0.2), mb=1):
    def deco(fn):
        SHOTS[name] = dict(fn=fn, dur=dur, handles=handles, mb=mb); return fn
    return deco

# ---------------------------------------------------------------- P1 wake (0.000-2.088)
@shot('p01-wake', 2.088, handles=(0.0, 0.25), mb=2)
def p01(t):
    c = bg() * key(t, [(0, 0.0), (0.9, 1.0)], e_out)
    ry = key(t, [(0, -62), (2.35, -14)], e_out)
    rx = key(t, [(0, 16), (2.35, 4)], e_out)
    z = key(t, [(0, 2.7), (2.35, 1.05)], e_io)
    dim = key(t, [(0, 0.0), (0.3, 0.0), (1.3, 1.0)], e_io)
    fv = key(t, [(0, 0.5), (2.35, 0.40)], e_io)
    draw_phone(c, dict(screen=scr('A-fleet', 10.0), cx=key(t, [(0, 0.58), (2.35, 0.5)], e_io), cy=0.5, z=z,
                       rx=rx, ry=ry, rz=key(t, [(0, -8), (2.35, -1)], e_out), dim=dim, focus=(0.5, fv),
                       sweep=sweep_at(t, 0.1, 1.35, 0.06, 0.5)))
    return c

# ---------------------------------------------------------------- P2 type (2.088-4.044)
@shot('p02-type-fleet', 3 * B, handles=(0.1, 0.2), mb=2)
def p02(t):
    c = bg() * 0.55
    draw_text(c, dict(words=['Your', 'whole', 'fleet.'], size=150, weight='bold', color=WHITE,
                      x=W / 2, y=H / 2 + 50, align='center', starts=[0, E8, 2 * E8], style='rise', dur=0.42,
                      out=(3 * B - 0.2, 'blurup'), out_dur=0.26), t)
    return c

# ---------------------------------------------------------------- P3 fleet rise (4.044-6.000)
@shot('p03-fleet-rise', 3 * B, handles=(0.15, 0.1), mb=lambda t: 6 if t > 3 * B - 0.45 else 2)
def p03(t):
    c = bg()
    T = 3 * B
    cy = key(t, [(-0.15, 1.25), (0.55, 0.5), (T, 0.48)], [e_expo_out, e_io])
    rx = key(t, [(-0.15, 38), (0.7, 10), (T - 0.4, 4), (T, 0)], [e_out, e_io, e_in])
    ry = key(t, [(-0.15, 26), (0.8, -14), (T - 0.4, -8), (T, 0)], [e_out, e_io, e_in])
    rz = key(t, [(-0.15, -12), (0.8, 3), (T, 0)], [e_out, e_io])
    z = key(t, [(-0.15, 2.9), (T - 0.45, 2.35), (T, 0.55)], [e_io, e_expo_in])
    st = 42.5 + max(0, t) * 0.9
    draw_phone(c, dict(screen=scr('A-fleet', st), cx=0.5, cy=cy, z=z, rx=rx, ry=ry, rz=rz,
                       focus=(0.5, key(t, [(T - 0.45, 0.5), (T, 0.22)], e_in)),
                       sweep=sweep_at(t, 0.3, 1.4, 0.07, 0.25)))
    return c

# ---------------------------------------------------------------- P4 exec punch (6.000-7.304) DROP
@shot('p04-exec-punch', 2 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.18 else 1)
def p04(t):
    c = bg()
    z = key(t, [(-0.1, 0.40), (0.22, 0.80), (2 * B, 0.98)], [e_expo_out, e_io])
    fv = key(t, [(0, 0.33), (2 * B, 0.37)], e_io)
    ry = key(t, [(-0.1, -16), (0.3, -6), (2 * B, 4)], [e_expo_out, e_io])
    rx = key(t, [(-0.1, 10), (0.3, 4), (2 * B, 2)], [e_expo_out, e_io])
    draw_phone(c, dict(screen=scr('B-exec', 16.15 + max(0, t)), cx=0.5, cy=0.5, z=z, rx=rx, ry=ry, rz=0,
                       focus=(0.5, fv), sweep=sweep_at(t, 0.1, 1.0, 0.09, 0.18)))
    return c


# ---------------------------------------------------------------- P5 trio in depth (7.304-8.608)
@shot('p05-trio', 2 * B, handles=(0.1, 0.2), mb=lambda t: 4 if t < 0.3 else 1)
def p05(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.45))
    drift = key(t, [(0, 0.035), (2 * B + 0.2, -0.035)], e_io)
    phones = [
        dict(s=('A-fleet', 22.6), cx=lerp(0.5, 0.2, k) + drift * 0.6, z=2.75, ry=lerp(0, 24, k), dim=0.8),
        dict(s=('C-ops', 30.0 + t), cx=lerp(0.5, 0.8, k) + drift * 0.6, z=2.75, ry=lerp(0, -24, k), dim=0.8),
        dict(s=('B-exec', 17.0 + t), cx=0.5 + drift, z=lerp(2.7, 2.12, k), ry=lerp(-8, 0, k), dim=1.0),
    ]
    for ph in phones:
        draw_phone(c, dict(screen=scr(*ph['s']), cx=ph['cx'], cy=0.5, z=ph['z'], rx=3, ry=ph['ry'], rz=0,
                           dim=ph['dim'], sweep=sweep_at(t, 0.25, 1.3, 0.08, 0.16)))
    return c

# ---------------------------------------------------------------- P6 "Live." (8.608-9.912)
@shot('p06-type-live', 2 * B, handles=(0.1, 0.2), mb=lambda t: 4 if t > 2 * B - 0.2 else 2)
def p06(t):
    c = bg() * 0.55
    draw_text(c, dict(words=['Live.'], size=330, weight='bold', color=WHITE, x=W / 2, y=H / 2 + 115,
                      align='center', starts=[0], style='slam', dur=0.34, out=(2 * B - 0.16, 'whipleft'),
                      out_dur=0.2), t)
    return c

# ---------------------------------------------------------------- P7 ops power flow (9.912-12.520)
@shot('p07-ops', 4 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.32 or abs(t - 2 * B) < 0.25 else 1)
def p07(t):
    c = bg()
    T = 4 * B
    kin = e_expo_out(clamp((t + 0.1) / 0.42))
    kp = e_expo_io(clamp((t - (2 * B - 0.28)) / 0.56))
    cx = lerp(lerp(1.45, 0.69, kin), 0.5, kp)
    z = lerp(1.62, 0.62, kp)
    ry = lerp(lerp(-34, -16, kin) + t * 2.5, 0, kp)
    fv = lerp(0.5, 0.375, kp)
    draw_text(c, dict(words=['Power', 'flow.'], size=132, weight='bold', color=WHITE, x=150, y=H / 2 + 20,
                      align='left', starts=[0.22, 0.22 + E8], style='rise', dur=0.4,
                      out=(2 * B - 0.3, 'whipleft'), out_dur=0.24), t)
    draw_text(c, dict(words=['Every', 'kilowatt,', 'as', 'it', 'moves.'], size=46, weight='medium', color=GRAY,
                      x=154, y=H / 2 + 100, align='left', starts=[0.22 + 2 * E8 + i * 0.05 for i in range(5)],
                      style='rise', dur=0.4, out=(2 * B - 0.3, 'whipleft'), out_dur=0.24), t)
    draw_phone(c, dict(screen=scr('C-ops', 40.0 + t), cx=cx, cy=0.5, z=z, rx=lerp(5, 0, kp), ry=ry, rz=0,
                       focus=(0.5, fv), sweep=sweep_at(t, 0.35, 1.25, 0.07, 0.22)))
    return c

# ---------------------------------------------------------------- P8 balance of plant (12.520-13.824)
@shot('p08-bop', 2 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.3 else 1)
def p08(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.42))
    draw_phone(c, dict(screen=scr('D-bop', 158.6 + max(0, t) * 0.85), cx=0.5, cy=lerp(1.55, 0.5, k),
                       z=key(t, [(0, 1.3), (2 * B + 0.2, 1.12)], e_io), rx=lerp(34, 9, k),
                       ry=key(t, [(-0.1, 18), (2 * B, 8)], e_out), rz=lerp(-5, -1, k), focus=(0.5, 0.45),
                       sweep=sweep_at(t, 0.3, 1.2, 0.08, 0.18)))
    return c

# ---------------------------------------------------------------- P9 assets -> P3 01 (13.824-15.127)
@shot('p09-assets', 2 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.2 else 1)
def p09(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.36))
    kp = e_expo_out(clamp((t - 0.6) / 0.4))
    z = lerp(0.55, 1.42, k) - 0.16 * kp
    draw_phone(c, dict(screen=scr('K-rest', 106.9 + max(0, t)), cx=0.5, cy=0.5, z=z,
                       rx=lerp(0, 4, k), ry=lerp(-4, -12, k) + 8 * kp, rz=lerp(8, 0, k), focus=(0.5, lerp(0.3, 0.42, k)),
                       sweep=sweep_at(t, 0.55, 1.3, 0.08, 0.16)))
    return c

# ---------------------------------------------------------------- P10 faults (15.127-16.431)
@shot('p10-faults', 2 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.25 or abs(t - B) < 0.2 else 1)
def p10(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.4))
    kp = e_expo_io(clamp((t - (B - 0.22)) / 0.44))
    draw_phone(c, dict(screen=scr('K-rest', 61.25 + max(0, t)), cx=lerp(lerp(-0.4, 0.33, k), 0.5, kp), cy=0.5,
                       z=lerp(1.5, 0.62, kp), rx=lerp(6, 0, kp), ry=lerp(lerp(30, 16, k), 0, kp), rz=0,
                       focus=(0.5, lerp(0.5, 0.30, kp)), sweep=sweep_at(t, 0.15, 0.9, 0.07, 0.2)))
    draw_text(c, dict(words=['Faults,', 'first.'], size=120, weight='bold', color=WHITE, x=W - 160, y=H / 2 + 40,
                      align='right', starts=[0.12, 0.12 + E8], style='rise', dur=0.36,
                      out=(B - 0.2, 'blurup'), out_dur=0.2), t)
    return c

# ---------------------------------------------------------------- P11 "In your pocket." (16.431-17.735)
@shot('p11-type-pocket', 2 * B, handles=(0.1, 0.2), mb=lambda t: 4 if t > 2 * B - 0.2 else 2)
def p11(t):
    c = bg() * 0.55
    draw_text(c, dict(words=['In', 'your', 'pocket.'], size=170, weight='bold', color=WHITE, x=W / 2, y=H / 2 + 60,
                      align='center', starts=[0, E8, 2 * E8], style='drop', dur=0.36,
                      out=(2 * B - 0.18, 'whipup'), out_dur=0.2), t)
    return c

# ---------------------------------------------------------------- P12 tab montage on 8ths (17.735-19.039)
TABS = [('K-rest', 147.2), ('K-rest', 152.0), ('K-rest', 156.2), ('K-rest', 161.0)]
@shot('p12-tabs', 2 * B, handles=(0.05, 0.2), mb=1)
def p12(t):
    c = bg()
    j = int(clamp(t / E8, 0, 3.999)) if t >= 0 else 0
    tl = t - j * E8
    pulse = e_expo_out(clamp(tl / 0.2))
    z = 2.02 + 0.16 * (1 - pulse)
    rz = (-2.5 if j % 2 else 2.5) * (1 - pulse)
    s_ = TABS[j]
    draw_phone(c, dict(screen=scr(s_[0], s_[1] + max(0, tl)), cx=0.5, cy=0.5, z=z, rx=3,
                       ry=key(t, [(0, -10), (2 * B, 10)], e_io), rz=rz, focus=(0.5, 0.5)))
    return c

# ---------------------------------------------------------------- P13 SLA + Financials pair (19.039-21.647)
@shot('p13-pair', 4 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.35 else 1)
def p13(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.5))
    z = key(t, [(0, 1.95), (4 * B + 0.2, 2.25)], e_io)
    sw = sweep_at(t, 1.2, 2.3, 0.08, 0.2)
    draw_phone(c, dict(screen=scr('K-rest', 27.0 + max(0, t) * 0.8), cx=0.3, cy=lerp(-0.6, 0.5, k), z=z,
                       rx=lerp(-20, 2, k), ry=16, rz=lerp(6, 0, k), sweep=sw))
    draw_phone(c, dict(screen=scr('K-rest', 52.5 + max(0, t) * 0.8), cx=0.7, cy=lerp(1.6, 0.5, k), z=z,
                       rx=lerp(20, 2, k), ry=-16, rz=lerp(-6, 0, k), sweep=sw))
    return c

# ---------------------------------------------------------------- P14 reports (21.647-24.255)
@shot('p14-reports', 4 * B, handles=(0.1, 0.2), mb=lambda t: 5 if t < 0.3 else (12 if abs(t - 2 * B) < 0.26 else 1))
def p14(t):
    c = bg()
    k = e_expo_out(clamp((t + 0.1) / 0.42))
    kp = e_expo_io(clamp((t - (2 * B - 0.25)) / 0.5))
    draw_text(c, dict(words=['SLA', 'and', 'reporting,'], size=118, weight='bold', color=WHITE, x=W * 0.5, y=H / 2 - 10,
                      align='left', starts=[0.2, 0.2 + E8, 0.2 + 2 * E8], style='rise', dur=0.4,
                      out=(2 * B - 0.3, 'whipleft'), out_dur=0.24), t)
    draw_text(c, dict(words=['built', 'in.'], size=118, weight='bold', color=GRAY, x=W * 0.5, y=H / 2 + 120,
                      align='left', starts=[0.2 + 3 * E8, 0.2 + 4 * E8], style='rise', dur=0.4,
                      out=(2 * B - 0.3, 'whipleft'), out_dur=0.24), t)
    draw_phone(c, dict(screen=scr('K-rest', 116.5 + max(0, t)), cx=lerp(lerp(-0.3, 0.29, k), 0.5, kp), cy=0.5,
                       z=lerp(1.6, 0.62, kp), rx=lerp(4, 0, kp), ry=lerp(lerp(40, 20, k) - t * 3, 0, kp), rz=0,
                       focus=(0.5, lerp(0.5, 0.215, kp)), sweep=sweep_at(t, 0.35, 1.2, 0.08, 0.2)))
    return c

# ---------------------------------------------------------------- P15 carousel spin (24.255-26.863)
CAR = [('A-fleet', 22.6, 0.0), ('B-exec', 17.0, 1.0), ('C-ops', 40.0, 1.0), ('K-rest', 8.6, 0.0), ('K-rest', 35.0, 0.0)]
@shot('p15-carousel', 4 * B, handles=(0.1, 0.12), mb=lambda t: 1 if t < 1.2 else (3 if t < 1.9 else 6))
def p15(t):
    c = bg()
    T = 4 * B
    th = key(t, [(-0.1, -0.35), (T + 0.12, 2 * math.pi * 1.05)], e_in)
    r = 1.3
    z0 = key(t, [(-0.1, 3.9), (T - 0.5, 3.55), (T + 0.12, 2.6)], [e_out, e_expo_in])
    items = []
    for i, (sn, st, rate) in enumerate(CAR):
        a = th + i * 2 * math.pi / len(CAR)
        a = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(a) > math.radians(98): continue
        X = r * math.sin(a); Z = z0 - r * math.cos(a)
        items.append((Z, sn, st + max(0, t) * rate, X, a))
    for Z, sn, st, X, a in sorted(items, reverse=True):
        cx = 0.5 + F * X / Z / W
        dim = clamp(0.35 + 0.65 * math.cos(a))
        draw_phone(c, dict(screen=scr(sn, st), cx=cx, cy=0.5, z=Z, rx=2, ry=-math.degrees(a), rz=0, dim=dim,
                           sweep=sweep_at(t, 0.4, 1.6, 0.08, 0.2)))
    # fade to black into the lockup hit
    return c * key(t, [(T - 0.12, 1.0), (T, 0.15)], e_in)

# ---------------------------------------------------------------- P16 lockup (26.863-30.0)
_ICON = None
@shot('p16-lockup', 30.0 - 26.863, handles=(0.05, 0.0), mb=lambda t: 4 if t < 0.25 else 1)
def p16(t):
    global _ICON
    if _ICON is None: _ICON = load_rgba(f'{PL}/icon-color.png', 600)
    c = bg() * 0.6
    g = key(t, [(0, 1.0), (3.2, 1.045)], e_io)
    k = e_expo_out(clamp((t + 0.05) / 0.45))
    s_icon = (0.32 + (1 - k) * 0.45) * g
    flash = key(t, [(-0.05, 0.0), (0.0, 0.10), (0.25, 0.0)], e_out)
    c += flash * 255
    draw_image(c, _ICON, W / 2, H / 2 - 155 * g, s_icon, alpha=1.0, blur=(1 - k) * 22)
    draw_text(c, dict(words=['Exowatt', 'EMS'], size=150, weight='bold', color=WHITE, x=W / 2, y=H / 2 + 95,
                      align='center', starts=[0.0, E8 / 2], style='rise', dur=0.45, scale=g,
                      pivot=(W / 2, H / 2)), t)
    draw_text(c, dict(words=['Now', 'on', 'the', 'App', 'Store.'], size=60, weight='medium', color=(185, 183, 180),
                      x=W / 2, y=H / 2 + 210, align='center', starts=[B + i * 0.045 for i in range(5)],
                      style='rise', dur=0.45, scale=g, pivot=(W / 2, H / 2)), t)
    return c

if __name__ == '__main__':
    names = sys.argv[1:]
    for n in names:
        s = SHOTS[n]
        render(s['fn'], f'{PL}/{n}{os.environ.get("SUFFIX","")}.mp4', s['dur'], s['handles'], s['mb'])
