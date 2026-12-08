---
name: graft-flavor-launch-film
description: Make a ~40-45 s developer-tool launch film in the Graft flavor. Calm motion graphics carry the pitch (packets moving through a small system) and a short "how it works" sequence built from a real artifact, with an intro slide then a titled graphic per idea, no subtitles, play-once animation, numbers drawn to scale, and a 125 BPM deep techno track with cuts on kicks. The plates are rendered with skia-python; the cut is assembled and exported in Orb Cut Lite.
---

# Graft-flavor launch film

Use this for a launch video of a tool whose value is a mechanism (something gets faster, cheaper or skipped)
when the audience also wants to learn how the tool works.

1. **Find the one mechanism.** Write it as 2-4 nodes and the packets that flow between them
   (agent → tool → big model). Pick at most 3 exact, sourced headline numbers, and only ones a graphic can show
   to scale.
2. **Explain how it is built, from the real thing.** Run the real tool on a real input, then read the real output
   (file names, tensor names, dtypes, shapes, counts) and the code path that actually ran. Turn it into 3-4 steps of
   6 beats each, each with a short title. Show formulas only as the code computes them for that input, and leave out
   any step that did not happen.
3. **Card list on the beat grid.** 125 BPM, beat = 28.8 frames at 60 fps, with music phase-aligned so every cut is
   on a kick. Use this order: hook (the pain, in grey), the product in one picture, the how-it-works steps, then
   for each benefit an intro slide (4 beats, big words, numbered kicker) followed by its titled graphic (8-12
   beats), and the end card (8 beats). Keep the total under about 45 s.
4. **Words.** Use one title per graphic (≤ 7 words), ≤ 5 words per intro slide, and mono labels inside graphics.
   **Never add subtitles or explainer lines under titles.** No terminals, paragraphs or KPI cards.
5. **Look.** Copy `STYLE.md` → Look: paper and graphite cards, Inter 500 + a mono face, one live color only for
   the good path, grey for the slow path, no colored borders. Diagrams fill ~80% of the width, and nothing goes
   under 22 px.
6. **Motion = data, once.** Every packet is a real event at an honest ratio and speed. Every animation plays once,
   lands, holds at least a beat and cuts: no loops, no repeated races, no periodic scan lines, no drifting
   backgrounds. Comparisons share one axis and one scale (a 90 ms sliver against a 1.6 s bar on one clock), so
   different amounts never end at the same x.
7. **Render** with the skia renderer in `src/` (one plate per card, exact frame counts). Make a storyboard strip
   and full-size stills, and check them against these rules before assembly.
8. **Assemble and export in Orb Cut Lite only.** Put the plates back to back on V1 and the music on A1 at
   −16 LUFS with a 2 s music-only fade. Check a 1 fps contact sheet for loops, subtitles and clipping. Export
   `final` at 1080p and `master` from a 4K twin cut of `SCALE=2` plates. Slack/X copies are transcodes of the
   export.
