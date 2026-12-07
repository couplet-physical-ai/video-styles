"""render.py stills <beats...>  -> out/stills/b<beat>.png
   render.py plate <ID>         -> plates/<ID>.mp4 (exact frames, 60 fps, CRF 12)
   render.py strip <beats...>   -> out/strip.jpg"""
import sys, os, subprocess, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
import cards

OUT = f'{ROOT}/out'; PL = f'{ROOT}/plates'
os.makedirs(OUT + '/stills', exist_ok=True); os.makedirs(PL, exist_ok=True)

def card_for_frame(f):
    for cid, b0, b1, fn in cards.CARDS:
        if round(B(b0)) <= f < round(B(b1)): return cid, b0, b1, fn
    return cards.CARDS[-1][0], *cards.CARDS[-1][1:]

SCALE = int(os.environ.get('SCALE', '1'))
OW, OH = W * SCALE, H * SCALE

def render_frame(f, fn=None, sub=1):
    if fn is None: fn = card_for_frame(f)[3]
    surf = skia.Surface(OW, OH)
    c = surf.getCanvas()
    c.scale(SCALE, SCALE)
    fn(c, float(f))
    return surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

def plate(cid, sub_whip=4):
    for (i, b0, b1, fn) in cards.CARDS:
        if i == cid: break
    f0, f1 = round(B(b0)), round(B(b1))
    n = f1 - f0
    path = f'{PL}/{cid}{os.environ.get("SUF","")}.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW}x{OH}', '-r', str(FPS),
           '-i', '-', '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        # motion blur only on whip-out frames (fast slide): average sub-frames
        if f >= f1 - 6:
            acc = np.zeros((OH, OW, 4), np.float32)
            for s in range(sub_whip):
                acc += render_frame(f + s / sub_whip, fn)
            img = (acc / sub_whip).astype(np.uint8)
        else:
            img = render_frame(f, fn)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    print(cid, n, 'frames', f'{time.time() - t0:.1f}s', path, flush=True)

def save_png(arr, path):
    img = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
    img.save(path, skia.kPNG)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        for b in sys.argv[2:]:
            f = round(B(float(b)))
            save_png(render_frame(f), f'{OUT}/stills/b{b}.png'); print('ok', b)
    elif mode == 'plate':
        plate(sys.argv[2])
    elif mode == 'strip':
        bs = [float(x) for x in sys.argv[2:]]
        cols = 4; tw, th = 480, 270
        rows = (len(bs) + cols - 1) // cols
        surf = skia.Surface(cols * tw, rows * (th + 28))
        c = surf.getCanvas(); c.clear(hexc('#000000'))
        for i, b in enumerate(bs):
            arr = render_frame(round(B(b)))
            img = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
            x, y = (i % cols) * tw, (i // cols) * (th + 28)
            c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
            text(c, f'b{b}  {B(b)/FPS:.2f}s', x + 8, y + th + 20, 16, '#AAAAAA', 'mono', 400, 0)
        surf.makeImageSnapshot().save(f'{OUT}/strip.png', skia.kPNG); print('strip ok')
