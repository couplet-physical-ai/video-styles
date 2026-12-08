# Source

Small source only. No captures, plates, audio or renders are kept here.

- `render.py`, `plates.py`, `kit.py`: the deterministic graphics renderer (skia-python + uharfbuzz + numpy, out
  through ffmpeg). It draws the seven title slides, the "Made in Orb Cut Lite." overlay for the wall of films, and
  the lockup. `python render.py list`, `python render.py plate slide-f3`, `SCALE=2` for 4K. Needs Inter
  (`fonts/InterVariable.ttf`, OFL) and the logo mark as `assets/<mark>.svg`; neither is in this repo.
- `specs/`: one JSON per plate. `grid.json` is the beat grid (120 BPM at 60 fps = 30 f per beat),
  `look.json` the colours, type and motion. A slide is 90 used frames plus 30 f handles; words enter
  just before the in-point, a 2% push holds, a 6-frame exit to black.
- `capture/shots.json`: the shot list format for the flat UI plates: per plate, used frames, the push, and the
  scripted action on each beat. The capture script itself drove the editor's own page and is not reusable.
- `ocl/build_doc.py`: writes the whole cut as an orb-cut/1 document (montage, wall, seven slide + UI pairs,
  lockup with its 30 f crossfade, music and SFX clips, scenes, markers) and puts it with `ocl doc put
  --base-version`. Swapping a plate later is the same document with one clip's media changed, so the
  incremental export only re-renders those frames.
