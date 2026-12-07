#!/usr/bin/env python3
"""Render the cards of the Physical AI film.

  python render.py                       # every card -> ../../gfx (MP4s, -top.movs, posters, contact.jpg, manifest.json)
  python render.py --ids G04,G06 -j 4    # some cards
  python render.py --stills G04:0,20,60 --out /tmp/x   # PNG stills (raw + composite with footage), no video

Frames are drawn with Skia and piped raw (RGBA) into ffmpeg: opaque cards -> H.264 yuv420p BT.709 CRF 12 +faststart;
<ID>-top layers -> ProRes 4444 yuva444p10le (straight alpha). Each card has exactly round(b1*BEAT)-round(b0*BEAT) frames.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import skia  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import cards  # noqa: E402
from ds import BEAT, FPS, H, W  # noqa: E402

ROOT = HERE.parents[1]
SRC = Path(os.environ.get("MEDIA_DIR", ROOT / "media"))  # footage + stills, not in this repo
CONTACT_STEP = 15  # frames (~0.5 s)
SETP = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
COLOR_TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def ff_h264(path: Path, n: int):
    return subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-framerate", str(FPS),
         "-i", "-", "-frames:v", str(n),
         "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p," + SETP,
         "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-tune", "animation", "-g", "30", *COLOR_TAGS,
         "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)


def ff_prores(path: Path, n: int):
    return subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-framerate", str(FPS),
         "-i", "-", "-frames:v", str(n),
         "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuva444p10le," + SETP,
         "-c:v", "prores_ks", "-profile:v", "4444", "-alpha_bits", "16", "-vendor", "apl0", "-pix_fmt", "yuva444p10le",
         *COLOR_TAGS, str(path)], stdin=subprocess.PIPE)


# ---------------------------------------------------------------- footage frames for review composites only
_FILM_CACHE: dict = {}


def film_frame(film: str, t: float, w: int, h: int, fit: str = "cover") -> np.ndarray:
    """One footage frame sized to a w x h window. fit cover: scale to fill, centre crop (v4: the frieze in a 16:9 tile);
    contain: scale to fit, centred on black."""
    key = (film, round(t * 24), w, h, fit)
    if key in _FILM_CACHE:
        return _FILM_CACHE[key]
    src = SRC / cards.FILMS[film]
    if fit == "contain":
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
              f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1")
    else:
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1"
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(src), "-frames:v", "1",
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    arr = np.frombuffer(out, np.uint8)
    if arr.size != w * h * 3:   # past the end: hold the last frame
        arr = np.zeros((h, w, 3), np.uint8) + 40
    else:
        arr = arr.reshape(h, w, 3)
    _FILM_CACHE[key] = arr
    return arr


def composite(card, f: int, base: np.ndarray, top: np.ndarray | None) -> np.ndarray:
    """What the film shows: card, then the footage in every window live at f, then the top layer."""
    img = base[..., :3].astype(np.float32)
    ff = card.f0 + f
    for win in card.windows:
        a0, a1 = round(win.b0 * BEAT), round(win.b1 * BEAT)
        if a0 <= ff < a1:
            x, y, w, h = win.rect
            t = win.in_s + (ff - a0) / FPS
            img[y:y + h, x:x + w] = film_frame(win.film, t, w, h, win.fit_mode)
    if top is not None:
        al = top[..., 3:4].astype(np.float32) / 255
        img = img * (1 - al) + top[..., :3].astype(np.float32) * al
    return np.clip(img + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- one card
def draw(card, f, surf, tsurf):
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    tc = None
    if tsurf is not None:
        tc = tsurf.getCanvas()
        tc.clear(skia.ColorTRANSPARENT)
    card.fn(c, f, card, tc)
    base = surf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    top = tsurf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType) if tsurf is not None else None
    return base, top


_CUR = [0]


def _audit_hook():
    """GFX_AUDIT=<dir>: record every string drawn (ds.draw_run) and the card-only chroma per card, for review."""
    import ds
    seen: dict = {}                 # string -> [first frame drawn, first frame at full opacity, last frame drawn, size]
    orig = getattr(ds, "_draw_run_orig", ds.draw_run)
    ds._draw_run_orig = orig

    def rec(c, run, x, y, p):
        al = p.getAlphaf()
        if al > 0.02:
            e = seen.setdefault(run.text, [_CUR[0], None, _CUR[0], run.size])
            if al >= 0.95 and e[1] is None:
                e[1] = _CUR[0]
            e[2] = _CUR[0]
            e[3] = min(e[3], run.size)
        return orig(c, run, x, y, p)

    ds.draw_run = rec
    cards.draw_run = rec
    return seen


def render_card(args):
    cid, out_dir, thumbs_dir = args
    card = cards.BY_ID[cid]
    out_dir, thumbs_dir = Path(out_dir), Path(thumbs_dir)
    t0 = time.time()
    audit = os.environ.get("GFX_AUDIT")
    seen = _audit_hook() if audit else None
    chroma = {"max": 0, "px_over_24": 0, "frames_over_24": []}
    surf = skia.Surface(W, H)
    tsurf = skia.Surface(W, H) if card.has_top else None
    p = ff_h264(out_dir / f"{cid}.mp4", card.n)
    pt = ff_prores(out_dir / f"{cid}-top.mov", card.n) if card.has_top else None
    for f in range(card.n):
        _CUR[0] = f
        base, top = draw(card, f, surf, tsurf)
        base[..., 3] = 255
        if audit:
            for layer in (base, top):
                if layer is None:
                    continue
                rgb_ = layer[..., :3].astype(np.int16)
                ch = rgb_.max(-1) - rgb_.min(-1)
                if layer is top:
                    ch = np.where(layer[..., 3] > 8, ch, 0)
                n24 = int((ch > 24).sum())
                chroma["max"] = max(chroma["max"], int(ch.max()))
                chroma["px_over_24"] += n24
                if n24 and f not in chroma["frames_over_24"]:
                    chroma["frames_over_24"].append(f)
        p.stdin.write(np.ascontiguousarray(base).tobytes())
        if pt is not None:
            pt.stdin.write(np.ascontiguousarray(top).tobytes())
        if f == card.poster_frame:
            raw = base[..., :3].astype(np.float32)
            if top is not None:
                al = top[..., 3:4] / 255.0
                raw = raw * (1 - al) + top[..., :3] * al
            Image.fromarray(np.clip(raw + 0.5, 0, 255).astype(np.uint8)).save(out_dir / f"{cid}-poster.png")
            if top is not None:   # the alpha layer alone, over 50% gray
                al = top[..., 3:4] / 255.0
                gray = 128 * (1 - al) + top[..., :3] * al
                Image.fromarray(np.clip(gray + 0.5, 0, 255).astype(np.uint8)).save(out_dir / f"{cid}-top-poster.png")
            Image.fromarray(composite(card, f, base, top)).save(out_dir / f"{cid}-poster-comp.jpg", quality=92)
        if f % CONTACT_STEP == 0 or f == card.n - 1 and (card.n - 1) % CONTACT_STEP > 7:
            Image.fromarray(composite(card, f, base, top)).resize((480, 270), Image.LANCZOS).save(
                thumbs_dir / f"{cid}_{f:04d}.png")
    for proc in (p, pt):
        if proc is not None:
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError(f"ffmpeg failed for {cid}")
    if audit:
        Path(audit).mkdir(parents=True, exist_ok=True)
        fr = chroma["frames_over_24"]
        chroma["frames_over_24"] = [fr[0], fr[-1], len(fr)] if fr else []
        texts = {t: {"first_f": v[0], "full_f": v[1], "last_f": v[2], "min_px": round(v[3], 1),
                     "full_beat": None if v[1] is None else round((card.f0 + v[1]) / BEAT, 2),
                     "last_beat": round((card.f0 + v[2] + 1) / BEAT, 2)} for t, v in seen.items()}
        info = {"strings": sorted(seen), "texts": texts, "chroma": chroma, "end_beat": card.b1, "frames": card.n}
        (Path(audit) / f"{cid}.json").write_text(json.dumps(info, indent=1))
    return cid, card.n, time.time() - t0


# ---------------------------------------------------------------- contact + manifest
def contact_sheet(thumbs_dir: Path, out: Path, ids):
    tw, th, lab = 480, 270, 30
    items = []
    for cid in ids:
        for pth in sorted(thumbs_dir.glob(f"{cid}_*.png")):
            items.append((cid, int(pth.stem.split("_")[1]), pth))
    cols = 6
    rows = math.ceil(len(items) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + lab)), (24, 24, 22))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(str(HERE / "fonts" / "mono.ttf"), 20)
    except Exception:
        font = ImageFont.load_default()
    for i, (cid, f, pth) in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * (th + lab)
        sheet.paste(Image.open(pth), (x, y + lab))
        card = cards.BY_ID[cid]
        beat = (card.f0 + f) / BEAT
        d.text((x + 8, y + 4), f"{cid}  f{f:03d}  film {card.f0 + f}  b{beat:5.1f}", fill=(230, 226, 218), font=font)
    sheet.save(out, quality=88)


def manifest(out_dir: Path, ids):
    out = []
    for cid in ids:
        c = cards.BY_ID[cid]
        e = {"id": cid, "file": f"{cid}.mp4", "kind": "opaque", "beat_start": c.b0, "beat_end": c.b1, "frame_start": c.f0,
             "frames": c.n, "windows": [w.manifest() for w in c.windows]}
        if c.has_top:
            e["top"] = f"{cid}-top.mov"
        out.append(e)
    (out_dir / "manifest.json").write_text(json.dumps(out, indent=2))


def stills(spec: str, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    cid, frames = spec.split(":")
    card = cards.BY_ID[cid]
    surf = skia.Surface(W, H)
    tsurf = skia.Surface(W, H) if card.has_top else None
    for fs in frames.split(","):
        f = int(round(card.B(float(fs[1:])))) if fs.startswith("b") else int(fs)
        f = max(0, min(card.n - 1, f))
        base, top = draw(card, f, surf, tsurf)
        Image.fromarray(composite(card, f, base, top)).save(out / f"{cid}_{f:04d}.png")
        print(out / f"{cid}_{f:04d}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default=",".join(c.id for c in cards.CARDS))
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--out", default=str(ROOT / "gfx"))
    ap.add_argument("--stills", action="append")
    a = ap.parse_args()
    out = Path(a.out)
    if a.stills:
        for s in a.stills:
            stills(s, out)
        return
    out.mkdir(parents=True, exist_ok=True)
    thumbs = out / "_thumbs"
    thumbs.mkdir(exist_ok=True)
    ids = [i for i in a.ids.split(",") if i]
    order = sorted(ids, key=lambda i: -cards.BY_ID[i].n * (2 if cards.BY_ID[i].has_top else 1))
    t0 = time.time()
    with Pool(min(a.jobs, len(ids))) as pool:
        for cid, n, dt in pool.imap_unordered(render_card, [(i, str(out), str(thumbs)) for i in order]):
            print(f"{cid}: {n} frames in {dt:.1f}s", flush=True)
    all_ids = [c.id for c in cards.CARDS if (out / f"{c.id}.mp4").exists()]
    contact_sheet(thumbs, out / "contact.jpg", all_ids)
    manifest(out, [c.id for c in cards.CARDS])
    print(f"total {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
