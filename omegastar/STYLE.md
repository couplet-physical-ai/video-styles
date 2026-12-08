# Style recipe: OmegaStar intro film

Concrete enough that an agent can make a new film in this flavor from this file alone.

## Structure

Grid: 120 BPM at 60 fps, so 1 beat = 30 frames, 1 bar = 120 frames. Every cut is on a beat; every move inside a
shot lands on a beat or a half beat. "f" = film frame at 60 fps. Music marks: drop 4.00 (f240), breath 22-24, lift
24.00 (f1440), stop + hit 32.00 (f1920).

| Beat | Frames | Seconds | What is on screen | Words |
| --- | --- | --- | --- | --- |
| Slide | 0-90 | 0.0-1.5 | Title slide over the groove and riser | Every team built its own app. |
| Cards | 90-240 | 1.5-4.0 | Four app cards (ExoTree, Mini MES, ExoLog, Parts.xlsx) fly in from depth one per beat into a loose 2x2, each with the same three rows: Part, Serial, Revision. The camera eases in | |
| Same field | 240-480 | 4.0-8.0 | On the drop: Part, then Serial, then Revision light a quiet band in every card, one row every 68 f; a thin line joins the same row across cards. Grey line where the values match, red line with a small ✕ disk at its middle where they differ (a serial missing a zero, Rev B against Rev C). The previous row dims as the next one lights | |
| Slide | 480-570 | 8.0-9.5 | | One record. |
| Merge | 570-720 | 9.5-12.0 | A one-second eased glide: the four cards slide to the centre and flatten, three dissolve into the first, whose title changes to OmegaStar while it moves. Its rows settle green top to bottom, then four small app chips land below with thin green lines up into it | |
| Slide | 720-810 | 12.0-13.5 | | Add your app. |
| Reuse | 810-960 | 13.5-16.0 | The OmegaStar record on the left; a new Quality card flies in on the right with empty values. One row at a time: a green line, a green tick disk, the value fills in | |
| Slide | 960-1050 | 16.0-17.5 | | One login. Every team. |
| Login | 1050-1200 | 17.5-20.0 | A small OmegaStar card at the top fans out to four team cards (Engineering, Manufacturing, Field Ops, Finance) on green links; each lights its own two pages (real nav names) with a green band and tick | |
| Slide | 1200-1290 | 20.0-21.5 | | Follow one part. |
| Chain | 1290-1680 | 21.5-28.0 | One continuous 2D diagram. Breath bar (21.5-24): the camera sits close and pans; a Zip card springs in with a line-drawn bolt, "Bolt · M10 × 40"; a line with a travelling pulse draws to NetSuite (tick on 22.5), then to Received · Austin (tick on 23.5). Lift (24.0): the camera pulls back and down; a Kit card lands; the bolt travels as a small chip down a curve into the Kit's contents row (tick on 25.0); the Kit draws into P3 unit P3-QRSIM-0001, the largest value on screen (tick on 26.0). Trace (26.5-28.0): the unit opens into its three kits, the path lights green to the right kit, the kit opens onto the bolt, everything off the path steps back | |
| One app | 1680-1830 | 28.0-30.5 | Web, Windows, macOS, iPhone land one per beat, the camera close on each, then all four together on 30.0. Each shows a different real screen of the product in drawn, unbranded window chrome | One app. / Web / Windows / macOS / iPhone |
| End | 1830-2040 | 30.5-34.0 | "The Operating System." on one line on near-black, other letters held at ~70% so the O and the S are only gently brighter. 31.1-31.5: "The" fades while "perating" crossfades to "mega" and "ystem." to "tar" in place. 31.5-32.0: the gap closes horizontally only (one in-out ease) into the lockup, landing on the kick at 32.00 (f1920) as the Exowatt mark fades in. In-out eases only: no spring, no stagger, no blur trick, no vertical travel. Fade to black by 34.0 | The Operating System. / OmegaStar |

Rhythm: slide 3 beats, picture shot 5 beats (the same-field shot 8, the chain 13). Hard cuts everywhere; the only
movement between states happens inside a shot (the merge), and it is calm.

## Look

- **Two grounds, nothing else.** Title slides on near-black `#060708` with white type `#F5F6F8`. Every picture shot
  on a light studio ground: `#E6E7EA` with a soft radial lift (`#F3F4F6` at the centre to `#E2E3E7`). No dark UI,
  no gradients beyond that lift, no texture.
- **Cards are the product, drawn.** White cards (`#FFFFFF`), radius 18 at 1080, a 1 px hairline `#E3E5E8`, two soft
  shadows (26 px down / 34 blur at 16%, 4 px down / 6 blur at 8%). Header: a small rounded colour square per app
  and the app name (Inter 650, 30 px), a hairline under it. Rows: label on the left (Inter 26 px, grey `#6B7079`,
  darker and bolder when lit), value in a white field box with a `#D5D8DD` hairline, in JetBrains Mono 29 px.
  App squares: ExoTree `#5B8DEF`, Mini MES `#D9B640`, ExoLog `#4BB3A8`, Parts.xlsx `#3FA66B`, Quality `#8E7BEF`,
  OmegaStar `#16181C`. It reads as a screenshot of a tidy product, but every pixel is ours, so it is sharp at any
  zoom and shows nothing private.
- **Colour means one thing each.** A lit row is a quiet band (`#E9EEF6`) on the label row, never a fill inside the
  value. Red `#E5484D` = the same field with a different value (line + ✕ disk). Green `#2F9E62` on a `#E4F4EA` band
  = the one record or a reuse (line + tick disk). Grey `#A3A9B2` = same value. Orange only inside the Exowatt mark.
  No accent borders, bars or stripes, no KPI cards, no glow.
- **Values look real and drift on purpose.** Part `P3-QRSIM-KIT-PCU`, serial `QRS1-E280-6894-0001-00A0`, Rev `C`; the
  copies say `P3-QRSIM-PCU`, `PCU-01`, `…-0A0`, `QRS1E28068940001`, Rev `B`. Test-unit IDs, not customer data.
- **Type:** Inter (the product's font), weight 680, tracking -0.035 em, features cv11 + ss03. Slide titles 150 px on
  a 1080 frame, centred, cap height on y 532, auto-fit to 1640 px wide. Words rise out of a soft blur with a small
  scale settle, staggered 2 f per word, starting 3 f before the cut; a 2% push holds; a 6-frame exit. The lockup
  wordmark is 150 px, the mark 1.18 cap heights tall. Sentence case, a full stop on every slide.
- **Motion:** every shot moves. The cards are true perspective planes under a pinhole camera; each shot eases the
  camera across its whole range (handles included) by a few degrees of yaw and pitch and 5-15% of distance. Cards
  arrive from depth (520 units back, 18° of yaw, expo-out); lines draw on with a dot at each end; disks pop with a
  small overshoot; nothing bounces twice. One idea moves at a time. Sub-frame motion blur (8 samples, 0.75 shutter)
  on fast frames.
- **Real product:** only in the "One app" shot, 2.5 s: a real light-mode screen per device (items list in a browser
  window, docs home in a Windows window, admin visibility in a macOS window, a procurement dashboard on the phone).
  Window chrome is drawn flat around the captures. Personal rows, user names and fault lists are cropped or painted
  out; never a whole window shrunk to unreadable size elsewhere.

## Sound

- **Music:** "Rainy Day" by SoSimpleAudio, Pixabay 639745, Pixabay Content License (commercial use, no attribution,
  no standalone redistribution). 120.00 BPM house: kick from frame 1, filter-swept top end, a one-bar break with a
  riser into a clear drop, a steady groove, a kick-out breath bar, and a dead stop on a downbeat with a sub ring. The
  track is registered with YouTube Content ID: download the license certificate from the track page before any
  YouTube upload. Chosen in a model listening shootout of 20 tracks anchored on what Felipe loved and hated (see
  `NOTES.md`). Look for the same shape: warm, major, confident, a pulse from frame 1, no vocals, no fills.
- **Edit of the track (34.000 s):** source 29.06-49.06 s at film 0-20 (break and riser 2-4, **drop at 4.00**);
  source 111.06-119.06 at film 20-28 (one groove bar, the **breath** 22-24 with the kick out and the bass kept, the
  **lift at 24.00** with kick and hats back); source 125.06-129.06 at film 28-32 (the track's last two bars); the
  **stop at 32.00**, sub ring-out, fade 33.4-34.0. All joins on downbeats with 10 ms equal-power crossfades.
- **Where the picture sits on it:** the same-field lines start on the drop; the chain's breath bar is the quiet,
  close part of the diagram and the camera pull-back lands on the lift; the lockup lands on the stop.
- **SFX:** "Low Thumpy Kick Reverb Hit" (Pixabay 494833) at -9.5 dB, transient on 32.00. Nothing else: no whooshes,
  no UI clicks. No audio is committed here.
- **Master:** -14 LUFS integrated, -1 dBTP ceiling (measured -14.0 LUFS, peak -2.0), LRA about 2.

## Budgets

- Word budget: 28 on screen outside the cards: six slides (21), "One app." plus four device labels (6), "OmegaStar"
  (1). Card words (app, team and step names, field labels, values) are UI and not counted. Never a second line under
  a title.
- Shot count: 13 (six slides, six picture shots, the end card).
- Real product screenshots: one shot, 2.5 s of 34. Everything else is drawn.
- Length: 34.0 s (2040 frames at 60 fps). The ceiling Felipe set was 34 s; the film was cut down from 50 s to fit.

## Pipeline

1. **Grid and track first.** Measure the beat grid from kick onsets, cut the track to length on downbeats, and mark
   the drop, breath, lift and stop. Lay every shot on that grid before drawing anything.
2. **Look test.** A 15 s cut (slide, cards arrive, same-field lines, merge, reuse) with the chosen track went to
   Felipe for a yes/no before the full film.
3. **Render plates.** [`src/film.py`](src/) has one class per shot with a deterministic `draw(canvas, frame)`; skia
   draws each frame at 1920x1080, the cards as perspective planes, the slides with the OCL-trailer kinetic type kit
   ([`src/kit.py`](src/kit.py)). Each plate is the used frames plus 30-frame handles each end, piped to ffmpeg as
   H.264 CRF 12, BT.709. Renders ran on a spare machine, a few minutes per plate.
4. **Assemble in OCL.** One script-built list of ops ([`src/ocl/`](src/ocl/)): every plate on V1 at its grid frame
   with in-point 30 (the handle), the music on A1, the hit on A2 at -9.5 dB, markers for drop / lift / hit, sequence
   loudness -14 LUFS / -1 dBTP. Each revision is a new OCL cut built from the previous one's ops with only the
   changed plates swapped, so every earlier cut stays watchable.
5. **QA.** A 1 fps contact sheet of the whole film, 4 fps sheets of every changed range, full-size frames at every
   shot start and on the 32.00 hit, a 390 px phone-width strip (card values must read), the loudness report, and the
   720p two-pass Slack copy (under 2.4 MB) checked at a few points. Look at every frame with real product pixels for
   names, emails, sites and faults.
