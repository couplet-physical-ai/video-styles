# Style recipe: Graft launch video

This file is concrete enough for an agent to make a new film in this flavor from it alone. The renderer that
made every plate is in [`src/`](src/), and the agent skill is in [`skills/`](skills/).

## Structure

The film runs on the 125 BPM grid: 1 beat = 0.48 s = 28.8 frames at 60 fps. The music starts 7 frames in, so
film beat k lands on kick k. Every cut is on a kick. Most ideas follow one pattern: a big **intro slide** (a
numbered kicker plus 3-4 large words) and then the **titled graphic** that shows it (one Inter title line,
with the diagram doing the explaining).

| Card | Beats | Seconds | What is on screen | Words |
| --- | --- | --- | --- | --- |
| C1 hook (graphite) | 0-10 | 0.0-4.8 | Agent box left, big dim model sphere right. 7 grey questions crawl 0.8 s out and 0.8 s back, and each hit adds a block to a token pile. The last answer returns at beat 8.8, then the card holds. | "Every question." "Full price." |
| C2 one file (black) | 10-19 | 4.8-9.1 | The repo as a tile field. One scan line sweeps once, the tiles collapse in 5 stages into one small file with the Graft mark, and bracket corners draw. | "Your repo, in one file." |
| K1 pieces (graphite) | 19-25 | 9.1-12.0 | A real 29-line excerpt of the tool's own compiler source. A scanner sweeps down once, and pieces fly into bins: SYMBOLS, COMMENTS, ERROR STRINGS, 14-LINE WINDOWS (window brackets draw as the scanner passes them). The footer gives the real counts. | "Your code, in pieces." |
| K2 frozen pass (graphite) | 25-31 | 12.0-14.9 | A frozen encoder block with 28 layer lines (real layer count). Named pieces go in and leave as rows of numbers, which stack into a matrix whose counter climbs to the real "244 × 1,024". | "One pass through a frozen model." |
| K3 solved (graphite) | 31-37 | 14.9-17.8 | Z (vectors) and Y (file labels) grids. The ridge formula exactly as the code solves it, one sage sweep for one `np.linalg.solve`, and the W grid pops. Then the kNN and keyword index boxes, with real counts. | "Solved, not trained." |
| K4 tensors (graphite) | 37-43 | 17.8-20.6 | Six real tensor rows (name / dtype / shape) type in, link lines converge into the file card, and the real file name, tensor count and size appear. | "Saved as tensors." |
| I3 intro (paper) | 43-47 | 20.6-22.6 | Kicker 01, mark, the three words, and a row of question squares (two of three sage). | "Graft answers first." |
| C3 routing (paper + night panel) | 47-59 | 22.6-28.3 | Agent, Graft chip, sphere. 14 questions, two per beat: sure ones snap back sage from the chip, and one in three crawls on to the big model. A sage counter fills. | "Sure? Answered here. Unsure? Sent on." |
| I4 intro (graphite) | 59-63 | 28.3-30.2 | Kicker 02, words, and 8 sage blocks ticking in real 90 ms time. | "Answers in milliseconds." |
| C4 speed (graphite) | 63-71 | 30.2-34.1 | One shared time axis from 0 to 1.6 s with gridlines through both lanes, a playhead and a mono clock. Graft is a small sage sliver done at 0.09 s with a check. The Opus bar grows for the full 1.6 s. The race runs once, and the clock stops at 1.60 s. | "Graft answers before the big model replies." |
| I5 intro (paper) | 71-75 | 34.1-36.0 | Kicker 03, a giant 0 → 91% count while a token bar shrinks to 9%. | "91% fewer tokens per task." |
| C5 tokens (paper) | 75-85 | 36.0-40.8 | Token grids to scale (1 cell ≈ 100 tokens): 117,647 vs 10,622, a giant −91%, and checks with "691/691 tests pass". | "Same refactor. 91% fewer prompt tokens." |
| C6 end card (black) | 85-93 | 40.8-44.6 | Lockup in bracket corners, tagline, install line, repo URL, license. The music fades over the last 2 s. | end card |

## Real-artifact facts (how the compile steps were made honest)

- The compile cards come from a **real compile**: the published package (graft-ml 0.1.2) in a fresh venv,
  `graft compile .` on the tool's own `src/`. Its output was "src.graft.safetensors · tier1-zero-backprop ·
  4.01 MB (12 modules · 12 files · 5,210 SLOC)". The tensor names, dtypes and shapes were read from that file
  with `safetensors.safe_open`. Nothing was invented.
- The six tensors shown: `knn.embeddings_i8 I8 [244, 1024]`, `knn.labels I32 [244]`, `head.W_ridge F16 [1024, 12]`,
  `head.proto F16 [12, 1024]`, `bm25.weights F16 [9597]`, `fswin.win_labels I16 [593]`. The file has 85 tensors.
- Encoder facts come from the file's metadata and the architecture doc: Qwen3-Embedding-0.6B, 28 layers, hidden
  size 1024, run once.
- The formula on screen is the branch the code actually took. With N = 244 ≤ D = 1024 it is the dual solve,
  W = Zᵀ(ZZᵀ + λI)⁻¹Y. The film shows no whitening step, because this file has no whitening tensor (the code
  whitens only when N ≥ D/2).
- The compile time is the published laptop receipt (2.5 s on a MacBook) for the same input and the same
  4.01 MB output.

## Look

- **Palette:** paper #F4F1EB, card #FAF8F4, ink #11110F, graphite #1D1C1A, black #050404, night panel #242421;
  night text #F4F1EB / #CFCAC3 / #B7B3AA, night lines #393935 / #666660; day text #11110F / #373934 / #53564E,
  day lines #CECAC0 / #969990. One live color: sage #7FC48F, used only for "answered by / made by Graft". No
  orange, no colored borders. The how-it-compiles steps all share graphite, so they read as one sequence.
- **Type:** Inter 500, tracking −0.045 em. Graphic titles are 76 px, one line. Intro words are 130-170 px.
  JetBrains Mono 500 is used for labels, code, tensor rows and numbers (giant numbers 260-300 px at −0.075 em).
  Words rise into a mask and land on their beat. Mono glyph gaps to remember: no →, λ or superscripts, so the
  formula is set in Inter with hand-placed superscripts.
- **Motion:** every animation **plays once, lands its end frame, holds at least a beat, then cuts**. Entries ease
  in. Exits are an 8-frame ease up plus fade, with no whip. The camera pushes in slowly by 2-3.5% per card. The
  digit field on night cards is **static**. There are no periodic scan lines, no repeating races, no ambient
  streams. Packets are 40-44 px squares with short trails, one per real question.
- **Plates:** no footage. Every frame is drawn in skia-python at 1920x1080 60 fps, one opaque H.264 plate per
  card (CRF 12, exact frame counts). `SCALE=2` renders the same film natively at 4K for the master.

## Sound

- **Music:** Mixkit #134 "Deep Techno Ambience" by Alejandro Magaña (A. M.), 125 BPM, under the Mixkit Stock
  Music Free License (https://mixkit.co/license/#musicFree). It is free for commercial use. It is not committed
  here; download it from mixkit.co. It is a flat, calm track with a deep sub and no drops or risers. Start it at
  7 frames (0.117 s) so the kicks land on film beats. Mix at −16 LUFS with a 2 s music-only fade-out.
- **Edit rhythm:** hard cuts on beats 10, 19, 25, 31, 37, 43, 47, 59, 63, 71, 75, 85. Intro slides get 4 beats,
  compile steps 6, graphics 8-12, and the end card 8.

## Budgets

- **Text:** one title per graphic (≤ 7 words), intro slides ≤ 5 words, and mono labels only inside the graphic.
  **No subtitles or explainer lines under titles, ever.**
- **Length:** 93 beats = 44.6 s (the brief capped it at 45 s).
- **Numbers:** only exact, sourced ones. Tokens, tests and latency come from the project's published results.
  Compile counts, tensor names and shapes come from the real artifact. Derived ratios are left to the visual.

## Pipeline

1. Write the pitch as one mechanism plus how it is built. Pick numbers a graphic can draw to scale.
2. For any "how it works" step, run the real tool and read the real artifact first. Copy names, shapes and
   counts from it, and check every formula against the code path that actually ran.
3. Lay the cards on the 125 BPM grid (table above).
4. Put the fonts in `fonts/` (inter.ttf, mono.ttf) and the logo SVGs in `assets/`. Set `GRAFT_FILM_ROOT` to that
   folder if it is not the parent of `src/`.
5. Render a storyboard with `python src/render.py strip <beats…>`, then each plate with
   `python src/render.py plate <ID>` (13 cards; ~15 s each at 1080p, ~50 s at 4K). Look at full-size stills
   with `render.py stills <beats…>`.
6. In Orb Cut Lite: upload the plates and the track, then apply `src/ocl-ops-v8.json` (plates back to back on
   V1, music trimmed to 93 beats). Look at a 1 fps contact sheet for loops, subtitles and clipping, then
   export `final` (and `master` from a 4K twin cut).
7. Delivery copies are transcodes of the OCL export only.
