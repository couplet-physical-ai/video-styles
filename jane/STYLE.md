# Style recipe: Jane, muscle memory for robots

Concrete enough that an agent can make a new film in this flavor from this file alone.

The flavor: a calm, confident pitch for a research product. One metaphor (a gym for robots),
one giant number per beat, real recorded footage, and a voice that explains it in plain words.
Fast is in the cut, not in the type.

## Structure

124 beats at 128 BPM (one beat = 0.469 s = 14.06 frames at 30 fps). Every cut is on a beat.
Cut times below were measured on the final with ffmpeg scene detection; they agree with the
beat grid to the frame. Words = voiceover words in that beat. On-screen numbers are left out
of this file on purpose; the film is the record.

| Beat | Seconds | Beats | What is on screen | VO (paraphrased) | Words |
| --- | --- | --- | --- | --- | --- |
| HOOK | 0.0-2.8 | 6 | "What if robots could go to the gym?" in white mono on black. Nothing else. | asks the hook question | 8 |
| M1 montage | 2.8-8.4 | 12 | Music drop on the cut. Three full-frame recorded runs, 2 beats each (cuts at 3.7, 4.7, 5.6), then a 2x2 grid. Caption "Practice all day. Get better every night." lower left. | practice all day, better every night | 7 |
| LOGO | 8.4-12.7 | 9 | Jane mark + wordmark, tagline "Muscle memory for robots." under it, centered on black. | "This is Jane. Muscle memory for robots." | 7 |
| H1 parallel | 12.7-18.3 | 12 | A wall of tiles of different runs, 16 tiles growing to 64 at 14.5 s, dimmed. One giant count of robots practicing at once lands over it, with a caps label and a small source line. | how many robots practice at once | 8 |
| H2 hours | 18.3-24.8 | 14 | Same wall. Hours of practice (giant, counts up), a plain sentence that turns it into months of practice in weeks of real time, then total runs (counts up). | months of practice in weeks; total runs | 13 |
| DREAM | 24.8-33.3 | 18 | Headline "Every night, Jane rewrites its own skills." Below it the real code diff Jane wrote overnight, in small mono. Right column: "Ships only if it wins", the rehearsal wins (giant) and losses (giant, dim). | rewrites its own skills; ships only if it wins on unseen tasks | 19 |
| FAST | 33.3-38.9 | 12 | Left: decision time per step (giant) and how much less it asks an AI model for help (counts up). Right: one recorded run in a hairline frame, captioned "recorded run · lab twin · 2x". | decision speed; asks for help less | 11 |
| DOOR | 38.9-43.6 | 10 | "A door it couldn't open." Same door, two recorded clips side by side: BEFORE (dim score) and AFTER ONE NIGHT (white score, ✓ OPENED). | the door, before and after one night | 9 |
| UNSEEN | 43.6-47.3 | 8 | "Tasks it has never seen." Jane after practice vs the skills it started with: two numbers counting up, each over a thin bar drawn to scale (white vs grey), plus one small recorded clip. | score on tasks it has never seen | 8 |
| RAPID | 47.3-53.9 | 14 | No VO, music up. 13 one-beat cuts (0.47 s each, last one held 2 beats), each a different kind of task with a plain label ("Doors", "Wiping", "Peg insertion"...). Right column: KINDS OF WORK and TASKS counters tick up with the cuts. | (none) | 0 |
| Z close | 53.9-58.1 | 9 | Jane mark + wordmark, tagline, small Exowatt logo below. 45-frame music fade-out. | "Jane. Muscle memory for robots." | 5 |

Chapters in the OCL timeline: Hook (HOOK, M1, LOGO) · Scale (H1, H2) · How it gets better
(DREAM, FAST) · Results (DOOR, UNSEEN) · Depth and close (RAPID, Z).

## Look

- **Palette:** background `#0E0E0E`. Text `#F2F2F0` (ink), `#A3A3A3` (secondary), `#8A8A8A`
  (labels), `#6A6A6A` (dim: the "before" number, the losses). Hairlines `#1F1F1F` / `#2E2E30`.
  Green `#9CC3A6` only as the color of a ✓ word, never a fill or border. Footage is the only
  color in the frame.
- **Type:** Commit Mono only (400 and 700, OFL), everywhere: headlines, numbers, labels. Giant
  numbers are 700, about 20-25 % of frame height, centered or left-aligned on the column.
  Headlines 60-74 px at 1080p, meaning lines 44 px, labels 24 px caps, tracked +0.12 em, in
  grey. Two lines of headline at most. One big number per idea, two at most (before/after,
  Jane vs baseline). Each line holds for the whole shot; nothing leaves before the cut.
- **Motion:** almost none, on purpose. Each word rises into its own line box (about 0.4 of its
  size, 7-frame ease-out-quint) and is fully opaque exactly on its beat. Hairlines grow left to
  right in 8 frames. Numbers count up to their value. No camera moves on cards, no zooms, no
  transitions: every picture cut is a hard cut. Footage moves only because it is footage.
- **Footage / plates:** only recorded successful runs from the robot's simulated lab ("lab
  twin"), never sim-only beauty renders, never a failure clip. Heroes are HD re-renders of
  recorded episodes; the tile walls use recorded clips, and some rapid-fire cells use the
  logged camera frames of real episodes. Each tile has its own start point and speed (2-4x) so the wall never pulses
  in sync. A small grey caption says what it is: "recorded run · lab twin · 2x". Footage that
  has burned-in text is cropped, not covered.
- **Frames:** footage in a window gets a neutral hairline mat (2 px `#2E2E30`), never a
  colored border, never a tinted box.

## Sound

- **Music:** "Minimal Techno 01" from Mixkit (Mixkit Stock Music Free License, free for
  commercial use, no attribution required). 128 BPM: the build's beat grid, and measured with
  librosa on the track (127.6-128.4 BPM). Steady four-on-the-floor minimal techno with a clear
  drop, so it carries a calm voice without sounding like
  an ad. The cut starts the track at its beat 90, so its drop (track beat 96) lands exactly on
  the montage at 2.8 s. More like it: Mixkit's techno/minimal tags, 120-130 BPM, with a drop
  you can place on beat 6-8 of the film.
- **Mix:** music at full level between lines, about -7 dB under the voice. Ducking is done by
  splitting the music clip at each duck boundary and crossfading: 6 frames down, 16 frames back
  up. The voice is about -13.5 LUFS per line. Final mix about -14 LUFS integrated, peak about
  -2 dB. 45-frame fade at the end.
- **Voice:** one designed voice, warm and a little raspy, not a stock preset (ElevenLabs
  `eleven_v3`, Voice Design, fixed seed so every regenerated line matches). One request per
  line. Each line is trimmed, sped up 1.06x, and leveled. The first syllable comes 0.3 s after
  its cut. Lines on the same shot are 0.4 s apart. The robot brain is "it", never "she".
- **Edit rhythm:** every cut on a beat. Shots are 6-18 beats (about 3-8 s), and only the
  montage and the rapid-fire break that rule with 2-beat and 1-beat cuts. It breathes twice:
  after the logo (VO stops, music up), and in the rapid-fire run, where there is no VO at all
  and the music carries the cuts. VO never runs across a shot boundary.

## Budgets

- **Word budget:** 95 VO words in 12 lines over 58 s (about 1.6 words/s, under 100 wpm). No
  line over 12 words. On screen: one headline or one sentence per shot, plus a number and a
  caps label. The VO never reads the screen word for word; the screen shows the key phrase or
  the number.
- **Shot count:** 11 shots, 25 hard cuts (10 between shots, 3 inside the montage, 12 inside the
  rapid-fire run).
- **Length:** 59 s or less, a hard cap from the brief. To fit, trim beats from shots, never
  speed up the voice further.

## Pipeline

1. **Facts first.** Every number on screen and in the VO has a source file and a line in a
   facts table before any card is drawn. Improvements only: no money, no failures, no
   "not ready yet".
2. **Script.** Write the VO in plain words for a non-technical viewer, one idea per line,
   numbers spoken the way a person says them, in words. Generate each line with
   the designed voice and fixed seed. Measure each line's duration.
3. **Plan on the beat grid.** One table in code: shot id, beats, VO lines. Shot starts are
   cumulative beats, so changing one shot's length moves everything after it on the grid. VO
   onsets come from the table (cut + 0.3 s; +0.4 s between lines). See
   [`src/vo-script.md`](src/vo-script.md).
4. **Plates.** Pick recorded successful episodes only. Trim, crop and scale each to the exact
   window size and frame count it plays in, with ffmpeg. For the tile walls, give each tile its
   own in-point and speed. For rapid-fire cells with no clip, use the episode's logged camera frames,
   spread evenly over 1.9 s and upscaled.
5. **Cards.** Draw every shot frame by frame in Python with Skia at 1920x1080: type, numbers,
   hairlines, with the footage composited into its window. Render one H.264 file per shot (CRF
   14, BT.709) of exactly its beat length. The drawing helpers (palette, type scale, "land on
   the beat" rise) are in [`src/gfx-kit.py`](src/gfx-kit.py).
6. **Assemble in OCL.** Upload the shots, VO lines and music to one Orb Cut Lite project.
   Build the timeline as four atomic batches of operations: (1) the shots end to end on V1, (2)
   the VO lines at their planned frames plus the music from its in-point, (3) the ducking
   splits and crossfades on the music, (4) scenes and chapters named after the shots. The
   resulting timeline is [`src/ocl-cut-v6.json`](src/ocl-cut-v6.json) (media ids replaced by
   labels).
7. **Render and check in OCL.** Render the master in OCL; the export is the deliverable, never
   re-muxed. Check frames from the middle and end of every shot, run speech-to-text on the
   master and compare it with the script, and measure loudness. Save every round as a new OCL
   version so the editor can roll back.
8. **Deliver.** The OCL export plus the editor link, so the film can be opened and changed by
   hand.
