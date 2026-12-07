# src: what made the final cut

| Path | What it is |
| --- | --- |
| [`SPEC.md`](SPEC.md) | The binding brief as shipped: music grid, design tokens, story, number-card grammar, every card's copy and beats |
| [`gfx/cards.py`](gfx/cards.py) | One function per card (`G01` … `G15`, film order), the number-card pieces, the factory, the 12,288 field, the registry with each card's film windows |
| [`gfx/ds.py`](gfx/ds.py) | The design system: colors, type (Inter + JetBrains Mono via skia), kicker, stamp, giant numbers, brackets, word rises, the digit-wave ground |
| [`gfx/render.py`](gfx/render.py) | Renders cards to exact-length H.264 plates plus ProRes 4444 `-top.mov` layers, posters, a contact sheet, and `manifest.json` |
| [`gfx/mark_d.py`](gfx/mark_d.py) | The Exowatt ring mark as path data (drawn on the close) |
| [`ocl/ocl_ops.py`](ocl/ocl_ops.py) | Builds the Orb Cut Lite ops: the spliced music on A1, and the cards + transformed film windows from the manifest |
| [`ocl/manifest.json`](ocl/manifest.json) | The v5 manifest: beats, frames, and every window's beats, transform, and `in_s` |
| [`ocl/*-ops.json`](ocl/) | The ops applied to the final cut: tracks, music, cards + windows, scene markers |
| [`music/listen.py`](music/listen.py), [`music/analyze_music.py`](music/analyze_music.py) | The music shortlist pass (an audio model scores structure and fit) and a quick librosa energy/tempo read |

Not in this repo: the fonts, the footage, the logo PNGs, and the music. To render, run Python 3.11+ with
`skia-python uharfbuzz numpy pillow` and ffmpeg on PATH, then:

```sh
# fonts: Inter and JetBrains Mono (both OFL), converted to TTF
mkdir -p gfx/fonts && cp /path/to/Inter.ttf gfx/fonts/inter.ttf && cp /path/to/JetBrainsMono.ttf gfx/fonts/mono.ttf
# media: the window films named in cards.FILMS, poster-unit-efc699db.jpg, wordmark-white.png, brand/icon-color.png
export MEDIA_DIR=/path/to/media
cd gfx && python render.py -j 6                 # all cards -> ../../gfx/
python render.py --stills G07:60 --out /tmp/s   # one still to check
```

Then, from `src/`, build and apply the edit ops (OCL CLI, with a key from your Orb Cut Lite settings in
`OCL_KEY`):

```sh
python ocl/ocl_ops.py music > music-ops.json
python ocl/ocl_ops.py gfx ../gfx/manifest.json > gfx-ops.json
ocl edit CUT --ops @ocl/tracks-ops.json && ocl edit CUT --ops @music-ops.json && ocl edit CUT --ops @gfx-ops.json
ocl storyboard CUT && ocl export CUT --final --out final-1080.mp4
```
