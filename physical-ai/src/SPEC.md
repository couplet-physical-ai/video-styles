# "Introducing Physical AI @ Exowatt": binding spec (as shipped, v5)

This is the brief the cards were rendered from, cleaned up to the final cut. Earlier rounds' sections are gone. The
code that implements it is in `gfx/cards.py` (one function per card) and `gfx/ds.py` (design system).

Target: 1920x1080, 30 fps, 128 beats = 1658 frames = 55.27 s, music-locked. Edited and exported in Orb Cut Lite.
Reference rhythm: a kinetic-type product launch film (words land one at a time, hard and fast, thin boxed labels,
bracket corners around the key word, big number reveals, bars that grow, logo in bracket corners at the end).
Skin: the team's Physical AI site: paper and graphite grounds, Inter for words, a mono face for labels and giant
numbers, boxed section numbers, outlined stamps, hairline rules.

## Music grid (do not change)

Mixkit "Trap Electro Vibes", 139.00 BPM. In the film, beat k starts at `k * BEAT` frames,
`BEAT = 30*60/139 = 12.949640287769784`. A bar is 4 beats. A card spanning beats [b0, b1) spans frames
[round(b0*BEAT), round(b1*BEAT)) and MUST have exactly that many frames. Keys inside a card are given in film beats;
their frame is `k*BEAT - card_start_frame` (float, not rounded) so hits stay on the beat.

Sections: hook 0-20 (intro, building) · DROP 1 at beat 20 (frame 259) · breakdown/build 84-100 · DROP 2 at beat
100 (frame 1295) · end at 128. The track is spliced at film beat 92 (track beat 100 → 120), see `ocl/ocl_ops.py`.

| beat | frame | | beat | frame | | beat | frame |
|---|---|---|---|---|---|---|---|
| 0 | 0 | | 38 | 492 | | 100 | 1295 |
| 10 | 129 | | 50 | 647 | | 106 | 1373 |
| 20 | 259 | | 62 | 803 | | 112 | 1450 |
| 30 | 388 | | 72 | 932 | | 116 | 1502 |
| 92 | 1191 | | 86 | 1114 | | 128 | 1658 |

## Design system (from the site's CSS)

- Colors: paper `#F4F1EB`, card-on-paper `#FAF8F4`, ink `#11110F`, graphite `#1D1C1A`, black `#050404`, night
  panel `#242421`. Night text fg `#F4F1EB`, fg-2 `#CFCAC3`, fg-3 `#B7B3AA`, line `#393935`, line-2 `#666660`. Day
  text fg `#11110F`, fg-2 `#373934`, fg-3 `#53564E`, line `#CECAC0`, line-2 `#969990`.
- No accent color anywhere except the official Exowatt icon on the end card. No colored bars, borders, stripes or
  underlines. Neutrals only.
- Fonts: Inter (variable 400-600) for words and titles, weight 500; JetBrains Mono 500 for kickers, stamps, labels
  and giant numbers (tabular figures). Tracking: display −0.05 em, titles −0.035 to −0.04, body −0.014, uppercase
  mono +0.08, giants −0.075. Convert woff2 to TTF with fontTools for skia.
- Kicker: boxed stage number (2 px line-2 border) + 16 px gap + UPPERCASE mono, fg-3, + a trailing hairline.
- Stamp: 2 px line-2 box, mono uppercase, a leading outlined 12 px square. Only `OPENUSD` survives in v5.
- Giant number: mono 500, 176-280 px, unit in mono at 0.2-0.3x, baseline-aligned. Count-ups ease out (cubic) to
  the exact final string (`10/10`, `0.631`, `12,288`, `~49`).
- Bracket corners: four 2 px L corners, arm 26-36 px, grown over 4-6 frames, kicking on every beat while up.
- Kinetic words: rise 52 px into a mask over 4 frames (ease-out quint), fully opaque on their beat. Words on
  screen stay put. Hard cuts, no dissolves. Every card leaves with a 3-frame whip (slide 170 px left + fade).
- Safe area: 96 px left/right, 72 px top/bottom. Type scale, phone first: nothing under 26 px, body/payoff ≥ 44,
  headlines ≥ 72 (titles 84), giants 176-360.

## Story (why this order)

Promise, then proof, then payoff. The reveal promises "Physical AI, in every stage" and shows the stages as a
numbered index (01 R&D, 02 Manufacturing, 03 Deployment, 04 Operation). Before any proof, the machine card shows
what we build and names its parts (Hive, Receiver, Power block), because later cards use those words (pre-training
principle). Then one proof card per stage, in index order, each with its stage number in the kicker (signaling).
Drop 2 recaps the four stages on one board with the exact strings from the cards (recognition), the chat restates
the mission, one tagline, and the close says it again.

## Number-card grammar (every card with a number)

1. **Context** (kicker + one-line headline + window, on the card's first beat): what we did, in plain words, at most
   7 words. The window shows exactly that action at that moment.
2. **The number** lands while the context stays up, counts fast, and carries a plain-words label right beside or
   under it. Never a bare number. It comes with an image: bars to scale, or one against many.
3. **What it means**: one payoff line over a hairline, at most 9 words: the comparison or the "so what".
4. **Hold** with everything on screen (ambient motion only), then whip out.

Hold rule: a text element of N weighted words stays on screen at least ceil(0.7·N + 1) beats before its card ends.
A long number (12,288, 0.631) counts as 3 words, a short one (10/10, ~49×) as 2. Add 1 beat when a moving window
shares the card. No spec rows, no chips competing with the hero, no jargon (no "F1" without "score", no model
sizes, no internal codenames), and units are spelled out ("18-ton", "4.2 hours").

## Cards (film order, contiguous)

| id | beats | frames | card |
|---|---|---|---|
| G01 | 0-10 | 0+129 | Hook. Site nav bar. "Robots," b1.5, "drones," b3, "physics" b4.5, "and models." b5.9. A 0.4 window (x 1056, y 352) changes subject on each word: arm over the dish (pv-arms 7.2 s), a hairline quadcopter drawn by the card, steel-ball GPU pour (pv-phys 0.3 s), the reel's segmentation view (19.4 s). The matching nav link underlines. |
| G02 | 10-20 | 129+130 | The flash. A 3x2 skeleton draws on b10, then one tile slams in per beat b11-16 with a paper flash on the top layer: ROBOT ARMS (pv-arms), PHYSICS (p3-optics 3.9 s), FACTORY (drawn iso factory, stations hopping), MACHINES (pile rig), MODELS (frieze, cover), THE TWIN (reel 24.6 s). Bracket corners hop tile to tile on b17, 18, 18.5, 19, 19.5, 19.75 into a hard cut (no whip). Labels carry no numbers. |
| G03 | 20-30 | 259+129 | Reveal on drop 1. Paper flash (3 frames). "Physical AI." (250 px) slams on a paper leaf with a vertical EXOWATT. "In every stage:" b21, index rows b21.5 / 22 / 22.5 / 23. A 0.45 window on the right: lab reel, arm at the furnace, from b21. |
| G12 | 30-38 | 388+104 | The machine. Kicker "WHAT WE BUILD", "One P3 unit." b30. The P3 drawing slides in (translation only), and leader labels land on b30.5 / 31.25 / 32: HIVE "lenses over a mirror", RECEIVER "takes the light in", POWER BLOCK "stores the heat, makes power". Static: no push, no zoom, no flash. |
| G04 | 38-50 | 492+155 | `01 R&D · ROBOT ARMS` "Robot arms, in our lab's 1:1 twin." b38. Window pv-arms 3.1 s (the overhead dish-to-boat pick) from b38.5. `10/10` counts b41-41.75, label "sample transfers, on their own". Payoff b42.75 "Dish to boat, with real lab fixtures." Hold. |
| G06 | 50-62 | 647+156 | `01 R&D · PHYSICS` "How sunlight hits our lenses." b50. Window p3-optics 2.5 s (rays onto the Hive lenses), caption "HIVE LENSES · ONE P3 UNIT". The race, bars to scale under "Time to solve" (TO SCALE): "Ray tracer 4.2 hours" bar grows b51-52.5, "Our fast solver" is a sliver at b52.5. Giant `0.631 ms` counts to b53.25. Payoff b53.75 "A full sky of sun positions, in milliseconds." Hold. |
| G10 | 62-72 | 803+129 | `02 MANUFACTURING · FACTORY` "Our factory, built in code." b62. Payoff b63.75 "We change the line in code, station by station." The iso factory (one station solid ink) rearranges one station at a time on b64, 65, 66, 68, 70. BUILT ON + `OPENUSD` stamp b67. No footage. |
| G07 | 72-86 | 932+182 | `03 DEPLOYMENT · FIELD MACHINES` "Our carrier sets an 18-ton power block." b72. Window (left) staging-yard 2.5 s: one carrier lowering its frame onto one power block, caption "MC-36 CARRIER · POWER BLOCK". `12,288` counts b75-76.5 with "practice set-downs", while a field of 12,288 squares (48 tiles of 16x16, "1 SQUARE = 1 SET-DOWN") fills beside it. Payoff b77.75 "In 25 seconds, before the real build." Hold. |
| G08 | 86-100 | 1114+181 | `04 OPERATION · MODELS` "Our own model, fine-tuned for the site." b86. Bars to scale under "Score on the same test": "Ours 0.975" (b89) and "Frontier model 0.625" (b89.5), both growing to b90.5. `~49×` with "lower cost" b92.5. Hold through the breakdown. No footage. |
| G13 | 100-112 | 1295+155 | Drop 2. (a) b100-106, the stage board: four rows stack in on sixteenths, each with its card's proof (R&D `10/10` "sample transfers" + `0.631 ms` "a full sky of sun"; Manufacturing `In code` "built on OpenUSD"; Deployment `12,288` "power-block set-downs"; Operation `~49×` "lower model cost"). (b) b106-112, the chat tile: "What does the Physical AI team build?" is sent 3 frames in, and "Robots, drones, physics and models." types b106.25-106.75. Tiles slam in from 1.035 scale with a 1.2% push. |
| G14 | 112-116 | 1450+52 | "Rehearsed in / Isaac Sim first." over a tall digit wave, every word up within 5 frames. |
| G15 | 116-128 | 1502+156 | "Physical AI, / in every stage." lands b116-116.75 while the ring mark draws beside it. It holds, whips out, and the mark flies to the end-card spot. Hard cut b122.5 to black: the color icon in bracket corners, "Exowatt Physical AI" b123, "exowatt.com" b123.5, hold to 128. |

## Output formats

- Opaque card: H.264 MP4, yuv420p, BT.709 tagged, CRF 12, `-movflags +faststart`, exactly N frames.
- Top layer (anything that must sit over a window): ProRes 4444 `.mov`, `yuva444p10le`, straight alpha, exactly N
  frames, transparent except the graphic. OCL's export composites alpha; its frame preview does not.
- `gfx/<ID>.mp4|mov`, `gfx/<ID>-poster.png`, one `gfx/contact.jpg` (a frame every ~0.5 s), and `gfx/manifest.json`:
  `{id, file, kind, beat_start, beat_end, frame_start, frames, top?, windows: [{b0, b1, x, y, scale, film, in_s, fit,
  rect_px}]}` with b0/b1 as absolute film beats (footage shows on [b0, b1)).
