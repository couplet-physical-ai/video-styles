# Style recipe: Exowatt EMS App Store trailer

Concrete enough that an agent can make a new film in this flavor from this file alone.

## Structure

Grid: ~92 BPM, one beat = 0.652 s, 8th = 0.326 s. The drop is at 6.0 s and every cut sits on
a beat counted from it. "Beats" is the shot's length on that grid.

| Beat | Seconds | What is on screen | Words | Cut in |
| --- | --- | --- | --- | --- |
| 1 (cold open, riser) | 0.00-2.09 | Phone rises from black at a 62° tilt, screen wakes, light sweep, dolly-in | | Fade from black inside the plate |
| 2 (3 beats) | 2.09-4.04 | Kinetic type, one word per 8th note, blur-up exit | Your whole fleet. | Hard cut |
| 3 (3 beats) | 4.04-6.00 | Fleet list flies up and untwists while scrolling; dolly-in speeds up into motion blur | | 6-frame crossfade |
| 4 (2 beats, DROP) | 6.00-7.30 | Scale-and-blur match onto the Executive availability bar | | Hard cut |
| 5 (2 beats) | 7.30-8.61 | Three phones fan out in depth with parallax | | Hard cut |
| 6 (2 beats) | 8.61-9.91 | One word slams in, whips out left | Live. | Hard cut |
| 7 (4 beats) | 9.91-12.52 | Operations phone whips in beside the line; text whips out; punch-in to the live power flow | Power flow. / Every kilowatt, as it moves. | Hard cut |
| 8 (2 beats) | 12.52-13.82 | Balance of plant slides up from below | | Hard cut |
| 9 (2 beats) | 13.82-15.13 | Assets list; the app's own push to the P3 detail lands on the beat (scale-and-blur) | | Hard cut |
| 10 (2 beats) | 15.13-16.43 | Faults whips in beside the line, then punch-in | Faults, first. | Hard cut |
| 11 (2 beats) | 16.43-17.74 | Type on 8th notes, whip-up exit (music jumps 32 bars here) | In your pocket. | 6-frame crossfade |
| 12 (2 beats) | 17.74-19.04 | Tab montage, one tab per 8th: Fleet, Alerts, Reports, Account | | Hard cut |
| 13 (4 beats) | 19.04-21.65 | SLA & Reporting and Financials side by side, entering from opposite directions; dolly out; light sweep | | Hard cut |
| 14 (4 beats) | 21.65-24.26 | Reports phone swings in beside the line, then punch-in | SLA and reporting, built in. | Hard cut |
| 15 (4 beats) | 24.26-26.86 | Five-phone carousel speeds up into a motion-blurred spin, dips to dark | | Hard cut |
| 16 (lockup) | 26.86-30.00 | On the last big hit the logo mark slams in out of blur, the name rises, the store line one beat later; 0.45 s fade out | Exowatt EMS / Now on the App Store. | Hard cut |

## Look

- **Palette:** near-black background with a faint center vignette and light grain. White
  for headlines, warm gray for second lines. Color comes only from the app's own UI. Brand
  orange on the logo mark only. No accent borders, bars or stripes. No KPI or stat cards:
  numbers appear only inside the app's real screens.
- **Type:** Helvetica Neue Bold for headlines (about 110-170 px on a 1080 frame, "Live."
  at ~330 px), Medium for the second line (~46-60 px). Center for full-frame lines, left
  or right of the phone when type shares the shot. Words rise out of a short blur, one per
  8th note; a line holds 1-2 beats, then leaves with a blur-up, whip-left or whip-up.
- **Motion:** the camera never stops. Phones are thin slabs with a visible metal rim,
  turning 15-60° while the camera dollies. Entrances use expo-out (fast then settle); moves
  into a cut use expo-in so the cut lands at peak speed. Punch-ins land on one piece of
  real UI (availability bar, power flow, faults, report header). Whips and fast moves get
  4-12 sub-frame motion-blur samples. Light sweeps cross the glass during reveals.
  Transitions: mostly hard cuts on beats; whips into hard cuts read as one move; two
  6-frame crossfades; no dissolves elsewhere.
- **Footage / plates:** every screen is the real app on an iPhone 17 Pro Max simulator, demo
  fleet with sample data, clean 9:41 status bar. Captures are converted from VFR to 60 fps
  CFR. The device, 3D moves, punch-ins, whips, light sweeps and all type are rendered into
  plates (one plate per shot, with handles), because the editor has no keyframes, no 3D and
  no animated titles. No stock footage, no templates, no store badge artwork.

## Sound

- **Music:** "Energetic Hip-Hop" by BLESKSOUND on Pixabay
  (https://pixabay.com/music/beats-energetic-hip-hop-612652/), Pixabay Content License: free
  commercial use, no attribution required. ~92 BPM. Look for the same shape: a short riser,
  a clear drop, a hard last hit with a ring-out. Search Pixabay "beats" or "hip hop" at
  85-100 BPM, then listen before cutting.
- **Edit of the track:** source 0:02.16 to the drop (lands at 0:06.0 in the film); at 16.4 s
  a 32-bar jump to the track's ending with a 4-frame crossfade on the bar line, so the
  track's own ending closes the film; 0.6 s fade to end at 30.0 s. Loudness -14 LUFS.
- **Edit rhythm:** every cut on a beat, checked by onset analysis to within ~1 frame. Two
  beats per shot through the middle, three before the drop, four for shots that do two
  things (enter, then punch in). 8th-note cuts only at peaks (type, tab montage). It breathes
  at the pair shot and the lockup.

## Budgets

- Word budget: 28 words on screen in 8 lines, no line over 7 words.
- Shot count: 16 plates in 30 s (~1.9 s average, shortest 1.3 s).
- Length: 30 s.

## Pipeline

1. Build the app for the simulator, boot an iPhone 17 Pro Max, set a clean status bar
   (`xcrun simctl status_bar booted override --time 9:41 ...` full bars, charged).
   Use the demo path only; no signed-in account, no real customer data.
2. Record each take with `xcrun simctl io booted recordVideo` while a Maestro flow does the
   taps, scrolls and deep links ([`src/maestro/`](src/maestro/)). Add long holds so every
   screen has spare seconds. Check the home screen and every frame for stray icons or
   debug UI.
3. Convert every capture from VFR to 60 fps CFR before anything else.
4. Pick the track, find its BPM and the drop, and write the beat grid. Time every shot in
   beats from the drop.
5. Render one plate per shot at 1920x1080 60 fps with handles ([`src/shots.py`](src/shots.py),
   [`src/render.py`](src/render.py)), on a spare machine since it is CPU-heavy. Keep the
   status bar inside the frame on punch-ins and make sure text that whips out clears the
   frame.
6. Assemble in Orb Cut Lite with batch edit ops ([`src/ocl/`](src/ocl/)): plates on V1 at
   their beat frames, the two music clips on A1, the crossfades, the fades.
7. QA: run onset analysis on the export and compare cut frames to the beat grid; pull a
   still per shot and check the first and last frame of every plate (empty lockup frame,
   text smears, clipped status bar); listen to the whole thing once.
8. Export the 1080p60 master, then a 720p Slack-size copy (two-pass x264, under ~2.5 MB).
