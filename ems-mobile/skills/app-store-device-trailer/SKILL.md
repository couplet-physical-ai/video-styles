---
name: app-store-device-trailer
description: Make a 20-40 s App Store / launch trailer for a mobile app the way the EMS mobile trailer was made - real app footage from the iOS simulator with demo data, 3D device plates rendered in code, every cut on the beat of a licensed track, assembled in Orb Cut Lite. Use for "make an App Store trailer", "launch video for our app", "Apple-style app promo".
---

# App Store device trailer

Goal: a short trailer where the real app does a few things on phones that never stop moving,
and every change lands on the music. Read `../../STYLE.md` and `../../NOTES.md` first; they
are the reference cut.

## Inputs to ask for (once, up front)

- The app build for the simulator and how to reach demo or sample data without an account.
- The one-line promise (e.g. "your whole fleet, live, in your pocket") and the closing line.
- Four to eight screens worth showing, ranked.
- Logo mark (PNG with alpha) and product name.

## Hard rules

- Demo or sample data only. No real accounts, customers, sites, names or emails on screen.
- Numbers only inside the app's real UI. No KPI / stat cards, no accent borders or stripes;
  brand color on the logo mark only.
- Under 30 words on screen, one short line per type moment.
- Every cut on a beat. The product lands on the drop, the logo on the last hit.
- Music must be licensed for commercial use (for example the Pixabay Content License);
  record the track page and license in the folder.
- Assemble, time and export in Orb Cut Lite; render anything it cannot animate into plates.

## Steps

1. **Script on a grid.** Pick 2-3 candidate tracks (85-100 BPM, short riser, clear drop,
   hard final hit). Detect BPM and the drop, listen to each, choose one. Write a shot table
   in beats: cold open on the riser (~6 s), product on the drop, 2-beat shots through the
   middle, 4 beats for shots that enter and then punch in, 8th-note cuts only at peaks,
   ~3 s lockup. Plan the music edit (bar-line jump to the track's ending if needed).
2. **Capture.** Boot the largest current iPhone simulator, override the status bar to 9:41
   with full signal and battery, install the build. For each screen, write a Maestro flow
   (taps, scrolls, deep links, long holds) and record it with
   `xcrun simctl io booted recordVideo --codec h264 <take>.mp4` running in the background.
   Retake anything showing stray icons, debug UI or real data.
3. **Normalize.** Convert every take from VFR to CFR:
   `ffmpeg -i take.mp4 -vf fps=60 -c:v libx264 -crf 12 cfr/<name>.mp4`.
4. **Render plates.** One plate per shot at 1920x1080 60 fps with 0.1-0.2 s handles. Per
   plate: the phone as a thin slab with rim and side wall, a 3D turn plus a dolly,
   expo-out entrances, expo-in into the cut, punch-ins onto one UI element, light sweeps
   on reveals, 4-12 sub-frame motion-blur samples on fast moves, words that rise from a
   blur on 8th notes and leave with a whip or blur-up, light grain. Reference code:
   `../../src/render.py` and `../../src/shots.py`. Offload rendering to a spare machine.
5. **Assemble in Orb Cut Lite.** Lay plates on V1 at their beat frames with batch edit ops,
   the music clips on A1 at -14 LUFS, a few short crossfades (4-6 frames) where a
   move needs to carry, a fade out at the end. Example batches: `../../src/ocl/`.
6. **QA.** Onset-detect the exported audio and confirm each cut is within ~1 frame of a
   beat. Pull the first, middle and last frame of every shot and look at them: empty first
   frames, text smears at frame edges, clipped status bars, wrong screens. Watch and listen
   to the whole film once at full speed.
7. **Export.** The 1080p60 master, then a share copy: 1280x720, two-pass x264 sized under
   ~2.5 MB (bitrate about 2.3 MB x 8 / seconds, minus 64 kbit/s AAC), `-movflags +faststart`.

## Done when

The master and share copy play cleanly, every cut is on the grid, no frame shows real data,
and the credits (track, license) are written down next to the film.
