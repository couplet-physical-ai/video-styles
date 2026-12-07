---
name: physical-ai-hype-film
description: Make a 45-60 s launch / hype film for X in the Physical AI flavor. The source website is set in motion as full-frame graphic cards (its own colors, fonts and furniture), footage appears only inside framed windows that show exactly what the line says, every number follows context → number + image → meaning → hold, and the edit is hard-cut on a 139 BPM trap grid with two drops. Cards are rendered with skia-python; the cut is assembled and exported in Orb Cut Lite.
---

# Physical-AI-flavor hype film

Use this for a team or product announcement that has a website with a strong look, a handful of real numbers,
and some rendered or filmed footage. The full recipe is in `../../STYLE.md`. Code for every step is in
`../../src/`.

1. **Lift the skin.** Read the source site's CSS: grounds, text and line colors, fonts, kickers, stamps,
   figcaptions, and hairlines. Copy them exactly. Use neutrals only, with the logo as the one color moment at
   the end. Fonts are Inter + a mono face (OFL), converted to TTF for skia.
2. **Write the story as promise → proof → payoff.** The hook and the close are the team's mission line, not a
   product name. The reveal on drop 1 states the promise as a numbered index (here 01 R&D, 02 Manufacturing,
   03 Deployment, 04 Operation). One card names the parts of the thing you build before anything uses those
   words. Then comes one proof card per index entry, in index order, with the entry's number in the kicker. Drop
   2 recaps with the exact strings from earlier, and the close restates the promise.
3. **Pick the facts.** Use only published, exact numbers, at most 5 in the film and at most 2 big ones per card.
   Each needs a picture: bars to scale, one against many (a field of N squares), or a count-up framed by
   brackets. Spell units out ("18-ton", "4.2 hours"). No jargon, model sizes, or internal codenames on screen.
4. **Music first.** Shortlist tracks with an audio-model listening pass (`src/music/listen.py`) for structure and
   cheesiness only. Measure the tempo from the kick spacing and fit `t = t0 + k·60/BPM` by hand, because beat
   trackers miss half-time trap. Start the track so its first drop lands on the reveal (film beat 20). Splice
   inside the breakdown so the second drop lands on the recap. Use −14 LUFS and a 2-beat fade.
5. **Card table on the beat grid.** Lay out about 12 cards: hook 10 beats, flash 10, reveal 10, machine 8, proof
   cards 10-14, recap 12, tagline 4, close + end card 12. Each card on beats [b0, b1) has exactly
   `round(b1·BEAT) − round(b0·BEAT)` frames. Number cards follow context (≤ 7 words, with the window) → the
   number + a label of ≤ 5 words + its image → the payoff (≤ 9 words) → a hold. Hold rule: each element stays
   up for ceil(0.7·N + 1) beats (long numbers count as 3 words, short ones as 2), plus 1 beat with a moving
   window. Write it all down as a binding spec (`src/SPEC.md` is the model).
6. **Motion language.** Words rise 52 px into a mask over 4 frames and land on their beat. Numbers slam up over
   3 frames and count to the exact string within about a beat. Bracket corners grow around the hero and kick on
   every beat. Each card ends with a 3-frame whip left plus a hard cut. Use a 2% push on free text only, never
   on windows or diagrams. Grounds are a drifting digit wave. In the hook and the flash something lands on
   every beat; proof cards thin out to a hit every 1-3 beats and end in a hold.
7. **Footage only in windows.** Use 0.3-0.45-scale windows on tracks above the opaque card, placed with OCL
   transforms. The card draws the frame and the caption. Pick `in_s` by looking at the frames so the window
   shows exactly what the line claims. Never label footage "simulated". If a shot is weak, cut it and draw the
   subject instead.
8. **Render** with `src/gfx/render.py` (skia → raw RGBA → ffmpeg). Opaque cards are H.264 CRF 12 BT.709; layers
   that sit over windows are `<ID>-top.mov` ProRes 4444 with alpha. The render also writes `manifest.json`
   (beats, window rects, `in_s`) and a contact sheet. Review stills at phone size against the budgets (nothing
   under 26 px, body ≥ 44, headlines ≥ 72) and fix before assembly.
9. **Assemble and export in Orb Cut Lite only.** Make a 1920x1080 30 fps cut. Upload the cards, top layers,
   footage, and music. Add tracks `Windows 2-6` and `Over windows` (`src/ocl/tracks-ops.json`). Apply the music
   ops and the card + window ops generated from the manifest (`src/ocl/ocl_ops.py`), then the scene markers.
   Storyboard, save a version, and export final. Check alpha layers in the export, not in the frame preview.
10. **Deliver** a transcode of the OCL export only: a two-pass 720p x264 copy under 2.5 MB for Slack/X, with
    metadata and chapters stripped and no alt text.

Never: a wall of text, a terminal, KPI/stat tiles, orange accent bars or borders, footage that fills the frame,
a bare number, zooming on a diagram, or a "SIMULATED" badge.
