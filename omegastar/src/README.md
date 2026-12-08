# Source

Small source only. No captures, plates, fonts, audio or renders are kept here.

- `film.py`: the deterministic plate renderer for every shot (skia-python + numpy, out through ffmpeg). One class
  per shot with `draw(canvas, frame)`: `Slide` (title slides), `Card` (a floating app card as a true perspective
  plane under a pinhole `Cam`), `Arrive`, `Lines` (same field, different values), `Merge`, `Reuse`, `Login`,
  `Chain(trace=True)` (the bolt's path and the trace into the unit), `Apps` (the four device frames) and `End`.
  The `SHOTS` table names the plates used in the cut (S01-S22); a few older entries from earlier versions are still
  listed. `python film.py list`, `python film.py still S03-same-field 120 out.png`, `python film.py plate S05-merge`.
  Plates are the used frames plus 30-frame handles, H.264 CRF 12, BT.709, written to `../plates/`.
  This is the v5.3 file; the final end transition is added by the orchestrator once Felipe picks it.
- `look.py`: the look-test module that `film.py` imports for the light UI palette, the mono font and small drawing
  helpers. Its own shots are the 15 s look test.
- `kit.py`: the OCL-trailer kinetic type kit, unchanged (Inter shaping, words rising from a blur, the push, the
  Exowatt mark drawn from SVG).
- `specs/`: `grid.json` (120 BPM at 60 fps = 30 f per beat) and `look.json` (slide colours, type and motion).
- `ocl/ops-clips.json`, `ocl/ops-mix.json`: the whole cut as Orb Cut Lite edit ops: every plate on V1 at its grid
  frame with in-point 30, the music on A1, the hit on A2, then the hit gain, the drop / lift / hit markers and the
  sequence loudness. A new version is the same ops with the changed plates' media swapped, applied to a new cut.

Not included, needed to run it: Inter (`fonts/InterVariable.ttf`, OFL), JetBrains Mono (`fonts/JetBrainsMono-latin.ttf`,
OFL), the Exowatt mark as `assets/exowatt-mark.svg`, and the real product captures the "One app" shot loads by file
name (`20-item-master-light.png`, `90-docs-home-light.png`, `81-admin-home-light.png`,
`ios-02-procurement-dashboard.png`). `Apps` and the unused real-UI shots fail without them; every drawn shot runs
without them. The web window's address bar text is set in `win_frame`.
