#!/usr/bin/env python3
"""Build the orb-cut/1 document for the Orb Cut Lite release trailer and put it (ocl doc put --base-version).

Every plate is uploaded to the cut's bin first (ocl media upload); media ids are looked up by file name.
The cut is OCL_CUT (id, id prefix or exact name). Usage: OCL_CUT=<cut> build_doc.py [--dry-run] [summary]
Frames are 60 fps film frames; 1 beat = 30 f, 1 bar = 120 f (120 BPM).
"""
import json, subprocess, sys, os

CUT = os.environ['OCL_CUT']
HERE = os.path.dirname(os.path.abspath(__file__))


def ocl(*args):
    out = subprocess.run(['ocl', *args, '--cut', CUT, '--json'], capture_output=True, text=True, timeout=120)
    if out.returncode:
        sys.exit(f'ocl {args[:2]} failed: {out.stderr or out.stdout}')
    return json.loads(out.stdout)


media = {m['name']: m['id'] for m in ocl('media', 'ls', '--limit', '500')['media'] if m['status'] == 'ready'}


def mid(name):
    return media[name]


def latest(prefix):
    """newest revision of a plate: 'slide-f1.mp4' < 'slide-f1-r2.mp4' < 'slide-f1-r3.mp4'"""
    c = [n for n in media if n == prefix + '.mp4' or n.startswith(prefix + '-r')]
    return max(c, key=lambda n: (len(n), n))


def clip(cid, track, name, start, i, o, **kw):
    c = dict(id=cid, track=track, media=mid(name), start=start, **{'in': i}, out=o, speed=1, volume=1, opacity=1,
             fit='contain', transition_in=None, fade_in=0, fade_out=0, generator=None, name=kw.pop('label', name))
    c.update(kw)
    return c


clips = []
# ---- M: montage 0-120 (2 x 30 f, then 4 x 15 f) of films made in OCL; each segment file starts 0.5 s before its moment
mont = [('M1-ems.mp4', 30, 30, None), ('M2-lookdev.mp4', 24, 30, None),
        ('M3-graft-route.mp4', 30, 15, {'scale': 1.45, 'x': 0.49, 'y': 0.3625}),
        ('M4-line-drawing.mp4', 30, 15, None), ('M5-robot-arm.mp4', 30, 15, {'scale': 1.3, 'x': 0.5, 'y': 0.65}),
        ('M6-graft-bars.mp4', 30, 15, None)]
t = 0
for k, (n, i, d, tr) in enumerate(mont, 1):
    kw = {'fit': 'cover'}
    if tr:
        kw['transform'] = tr
    clips.append(clip(f'c_m{k}', 't_v1', n, t, i, i + d, **kw))
    t += d
assert t == 120
# ---- W: wall of films 120-240, "Made in Orb Cut Lite." composited into the plate
clips.append(clip('c_wall', 't_v1', 'W1-madein.mp4', 120, 30, 150))

# ---- F1..F7: slide (90 f) then the UI plate
UI = {  # feature: (UI plate, used frames); every plate has 30 f handles, in-point 30
    1: ('F1-browser.mp4', 210),
    2: ('F2-multiplayer.mp4', 210),
    3: ('F3-agents.mp4', 150),
    4: ('F4-timeline.mp4', 150),
    5: ('F5-audio.mp4', 150),
    6: ('F6-versions.mp4', 150),
    7: ('F7-export.mp4', 150),
}
t = 240
for f in range(1, 8):
    clips.append(clip(f'c_s{f}', 't_v1', latest(f'slide-f{f}'), t, 30, 120))   # title slide, 90 f
    t += 90
    name, used = UI[f]
    clips.append(clip(f'c_u{f}', 't_v1', name, t, 30, 30 + used))
    t += used
assert t == 2040, t
# ---- L: lockup 2010-2250, 30 f crossfade out of F7; mark hit at plate f30 = film 2040
lk = clip('c_lockup', 't_v1', latest('lockup'), 2010, 0, 240)   # F7's last 30 f sit under this crossfade
lk['transition_in'] = {'kind': 'crossfade', 'frames': 30}
clips.append(lk)

# ---- A1 music (SPEC-v2 re-cut, -6 dB), A2 sfx
MUS = 'soft_minimal_px113441.mp3'
clips.append(clip('c_mus1', 't_a1', MUS, 0, 1321, 1321 + 1800, volume=0.5012, fade_in=1, label='Soft Minimal (from 22.03 s, drop at 4.0 s)'))
m2 = clip('c_mus2', 't_a1', MUS, 1799, 9481, 9481 + (2250 - 1799), volume=0.5012, fade_out=60, label='Soft Minimal (ending)')
m2['transition_in'] = {'kind': 'crossfade', 'frames': 1}
clips.append(m2)
clips.append(clip('c_whoosh', 't_a2', 'sfx_soft_air_whoosh8_px592506.mp3', 219, 0, 91, volume=0.1679, label='whoosh into the drop'))
clips.append(clip('c_hit', 't_a2', 'sfx_low_thumpy_kick_hit_px494833.mp3', 2035, 0, 105, volume=0.335, label='low hit on the final hit'))

tracks = [dict(id='t_v1', kind='video', name='V1'), dict(id='t_v2', kind='video', name='V2'),
          dict(id='t_o1', kind='overlay', name='Titles'), dict(id='t_a1', kind='audio', name='A1 music'),
          dict(id='t_a2', kind='audio', name='A2 sfx')]
for tr in tracks:
    tr.update(muted=False, locked=False, hidden=False)
names = ['Montage', 'Wall', 'F1 Browser', 'F2 Multiplayer', 'F3 Agents', 'F4 Timeline', 'F5 Audio', 'F6 Undo + versions',
         'F7 Export + share', 'Lockup']
bounds = [0, 120, 240, 540, 840, 1080, 1320, 1560, 1800, 2040, 2250]
colors = ['#5B8DEF', '#8E7CC3', '#4FB3A9', '#6AA84F', '#B48EF0', '#7AA2F7', '#4FB3A9', '#6AA84F', '#7AA2F7', '#9AA0A6']
scenes = [dict(id=f's_{k + 1}', name=n, start=bounds[k], end=bounds[k + 1], color=colors[k]) for k, n in enumerate(names)]
markers = [dict(id='m_drop', frame=240, name='Drop'), dict(id='m_hit', frame=2040, name='Final hit')]

cur = ocl('doc', 'get')
doc = dict(cur['doc'])
doc.update(tracks=tracks, clips=clips, scenes=scenes, chapters=[], markers=markers)
path = os.path.join(HERE, 'doc.json')
json.dump(doc, open(path, 'w'), indent=1)
dry = '--dry-run' in sys.argv
summary = ' '.join(a for a in sys.argv[1:] if a != '--dry-run') or 'assembled the trailer'
args = ['doc', 'put', '--doc', '@' + path, '--base-version', str(cur['version']), '--summary', summary]
if dry:
    args.append('--dry-run')
res = ocl(*args)
print(json.dumps({k: res.get(k) for k in ('written', 'dry_run', 'version', 'repaired', 'ignored_fields', 'batch_id')}))
