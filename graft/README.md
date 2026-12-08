# Graft launch video

The 44.6-second launch film for [Graft](https://github.com/couplet-physical-ai/graft) 0.1.2. Graft is a small
open-source tool a coding agent asks before it asks a frontier model. The film was made for the X / launch-page post.

- **Final cut:** [`final.mp4`](final.mp4) (the 1080p60 Orb Cut Lite final export, 18.9 MB). A native 4K60 master
  was exported from a twin cut built from the same plates rendered at `SCALE=2`.
- **Length / format:** 44.6 s (93 beats at 125 BPM), 1920x1080, 60 fps, 16:9
- **Shipped:** 2026-12-08 (v8; Felipe: "perfect!")
- **Made with:** a skia-python frame renderer for the plates (`src/`), Orb Cut Lite for assembly, music and export

| | | |
| --- | --- | --- |
| ![hook](stills/01-C1-hook.jpg) | ![one file](stills/02-C2-one-file.jpg) | ![pieces](stills/03-K1-pieces.jpg) |
| ![frozen pass](stills/04-K2-frozen-pass.jpg) | ![solved](stills/05-K3-solved.jpg) | ![tensors](stills/06-K4-tensors.jpg) |
| ![intro 01](stills/07-I3-intro.jpg) | ![routing](stills/08-C3-routing.jpg) | ![intro 02](stills/09-I4-intro.jpg) |
| ![speed](stills/10-C4-speed.jpg) | ![intro 03](stills/11-I5-intro.jpg) | ![tokens](stills/12-C5-tokens.jpg) |
| ![end card](stills/13-C6-end.jpg) | | |

## Why it works

Viewers watch the idea happen and then see how it is built. An agent sends every question to a big, dim model
and a token pile grows. The repo collapses into one small file. Four short steps then show how that file is
made: the scanner cuts real code into pieces, one pass through a frozen model turns each piece into a vector,
one linear solve replaces training, and the result is saved as named tensors. Those names and shapes come from
a real compile. Each later idea gets a big intro slide and then one titled graphic: Graft answers first, it
answers in milliseconds, and the same refactor uses 91% fewer prompt tokens. Every moving thing is a real
event at an honest rate. On the speed slide, a 90 ms sliver and a 1.6 s bar sit on one shared clock, so the
difference is obvious at a glance. Every animation plays once, lands and holds. There are no subtitles anywhere,
and the music is a calm deep techno track with every cut on a kick.
