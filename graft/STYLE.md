# Style recipe: Graft launch video

Concrete enough that an agent can make a new film in this flavor from this file alone. The renderer that made
every plate is in [`src/`](src/); the agent prompt is in [`skills/`](skills/).

## Structure

Film beats on the 139 BPM grid (1 beat = 0.4317 s = 25.9 frames at 60 fps). Music drops at beat 20.

| Beat | Beats | Seconds | What is on screen | Words |
| --- | --- | --- | --- | --- |
| C1 hook (graphite) | 0-10 | 0.0-4.3 | Agent box left, big dim model sphere right (80% of width). Grey questions leave every half beat, crawl 0.8 s out on the upper lane, 0.8 s back on the lower, each dragging a token train; every hit bumps the sphere and the token pile under the wire jumps. | "Every question." "Full price." |
| C2 build (black) | 10-20 | 4.3-8.6 | Repo as a tile field filling one directory block per half beat; a scan line sweeps; tiles collapse in 5 stages on half/quarter beats into one small file with the Graft mark, bracket corners draw, white flash into the drop. | "Your repo, in one file." |
| C3 drop (paper + night panel) | 20-34 | 8.6-14.7 | "Graft." slams with the mark. Night panel: agent, Graft chip, sphere. 3-4 packets per beat: most snap back sage from the chip (chip flashes), every third one hesitates and crawls on to the sphere. A sage counter grid fills under the chip. Boxed labels on elbow connectors. | "Graft." ANSWERED LOCALLY, UNSURE |
| C4 speed (graphite) | 34-48 | 14.7-20.7 | Two lanes to scale over 1.6 s: Graft lane fills with 17 back-to-back 90 ms sage blocks (real time) in the time the big-model lane grows once. Run 3 times. | "~90 ms" "1.6 s" |
| C5 tokens (paper) | 48-64 | 20.7-27.6 | Token grids to scale (1 cell ≈ 100 tokens): 117,647 fills, then 10,622, numbers count with the fill; giant −91%; two 691-cell test fields fill. | PROMPT TOKENS, 117,647, 10,622, −91%, "691/691 tests pass" |
| C6 end card (black) | 64-73 | 27.6-31.5 | Lockup in bracket corners, tagline, install line in a hairline box, repo URL, license. Music fades over the last 1.8 s. | end card (not counted) |

## Look

- **Palette:** paper #F4F1EB, card #FAF8F4, ink #11110F, graphite #1D1C1A, black #050404, night panel #242421;
  night text #F4F1EB / #CFCAC3 / #B7B3AA, night lines #393935 / #666660; day text #11110F / #373934 / #53564E,
  day lines #CECAC0 / #969990. One live color: sage #7FC48F, only for "answered by Graft". Cards alternate
  night / paper. No coral, no orange, no colored borders.
- **Type:** Inter 500, tracking −0.045 em: kinetic lines 120-132 px, the "Graft." mast 250 px. A mono face
  (JetBrains Mono 500) for numbers and labels: giant numbers 230-300 px at −0.075 em with the unit at ~0.3x;
  boxed uppercase labels 30 px at +0.08 em with a 12 px outlined square. Nothing under 26 px at 1080p.
  Words rise into a mask (8 frames, ease-out cubic) and land on their beat; text is up by ~45% of a card, then holds.
- **Motion:** every card starts mid-motion on frame 0 and leaves in a 5-frame slide (alternating left/right,
  4 sub-frame motion blur). Slow push-in 2-4.5% per card. Night cards have a drifting mono digit field at
  ~7% opacity; paper cards have a scanning hairline. Pops use ease-out-back; counts ease out quartic.
  Packets: 40-44 px squares with 3-4 ghost trail copies. Out on an upper lane, back on a lower lane.
- **Footage / plates:** no footage. Every frame is drawn in skia-python (`src/`) at 1920x1080 60 fps,
  one opaque H.264 plate per card (CRF 12, exact frame counts). `SCALE=2` renders the same film natively at 4K.

## Sound

- **Music:** Mixkit "Trap Electro Vibes" (139 BPM), Mixkit Stock Music Free License (free for commercial use,
  no attribution required). Not committed here; download it from mixkit.co. Start it at its beat 8 (3.453 s)
  so the bass drop lands on film beat 20. Mix at −16 LUFS, music-only fade-out on the end card.
- **Edit rhythm:** hard cuts exactly on beats 10, 20, 34, 48, 64. 10-16 beats per card; the drop card
  changes something every half beat; the end card holds 9 beats.

## Budgets

- Word budget: 25 words before the end card (counted: numbers = 1 word each), at most 6 words per moment.
- Shot count: 6 cards.
- Length: 73 beats = 31.5 s.
- Numbers: 3 claims (tokens, latency, tests), each exact and sourced from the project's published results.

## Pipeline

1. Write the pitch as one mechanism (agent → local tool → big model) and pick 3 numbers that graphics can draw to scale.
2. Lay the card list on the beat grid (table above); count the words.
3. Convert the fonts to TTF (`fontTools`), put them in `fonts/` (inter.ttf, mono.ttf), and put the logo SVGs in `assets/`.
4. Render: `python src/render.py strip <beats…>` for a storyboard strip, then `python src/render.py plate C1` … `C6`
   (6 processes in parallel take about 10 s each at 1080p).
5. Critique the strip against the brief: phone scale, something changing every half beat on the drop, the word count.
6. In Orb Cut Lite: a new 1920x1080 60 fps cut, upload the plates and the track, apply `src/ocl-final-ops.json`
   (plates back to back on V1, music on A1 from its beat 8 at −16 LUFS, 1.8 s fade-out), storyboard, export final.
7. Delivery copies are transcodes of the OCL export only.
