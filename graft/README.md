# Graft launch video

The 31-second launch film for [Graft](https://github.com/couplet-physical-ai/graft) 0.1.2. Graft is a small
open-source tool a coding agent asks before it asks a frontier model. It was made for the X / launch-page post.

- **Final cut:** [`final.mp4`](final.mp4) (the 1080p60 Orb Cut Lite export, 15 MB)
- **Length / format:** 31.5 s, 1920x1080, 60 fps, 16:9
- **Shipped:** 2026-12-07
- **Made with:** a skia-python frame renderer for the plates (`src/`), Orb Cut Lite for assembly, music and export

| | | |
| --- | --- | --- |
| ![hook](stills/01.jpg) | ![build](stills/02.jpg) | ![drop](stills/03.jpg) |
| ![speed](stills/04.jpg) | ![tokens](stills/05.jpg) | ![end card](stills/06.jpg) |

## Why it works

There is one idea, and the viewer watches it happen instead of reading about it. First, an agent fires
questions at a big, dim model. Each question crawls there and back and dumps tokens on a pile. Then Graft
sits between them, most packets snap back sage from the chip, and only the unsure ones crawl on. The packets
are real events at honest ratios and real-time speeds: the 90 ms answer takes 5 frames and the 1.6 s round
trip takes 96. So the speed card can show 17 local answers tiling the same lane as one big-model call,
without a word. The film has 25 words before the end card, every number sits inside a graphic drawn to
scale, and it is cut hard on a 139 BPM trap track that drops on the reveal.
