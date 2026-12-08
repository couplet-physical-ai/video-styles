# Notes: Graft launch video

## Feedback that shaped the final cut (in order)

- v4: "SO MUCH TEXT and no one likes staring at a terminal" → v5 was rebuilt as motion graphics: no terminal, one routing graphic that carries the pitch.
- v5's 139 BPM trap track felt too anxious → v6 moved to a calm, flat deep techno track (Mixkit "Deep Techno Ambience", 125 BPM) with eased entries and gentle exits instead of whips.
- The speed card was unexplained and the token numbers were too small → every idea got a big intro slide first, then a titled graphic with big rows and big numbers.
- The explainer subtitle lines under the titles read "Claude-esque" → NO subtitles, ever: a title, the graphic and in-graphic mono labels only.
- v6 was "a hair too long", and some animations looped (the race replayed, scan lines repeated) → everything plays once, lands and holds; the film was cut to 38 s and a compile explainer was added.
- In v7 the two speed bars ended at the same x, so viewers read them as the same amount → one shared 0-1.6 s clock: Graft is a 0.09 s sliver with a check, and the Opus bar crawls the full width.
- "Explain more, I want to learn how it goes from the codebase to the file, say tensors" → four short steps (pieces, frozen pass, solve, tensors) built from a real compile: real tensor names, dtypes and shapes.
- v8: "perfect!"

## Rules this film produced

- No subtitles in any video: one short title per graphic, and every other word is a label inside the graphic.
- Play once: no looping or periodic animation, no repeated races, no ambient streams. Background texture is static. Every motion is a real event.
- Show comparisons on one shared axis, at the same scale. Never let two different quantities end at the same x.
- "How it works" content comes from the real artifact: run the real tool, read the real file (names, dtypes, shapes, counts), and show the formula for the code path that actually ran. If a step did not happen for this input (here: whitening), it is not on screen.
- An idea gets an intro slide (big words) and then one titled graphic. Keep intro slides to 4 beats and graphics to 6-12 beats.
- Sage means "answered by / made by Graft" and nothing else. The slow path stays grey.

## Traps

- librosa can misread a track's tempo. Use the known BPM and phase-align the music in-point so kicks land on film beats (here 7 frames).
- The mono font (JetBrains Mono) has no →, λ or superscripts: set formulas in Inter with hand-placed superscripts, and write "->" or "·" in mono labels.
- A per-piece "flash" driven by `frame % period` is a loop in disguise. Light things only while real work is happening.
- woff2 fonts must be converted to TTF (fontTools) before skia can load them; variable weight needs `VariationPosition(Coordinates([...]))`.
- skia `SVGDOM.MakeFromStream` silently returns None for larger SVGs unless the bytes are kept alive (`Data.MakeWithCopy`, keep a reference).
- OCL: uploading a file whose bytes already exist in the cut under another name can fail with "No media". Reuse the existing media instead.
- OCL: `add_clip` has no `fade_out`; set it with a following `set_clip`.
- OCL: use the `master` preset on a 4K twin cut built from native `SCALE=2` plates for the 4K60 deliverable.
- Rendering 13 4K plates in parallel can kill one ffmpeg pipe (BrokenPipe). Check every plate's frame count and re-render the odd one out.
