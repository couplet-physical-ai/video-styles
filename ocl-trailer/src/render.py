"""render.py: deterministic renderer for the Orb Cut Lite trailer graphics (feature slides, wall title, lockup).

  python render.py plate <name> [<name> ...]   <out>/<name>.mov (ProRes 4444 + alpha for type overlays,
                                               ProRes 422 HQ for opaque plates), <out>/stills/<name>-fNNN.png
  python render.py stills <name> [f ...]       stills only (default: the spec's "stills" list)
  python render.py all                         every plate in PLATES
  python render.py list                        plates, frame counts, layout facts

Timing and copy live in specs/*.json (grid.json = fps/bpm, look.json = colours/type/motion).
Needs: Python 3, numpy, skia-python, uharfbuzz, fontTools, ffmpeg; fonts/InterVariable.ttf (Inter, OFL) and
assets/<mark>.svg (your logo mark; not in this repo).
Env: SCALE=2 renders 3840x2160 from the same layout. GFX_OUT = output dir (default: ./out). GFX_THREADS = ffmpeg threads.
Type overlays (kind "type") are judged over a flat dark grey here; composite them over their footage before the
cut (the editor drew ProRes alpha as black).
"""
import os, sys, subprocess, time
import numpy as np
from kit import *
from plates import load_plate

OUT = os.environ.get('GFX_OUT', os.path.join(os.getcwd(), 'out'))
THREADS = os.environ.get('GFX_THREADS', '4')
PLATES = [f'slide-f{n}' for n in range(1, 8)] + ['type-made-in', 'lockup']
TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
TO709 = 'scale=out_color_matrix=bt709:out_range=tv'
PRORES_709 = ['-bsf:v', 'prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709']   # else the mov says trc 'unknown'


# ---------------------------------------------------------------- frames
def render_premul(plate, f):
    surf = skia.Surface(OW, OH)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 0) if plate.alpha else hexc(tone(plate.ground)))
    c.scale(SCALE, SCALE)
    plate.draw(c, f)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def frame_rgba(plate, f):
    """Straight-alpha uint8 RGBA. Fast frames average sub-frames (premultiplied) for motion blur."""
    m = plate.m
    if plate.fast(f):
        n, sh = int(m['subframes']), float(m['shutter'])
        acc = np.zeros((OH, OW, 4), np.float32)
        for s in range(n):
            acc += render_premul(plate, f + ((s + 0.5) / n - 0.5) * sh)
        acc /= n
    else:
        acc = render_premul(plate, f).astype(np.float32)
    a = acc[..., 3:4]
    out = np.empty((OH, OW, 4), np.uint8)
    out[..., :3] = np.clip(np.where(a > 0, acc[..., :3] * 255.0 / np.maximum(a, 1e-6), 0) + 0.5, 0, 255)
    out[..., 3] = np.clip(acc[..., 3] + 0.5, 0, 255)
    return out


GREY = np.full((OH, OW, 3), 28, np.uint8)   # overlays are previewed over flat dark grey


def composite(rgba, bg_rgb):
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    return (bg_rgb.astype(np.float32) * (1 - a) + rgba[..., :3].astype(np.float32) * a + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- encoders
def encoder(path, kind, alpha_in):
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba' if alpha_in else 'rgb24',
            '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-']
    if kind == 'prores4444':
        args = ['-vf', TO709, '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16',
                '-vendor', 'apl0'] + PRORES_709
    elif kind == 'prores422hq':
        args = ['-vf', TO709, '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt', 'yuv422p10le', '-vendor', 'apl0'] + PRORES_709
    else:  # h264 preview, always 1080p
        vf = (f'scale=1920:1080:flags=lanczos,{TO709}' if SCALE > 1 else TO709)
        args = ['-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    return subprocess.Popen(base + args + TAGS + ['-threads', THREADS, path], stdin=subprocess.PIPE)


def save_png(arr, path):
    ct = skia.kRGBA_8888_ColorType
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.full(arr.shape[:2] + (1,), 255, np.uint8)], axis=2)
    skia.Image.fromarray(np.ascontiguousarray(arr), colorType=ct, alphaType=skia.kUnpremul_AlphaType).save(path, skia.kPNG)


def save_jpg(rgb, path):
    arr = np.concatenate([rgb, np.full(rgb.shape[:2] + (1,), 255, np.uint8)], axis=2)
    skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType).save(path, skia.kJPEG, 92)


def suffix():
    return '' if SCALE == 1 else f'-{SCALE}x'


# ---------------------------------------------------------------- commands
def cmd_plate(name, previews=True):
    p = load_plate(name)
    os.makedirs(f'{OUT}/previews', exist_ok=True); os.makedirs(f'{OUT}/stills', exist_ok=True)
    mov = f'{OUT}/{name}{suffix()}.mov'
    enc = encoder(mov, 'prores4444' if p.alpha else 'prores422hq', p.alpha)
    prev = encoder(f'{OUT}/previews/{name}{suffix()}.mp4', 'h264', False) if previews else None
    stills = set(int(x) for x in p.spec.get('stills', []))
    t0 = time.time()
    for f in range(p.frames):
        img = frame_rgba(p, float(f))
        enc.stdin.write((img if p.alpha else np.ascontiguousarray(img[..., :3])).tobytes())
        if prev:
            prev.stdin.write((composite(img, GREY) if p.alpha else np.ascontiguousarray(img[..., :3])).tobytes())
        if f in stills:
            save_png(img if p.alpha else img[..., :3], f'{OUT}/stills/{name}{suffix()}-f{f:03d}.png')
    enc.stdin.close(); enc.wait()
    if prev:
        prev.stdin.close(); prev.wait()
    print(f'{name}: {p.frames} frames ({p.frames / FPS:.2f} s) {"4444+alpha" if p.alpha else "422HQ"} '
          f'in {time.time() - t0:.1f}s -> {mov}  [{p.info()}]', flush=True)


def cmd_stills(name, frames):
    p = load_plate(name)
    os.makedirs(f'{OUT}/stills', exist_ok=True)
    for f in frames or p.spec.get('stills', []):
        f = int(f)
        img = frame_rgba(p, float(f))
        save_png(img if p.alpha else img[..., :3], f'{OUT}/stills/{name}{suffix()}-f{f:03d}.png')
        print('still', name, f, flush=True)


def cmd_list():
    for n in PLATES:
        p = load_plate(n)
        print(f'{n:16s} {p.frames:4d} fr {p.frames / FPS:5.2f} s  {"alpha" if p.alpha else "opaque"}  {p.info()}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == 'plate':
        for n in args:
            cmd_plate(n, previews=os.environ.get('GFX_NO_PREVIEW') != '1')
    elif mode == 'stills':
        cmd_stills(args[0], args[1:])
    elif mode == 'all':
        for n in PLATES:
            cmd_plate(n)
    elif mode == 'list':
        cmd_list()
    else:
        print(__doc__); sys.exit(1)
