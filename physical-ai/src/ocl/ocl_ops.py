"""Build the Orb Cut Lite edit ops for the film from the card manifest (music + cards + film windows).

    python ocl_ops.py music                       > music-ops.json
    python ocl_ops.py gfx manifest.json -v5       > gfx-ops.json     # suffix = media-name suffix of the uploaded cards

Apply them with the ocl CLI:  ocl edit <CUT> --ops @music-ops.json ; ocl edit <CUT> --ops @gfx-ops.json

Trimmed from the film's working tools/timeline.py: the first, footage-led cut's shot list is dropped; the music
splice and the manifest -> ops mapping are exactly what built the final cut.
"""
import json
import sys

BEAT = 30 * 60 / 139  # frames per beat at 30 fps (139 BPM)


def f(b):
    return round(b * BEAT)


MUSIC = "music-trap-electro-vibes"  # Mixkit "Trap Electro Vibes" (not committed; download it from mixkit.co)
# Track beat k of the music file sits at 0.06 + k*60/139 s. Film beat 0 = track beat 8. At film beat 92 the cut
# jumps from track beat 100 to track beat 120 (both in the breakdown), so the track's second drop (track beat 128)
# lands on film beat 100.
MUSIC_A_IN = 105    # frames into the file (3.50 s ~ track beat 8)
MUSIC_B_IN = 1555   # frames into the file (51.83 s ~ track beat 120)
SPLICE = f(92)
END = f(128)


def music_ops():
    return [
        {"op": "add_clip", "media": MUSIC, "track": "A1", "start": 0, "duration": SPLICE, "in": MUSIC_A_IN,
         "target_lufs": -14, "name": "Music · intro + drop 1 (track beats 8-100)", "id": "c_musa"},
        {"op": "add_clip", "media": MUSIC, "track": "A1", "start": SPLICE, "duration": END - SPLICE,
         "in": MUSIC_B_IN, "target_lufs": -14, "name": "Music · build + drop 2 (track beats 120-156)", "id": "c_musb"},
        # add_clip has no fade_out: set it with a following set_clip (2 beats)
        {"op": "set_clip", "clips": ["c_musb"], "fade_out": f(128) - f(126)},
    ]


# manifest film id -> OCL media name (the uploaded file's stem)
FILM_MEDIA = {"pv-arms": "pv-arms", "pv-phys": "pv-phys", "pv-mach": "pv-mach", "reel": "lab-reel",
              "frieze": "frieze-4pass", "p3-optics": "p3-optics", "staging-yard": "staging-yard"}


def gfx_ops(manifest_path, suffix=""):
    """Opaque cards back to back on V1 (t_v1); film windows on the track above (t_v2), overlapping windows on
    their own tracks (Windows 2..6); an optional <ID>-top alpha layer on "Over windows" above them all."""
    man = json.load(open(manifest_path))
    ops = []
    busy = {}  # lane -> [(start, end)] of film windows already placed
    for a in man:
        media = a["file"].split("/")[-1].rsplit(".", 1)[0] + suffix
        ops.append({"op": "add_clip", "media": media, "track": "t_v1", "start": a["frame_start"],
                    "duration": a["frames"], "in": 0, "fit": "contain", "volume": 0,
                    "name": a["id"], "id": f"c_{a['id'].lower()}"})
        if a.get("top"):
            tmedia = a["top"].split("/")[-1].rsplit(".", 1)[0] + suffix
            ops.append({"op": "add_clip", "media": tmedia, "track": "Over windows", "start": a["frame_start"],
                        "duration": a["frames"], "in": 0, "fit": "contain", "volume": 0,
                        "name": a["id"] + " top", "id": f"c_{a['id'].lower()}_top"})
        for k, w in enumerate(a.get("windows", [])):
            s, e = f(w["b0"]), f(w["b1"])
            film = w["film"]
            lane = 0
            while any(not (e <= a0 or s >= a1) for a0, a1 in busy.setdefault(lane, [])):
                lane += 1
            busy[lane].append((s, e))
            track = "t_v2" if lane == 0 else f"Windows {lane + 1}"
            ops.append({"op": "add_clip", "media": FILM_MEDIA.get(film, film), "track": track, "start": s,
                        "duration": e - s, "in": f"{float(w.get('in_s', 0)):.3f}s",
                        "fit": w.get("fit") or ("contain" if film == "frieze" else "cover"), "volume": 0,
                        "transform": {"x": w["x"], "y": w["y"], "scale": w["scale"]},
                        "name": f"{a['id']} window {k + 1} · {film}", "id": f"c_{a['id'].lower()}_w{k + 1}"})
    return ops


if __name__ == "__main__":
    if sys.argv[1] == "music":
        print(json.dumps(music_ops(), indent=1))
    elif sys.argv[1] == "gfx":
        print(json.dumps(gfx_ops(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""), indent=1))
