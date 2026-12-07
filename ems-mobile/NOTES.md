# Notes: Exowatt EMS App Store trailer

## Feedback that shaped the final cut

- First cut (v1: one static phone, 0.25 s crossfades, silent) was "pretty good first round" but needed to be "WAY more juiced, more swaggy, more dynamic, more transitions, Apple-style" → 3D phones that never stop moving, punch-ins, whips, multi-phone shots, kinetic type.
- v1 was silent because the editor has no music library → licensed a Pixabay track and cut every shot on its beat grid.
- "Go on Twitter and see some Apple shit" → a short pass over X and YouTube launch films produced the 11 techniques used here (beat cuts, riser-then-drop, 3D device + dolly, light sweeps, punch-ins, speed ramps, whips with motion blur, scale-and-blur match cuts, word-by-word type on 8ths, phones in depth, hard end lockup).

## Rules this film produced

- Every cut sits on a beat; go to 8th notes only at peaks.
- The product arrives on the drop; the logo arrives on the track's last hit.
- Show the real app with demo data only, and punch into one piece of UI per shot.
- If the editor cannot animate it, render it into the plate; the editor only times and cuts.
- Shoot each shot as its own plate with handles so cuts can slide by a few frames.
- Words: one short line per type moment, under 30 words for the film.

## Traps

- A home-screen take showed a test-driver app icon; check every capture frame for stray icons and retake.
- Raw simulator recordings are variable frame rate; convert to 60 fps CFR before any edit or render.
- Punch-ins clipped the status bar; keep the 9:41 bar inside the frame or crop past it on purpose.
- Text whipped out left a smear at the frame edge; push the exit far enough past the frame.
- The lockup's first frame was empty; start the logo plate with the mark already in its blur.
- The editor's best export preset caps around 12 Mbit/s; judge sharpness on the master, not a preview.
- Music picked by tags and beat analysis still needs a human listen before cutting to it.
- The editor has no slip edit; move, trim and re-crossfade the clip instead (`src/ocl/ops-slip2.json`).
