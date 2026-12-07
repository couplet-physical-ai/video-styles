# Notes: Physical AI at Exowatt launch film

## Feedback that shaped the final cut

- The brief: a hype film for X like a kinetic-type launch film, 45 s to 1 min, "Introducing Physical AI @ Exowatt", using the Physical AI site's videos, numbers, and styling → v1, a footage montage over the site's seven sections, cut to a 139 BPM trap track.
- On v1: "Too much footage, not enough text slides that look really good and are dynamic, and there are no numbers. Make it look and feel like the site. Less footage!" → v2 was rebuilt graphics-first: full-frame cards in the site's own design system, footage only in small windows, and a number on most cards.
- On v2: "Very, very good, very pleased, especially the editing style" → the edit language (beat grid, word rises, slams, whips, two drops) was locked and never changed again.
- On v2: "It jumps from one thing to the next too quickly when there's text on screen; let it breathe. Cut content 5-10% and keep the same length" → v3 had fewer elements per card, count-ups that finish early, and longer holds on the biggest cards.
- On v2: "The ball-bearing pour does not match the sunlight number" → the sunlight solver card now shows the P3 optics render (rays falling on the Hive lenses).
- On v3: "Everything says simulated. Don't mention simulated at all" → every SIMULATED / ISAAC stamp was removed. The sim is named once, as a thesis ("Rehearsed in Isaac Sim first").
- On v3: "P3 is consequential to our mission as a physical AI team, not the mission" → the hook became the team's own line ("Robots, drones, physics and models.") and the close became "Physical AI, in every stage."
- On v3: "The flash through everything we do is really cool; make it longer. Don't show the color palette" → the flash grew from about 1 s to 10 beats (six tiles, one per beat), and the palette tile was cut.
- On v4: "The P3 slide is good, but don't zoom in, and it's too long" → 8 beats, fully static.
- On v4: "Take the drone flip out entirely; the footage is not very good" → no drone footage anywhere. The word stays in the hook over a drawn hairline drone.
- On v4: "Don't just put up a random big number. Introduce what it is, then the number, then what it means. Convey an image" → the number-card grammar, an image for every number (bars to scale, the 12,288-square field), a research pass on editing and reading-time guidelines, and a story pass. The story pass added the stage index 01-04, cut three cards (drone, test stands, stack), and kept the length at 128 beats.
- v5, the story pass, shipped and went on X.

## Rules this film produced

- Make the film the source site in motion: lift its colors, fonts, and furniture exactly, and keep footage inside windows.
- A window shows exactly what its line says, at that moment. Choose `in_s` by looking at the frames.
- Never label our renders "simulated". Say what the robot or the solver does.
- Hook and close carry the team's mission line. The product (P3) is context that is named once and then used.
- Promise, then proof, then payoff: a numbered stage index, one proof card per stage in index order, a recap, and the same line again at the close.
- Every number card goes context → number with a plain-words label and an image → what it means → hold.
- Hold rule: ceil(0.7·N + 1) beats per element (long numbers count as 3 words, short ones as 2), plus 1 beat with a moving window.
- Define a term before using it (Hive, Receiver, Power block on the machine card), and use the same noun every time.
- When content is cut, keep the length. The freed beats go to holds, not to new content.
- Do not push or zoom anything the viewer has to read as a diagram.
- Count-ups finish within 0.75-1.5 beats so the final string holds.
- If the footage is weak, cut it and draw the subject in the film's hairline style.
- Labels in the flash carry no numbers, because 01-04 belong to the stages.

## Traps

- librosa's beat tracker reads "Trap Electro Vibes" at 112 BPM. It is 139: measure the kick spacing (~1.73 s = 4 beats) and fit the grid by hand.
- The audio model's drop times did not match the measured energy. Plot per-beat low-end energy on the fitted grid before you lock the edit.
- The track's second drop comes too late for a 55 s film. Splice inside the breakdown (track beat 100 → 120 at film beat 92) so it lands on the recap.
- Compute keyframes as float `k·BEAT − card_start` and round only at card edges, or hits drift off the beat over 128 beats.
- OCL refuses a byte-identical re-upload: point at the existing media (the final cut uses `G02-top-v4`; `pv-drone` was `drone-roll`).
- OCL's frame preview does not composite a ProRes 4444 alpha layer, but the export does. Check `-top.mov` layers in an export.
- One OCL track cannot hold overlapping clips: the flash's five overlapping windows need tracks `Windows 2-6`.
- `add_clip` has no `fade_out`; set it with a following `set_clip`.
- The p3-optics render turns into a colored diagram after 8.5 s. Keep its windows inside the rays section.
- An audio-model "listen" pass scores mood and cheesiness well. Never trust its tempo.
- The drop 2 recap board predates the house no-KPI-cards rule. In a new film, recap by relighting the stage index with each card's exact proof line rather than a grid of numbers.
- The Slack/X copy is a two-pass 720p transcode under 2.5 MB, uploaded without alt text. Larger files or alt text silently fail to post on Slack.
