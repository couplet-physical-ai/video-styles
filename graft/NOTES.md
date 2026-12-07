# Notes: Graft launch video

## Feedback that shaped the final cut

- v4 was rejected: "SO MUCH TEXT and no one likes staring at a terminal; redo it from the ground up; sell it as a modest improvement on some questions" → v5 was rebuilt from a blank page: no terminal, 25 words, one routing graphic that carries the pitch.
- "More dynamic: something lands on almost every beat, background never dead, slam in, whip out, hard cuts, a real build and drop" → cards locked to the 139 BPM grid, drop on film beat 20, a 5-frame whip-out, digit field + slow push on every card.
- "Use the look of the Physical AI film" → paper/graphite cards, Inter 500 + mono for numbers, boxed mono labels, elbow connectors, bracket corners; sage became the single live color.
- Review: "graphics too small for a phone" → diagrams fill ~80% of the width, packets 40-44 px with trails, 2-3 px lines, labels 30 px.
- Review: "the drop card reads static for 5 s" → 3-4 packets per beat, the chip flashes on every local answer, the counter grid fills fast, 4.5% push-in.
- Review: "the end card is 7 s static" → 9 beats (3.9 s), and only the music fades.
- Felipe on the final: "the video is great."

## Rules this film produced

- Every moving thing is a real event at an honest rate: packets per question, honest local/escalated ratio, real-time 90 ms vs 1.6 s.
- A number only appears inside the graphic that explains it, drawn to scale (token grids at 1 cell ≈ 100 tokens, lanes at 90 ms per block).
- Sage means "answered by Graft" and nothing else; the slow frontier path stays grey, not coral.
- Count the words before export: at most 25 before the end card, at most 6 per text moment.
- Elements enter mid-motion on frame 0 and leave with a fast slide in the last 5 frames (motion-blurred by sub-frame averaging).

## Traps

- librosa's beat tracker reads this track at ~112 BPM; it is 139: use the known grid (beat = 60·60/139 frames at 60 fps).
- The track builds for 28 beats: start it at its beat 8 so the bass drop lands on the film's beat 20 (the reveal).
- woff2 fonts must be converted to TTF (fontTools) before skia can load them; variable weight needs `VariationPosition(Coordinates([...]))`.
- skia `SVGDOM.MakeFromStream` silently returns None for larger SVGs unless the bytes are kept alive (`Data.MakeWithCopy`, keep a reference).
- An `out_back` pop that starts from 0 makes a card's first frame look empty on a hard cut: start entries at ~40% progress.
- OCL `add_clip` has no `fade_out`; set it with a following `set_clip`.
- OCL's hosted renderer runs out of memory on a 3840x2160@60 export (small container); there is no 4K master yet, the plates render fine at 2x (`SCALE=2`).
