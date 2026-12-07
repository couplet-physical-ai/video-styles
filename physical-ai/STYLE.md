# Style recipe: Physical AI at Exowatt launch film

Concrete enough to make another film in this flavor from this file alone. The card renderer is in
[`src/gfx/`](src/gfx/), the binding brief it was built from in [`src/SPEC.md`](src/SPEC.md), the edit ops in
[`src/ocl/`](src/ocl/), and the agent prompt in [`skills/`](skills/).

## Structure

139 BPM at 30 fps: 1 beat = 12.9496 frames = 0.4317 s; a card on beats [b0, b1) is exactly
`round(b1*BEAT) - round(b0*BEAT)` frames. Twelve opaque full-frame cards sit back to back on V1, and footage
lives only in windows on the tracks above. Drop 1 is on beat 20 and drop 2 on beat 100.

| Card | Beats | Frames | Seconds | What is on screen | Words (exact) |
| --- | --- | --- | --- | --- | --- |
| G01 hook (night) | 0-10 | 0-129 | 0.00-4.30 | The site's nav bar on top. One hook word lands per subject on b1.5 / 3 / 4.5 / 5.9, and a 0.4-scale window on the right changes subject on each word: arm over the dish, a hairline drone schematic, GPU ball pour, segmentation view. The matching nav link underlines. | "Robots, drones, physics and models." |
| G02 flash (night) | 10-20 | 129-259 | 4.30-8.63 | A 3x2 skeleton of tile frames draws in on b10. One tile slams in per beat on b11-16, each with a paper flash over it: robot arms, physics (P3 optics), a drawn factory, machines (pile rig), models (depth/edge frieze), the twin (lab cell grid). Bracket corners then hop from tile to tile, speeding up (b17, 18, 18.5, 19, 19.5, 19.75), into a hard cut. | six mono labels |
| G03 reveal (paper leaf over night) | 20-30 | 259-388 | 8.63-12.93 | A paper flash on the drop. The 250 px "Physical AI." mast slams on a paper leaf with a vertical EXOWATT. Below, the four-stage index lands on b21.5-23 (mono numbers, Inter names, hairline rules), with a 0.45 window on the right (lab reel, arm at the furnace). | "Physical AI." "In every stage:" 01 R&D · 02 Manufacturing · 03 Deployment · 04 Operation |
| G12 machine (paper) | 30-38 | 388-492 | 12.93-16.40 | The P3 unit drawing slides in. Leader labels name its three parts on b30.5 / 31.25 / 32. Fully static: no push, no zoom, no flash. | "What we build" "One P3 unit." HIVE, RECEIVER, POWER BLOCK + a 3-5 word sub-line each |
| G04 01 R&D (night) | 38-50 | 492-647 | 16.40-21.57 | Number card: kicker + context b38, window (overhead dish-to-boat pick), giant 10/10 counts b41-41.75 with its label, payoff b42.75, hold. | "Robot arms, in our lab's 1:1 twin." → 10/10 "sample transfers, on their own" → "Dish to boat, with real lab fixtures." |
| G06 01 R&D (night) | 50-62 | 647-803 | 21.57-26.77 | Context b50, window (one P3 unit, rays onto the Hive lenses). A race drawn to scale: the ray tracer bar grows b51-52.5 to "4.2 hours", our solver is a sliver at b52.5, and the giant 0.631 ms counts to b53.25. Payoff b53.75, hold. | "How sunlight hits our lenses." → "Time to solve" → 0.631 ms → "A full sky of sun positions, in milliseconds." |
| G10 02 Manufacturing (paper) | 62-72 | 803-932 | 26.77-31.07 | No number and no footage. An isometric factory drawn in hairlines with one solid-ink station; stations move one at a time on b64, 65, 66, 68, 70. An OPENUSD stamp pops on b67. | "Our factory, built in code." → "We change the line in code, station by station." |
| G07 03 Deployment (graphite) | 72-86 | 932-1114 | 31.07-37.13 | Context b72, window (one carrier lowering its frame onto one power block). 12,288 counts b75-76.5 while a field of 12,288 tiny squares (48 tiles of 16x16) fills beside it, one square per set-down. Payoff b77.75, hold. | "Our carrier sets an 18-ton power block." → 12,288 "practice set-downs" → "In 25 seconds, before the real build." |
| G08 04 Operation (night) | 86-100 | 1114-1295 | 37.13-43.17 | No footage. Bars to scale under "Score on the same test": ours 0.975, a frontier model 0.625, both growing b89-90.5. Then ~49× lands with "lower cost" on b92.5 and holds through the breakdown. | "Our own model, fine-tuned for the site." → bars → "~49× lower cost" |
| G13 drop 2 (black, tiles) | 100-112 | 1295-1450 | 43.17-48.33 | (a) b100-106: the recap board. The four stage rows stack in on sixteenths, each repeating its card's proof with the exact same strings. (b) b106-112: a chat tile. The question is already typed and is sent 3 frames in; the answer types out b106.25-106.75, then holds. | stage names + proofs; "What does the Physical AI team build?" → "Robots, drones, physics and models." |
| G14 tagline (graphite) | 112-116 | 1450-1502 | 48.33-50.07 | Two lines over a tall digit wave, every word up within 5 frames. | "Rehearsed in Isaac Sim first." |
| G15 close + end card (paper → black) | 116-128 | 1502-1658 | 50.07-55.27 | "Physical AI, in every stage." lands word by word on b116-116.75 while the ring mark draws beside it. It holds to b122, whips out, and the mark flies to the end card. Hard cut on b122.5 to black: the color icon in bracket corners, "Exowatt Physical AI", the URL, hold to the end. | "Physical AI, in every stage." |

## Look

- **It is the site in motion.** Lift the source site's own system and do not invent one: paper `#F4F1EB`,
  card `#FAF8F4`, ink `#11110F`, graphite `#1D1C1A`, black `#050404`, night panel `#242421`. Night text
  `#F4F1EB / #CFCAC3 / #B7B3AA` with lines `#393935 / #666660`; day text `#11110F / #373934 / #53564E` with lines
  `#CECAC0 / #969990`. Neutrals only. The only color in the film is the Exowatt icon on the end card. No accent
  bars, borders, or stripes.
- **Grounds alternate by meaning:** R&D cards share night, the machine and the factory are paper, deployment is
  graphite, and drop 2 is black tiles. A card's ground is a digit wave: a drifting field of mono digits
  (`#1A1918` deep to `#353532` crest), never a flat fill.
- **Type (phone first):** Inter 500 for words and titles, JetBrains Mono 500 for kickers, labels, stamps, and
  numbers (both OFL). Nothing under 26 px at 1080p. Body and payoff lines are 44-56 px, headlines at least 72
  (titles 84), the mast 250, giant numbers 176-280 (unit at 0.2-0.3x). Tracking: display −0.05 em, titles −0.035,
  body −0.014, uppercase mono +0.08, giants −0.075.
- **Site furniture:** boxed stage numbers in the kicker (`[01] R&D · ROBOT ARMS` + trailing hairline),
  figcaptions under windows (subject left, what it belongs to right), outlined stamps (OPENUSD), full-width
  hairlines over payoffs, and bracket corners that grow around the hero number and kick on every beat while
  they are up.
- **Layout grid for number cards:** kicker row at y 80, context line under it, a middle band (number on the
  left, a 0.45-scale window on the right, 864x486 at x 960), figcaption at y 824, and the payoff over a hairline at
  y 904 / baseline 976. Safe area 96 px left/right, 72 px top/bottom.

## Motion

- **Words rise into a mask** (52 px, 4 frames, ease-out quint) and are fully opaque on the frame their beat rounds
  to. Each card starts mid-motion on frame 0, and words already on screen stay put.
- **Giant numbers slam:** they rise 46-60 px into place over 3 frames, then count up (ease-out cubic) to the exact
  final string within 0.75-1.5 beats. Bracket corners grow around them.
- **Exit whip:** the last 3 frames of every card slide the content 170 px left and fade it (in-cubic), then a hard
  cut. G02 cuts into the drop with no whip.
- **Push:** a 2% push over the card plus a 1.2% settle in the first 6 frames, applied only to free text groups.
  Never push anything registered to a window, and never push the machine card.
- **Windows:** a hairline frame draws clockwise from the top-left and the fill opens from the top edge. Footage
  pops in about half a beat after the card starts, on a whole beat. The first frame of a window is a slam (a
  paper flash over the tile decaying over 3 frames) when it lands on a hit.

## Footage rules

- Footage never fills the screen. It sits inside 0.3-0.45-scale windows placed with OCL transforms (`x`, `y`,
  `scale`) on tracks above the card, and the card draws the frame and caption around the hole. A window is up for just under half
  the running time.
- The window shows exactly what its line says, at that moment, so choose `in_s` by looking at the frames. "How
  sunlight hits our lenses" shows rays falling on the Hive lenses. "Our carrier sets an 18-ton power block" shows
  one carrier lowering one block.
- Use only our own renders (Isaac Sim / Isaac Lab plates and the site's own panel films). If a plate has a
  burned-in caption, push in on it with an OCL transform (`scale` 1.3, shifted) until the caption is out of
  frame. Footage clips are muted (`volume: 0`).
- If a shot is weak, cut it and draw the subject instead (the drone became a hairline schematic).

## Sound

- **Music:** Mixkit "Trap Electro Vibes" by Alejandro Magaña, 139 BPM, under the Mixkit Stock Music Free
  License (free for commercial use, no attribution required). The track is not committed here; download it
  from mixkit.co. It was picked from eight Mixkit candidates by having an audio model listen and score each one
  ([`src/music/listen.py`](src/music/listen.py)), then by checking the structure by ear and with energy plots.
- **Grid:** track beat k is at 0.06 + k·60/139 s. Film beat 0 = track beat 8 (clip `in` = 105 frames). The track
  drops on its beat 28, which is film beat 20, the reveal.
- **One splice:** at film beat 92 (frame 1191, in the breakdown) the music jumps from track beat 100 to track
  beat 120 (`in` = 1555 frames), so the track's second drop lands on film beat 100 (the recap). Both drops
  land within about 15 ms of the beat. Set −14 LUFS on both clips and a 2-beat (26-frame) fade on the last one.
  There are no sound effects.
- **Edit rhythm:** hard cuts only, every one on a beat: 10, 20, 30, 38, 50, 62, 72, 86, 100, 106 (inside G13),
  112, 116, 122.5. Cards are 8-14 beats except the 4-beat tagline. Inside cards, hits fall on whole beats in the
  hook and the flash (window changes every 1.5 beats, tile slams every beat, accelerating hops into the drop),
  then thin out to one hit every 1-3 beats on the proof cards, so each card ends in a hold.

## Budgets

- **Length:** 128 beats = 55.27 s. **Shots:** 12 cards, 12 footage windows, 13 hard cuts.
- **Lines:** at most one context line (≤ 7 words), one number with a plain-words label (≤ 5 words), and one
  payoff (≤ 9 words) per card. At most 2 big numbers per card. Units spelled out ("18-ton", "4.2 hours").
- **Hold rule:** a text element of N weighted words stays up at least ceil(0.7·N + 1) beats before its card
  ends. A long number (12,288, 0.631) counts as 3 words, a short one (10/10, ~49×) as 2, plus 1 beat if a moving
  window shares the card. In practice the payoff lands 7-8 beats before the cut.
- **Numbers:** five claims (10/10, 0.631 ms vs 4.2 hours, 12,288, 0.975 vs 0.625, ~49×). Each one is exact, comes
  from the team's published facts, and appears inside a graphic: bars to scale, a field of squares, or count-ups
  framed by brackets. The recap repeats each one with the exact same string.
- **Vocabulary:** define a term before it is used (G12 names Hive / Receiver / Power block before G06 and G07 use
  them), use the same noun every time, and no jargon on screen ("F1", "14B", model sizes, internal codenames).

## Pipeline

1. **Brief.** Pick the reference film for rhythm (here a kinetic-type launch film) and the skin: the source site's
   CSS colors, fonts, and furniture. Pick facts only from what the team publishes. Write the promise in one line
   and the stage index it implies.
2. **Music first.** Shortlist tracks with the listening script, then measure tempo from the kick spacing and fit
   a beat grid by hand. Do not trust a beat tracker: librosa read this track at 112 BPM. Place drop 1 on the
   reveal and splice inside the breakdown so drop 2 lands on the recap.
3. **Card table on the beat grid** (above). Apply the number-card grammar and the hold rule, count the words, and
   write it as the binding spec ([`src/SPEC.md`](src/SPEC.md)).
4. **Render the cards** with [`src/gfx/render.py`](src/gfx/render.py) (skia-python, raw RGBA piped into ffmpeg).
   Opaque cards are H.264 yuv420p BT.709 at CRF 12; layers that must sit over a window (G02's flashes and hops) are
   `<ID>-top.mov` ProRes 4444 with alpha. Each card has the exact frame count. The renderer also writes
   `manifest.json` (beats + window rects + `in_s`) and a contact sheet. Review the contact sheet and stills at
   phone size before assembly.
5. **Footage:** our renders only. Trim them to the window lengths in the manifest; crop out burned-in captions.
6. **Assemble in Orb Cut Lite:** create a 1920x1080 30 fps cut and upload the cards, top layers, footage, and the
   music. Add tracks (`Windows 2-6` for overlapping flash windows, `Over windows` on top). Apply
   [`src/ocl/music-ops.json`](src/ocl/music-ops.json) and the ops built by [`src/ocl/ocl_ops.py`](src/ocl/ocl_ops.py)
   from the manifest: cards back to back on V1, each window as a transformed clip above it. Add scene markers
   ([`src/ocl/scenes-ops.json`](src/ocl/scenes-ops.json)). Storyboard, save a version, export final.
7. **Delivery:** the X/Slack copy is a transcode of the OCL export only: 1280x720, two-pass x264 sized under
   2.5 MB, 64k AAC, `-map_metadata -1 -map_chapters -1 -movflags +faststart`.
