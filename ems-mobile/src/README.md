# Source

Small source only. No captures, plates, audio or renders are kept here.

- `maestro/` drives the real app in the iOS simulator while `xcrun simctl io booted recordVideo`
  records. `A-fleet.yaml` is the demo-fleet entry and list scroll; `K-rest.yaml` opens each
  screen by deep link (set `SITE` to a demo site id) and taps the tab bar for the montage.
  The long optional waits on `Never-visible-xyz` are deliberate holds so the take has room.
- `render.py` is the plate renderer: a 2.5D phone (screen texture, rim, side wall, island),
  light sweeps, kinetic type, sub-frame motion blur and grain, written to 1920x1080 60 fps
  mp4 with ffmpeg. Needs Python 3, numpy, opencv-python, Pillow, ffmpeg, and Helvetica Neue
  (macOS system font).
- `shots.py` holds the 16 shot specs, one function per plate, timed in beats
  (`B = 0.65196` s, `E8 = B / 2`). Run `TRAILER_ROOT=work python3 shots.py p07-ops` with
  CFR captures in `work/cfr/<name>.mp4`; plates land in `work/plates/`. The lockup expects
  the logo as `work/plates/icon-color.png`.
- `ocl/` holds the Orb Cut Lite edit batches, in frames at 60 fps: `ops-all.json` lays the 16
  plates and the two music clips on the timeline, `ops-tr.json` adds the two 6-frame
  crossfades and the 4-frame music crossfade, `ops-slip2.json` is the slip workaround (the
  editor has no slip tool, so the clip is moved, trimmed and re-crossfaded).
