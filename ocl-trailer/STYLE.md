# Style recipe: Orb Cut Lite release trailer

Concrete enough that an agent can make a new film in this flavor from this file alone.

## Structure

Grid: 120 BPM at 60 fps, so 1 beat = 30 frames, 1 bar = 120 frames. Every cut is on a beat; every scripted
action inside a UI shot lands on a whole beat after its in-point. "f" = film frame at 60 fps.

| Beat | Frames | Seconds | What is on screen | Words |
| --- | --- | --- | --- | --- |
| Montage | 0-120 | 0.0-2.0 | Six shots of films made in the editor: 2 x 30 f, then 4 x 15 f (EMS phones turning, a 3D lookdev capsule, a routing diagram, a product line drawing, one robot-arm shot, speed bars). Mostly non-robotics, at most one robotics shot | |
| Wall | 120-240 | 2.0-4.0 | A wide wall of those films drifting, title over it | Made in Orb Cut Lite. |
| F1 | 240-330 / 330-540 | 4.0-9.0 | Slide (on the drop), then the whole editor in a plain browser window, playing | In your browser. |
| F2 | 540-630 / 630-840 | 9.0-14.0 | Slide, then people join the presence stack one per beat, named playheads spread, two people edit at once | Multiplayer. |
| F3 | 840-930 / 930-1080 | 14.0-18.0 | Slide, then a person's agent adds a title (agent playhead, outline, toast, "via MCP" row in Activity) and moves a clip | Your agents edit too. |
| F4 | 1080-1170 / 1170-1320 | 18.0-22.0 | Slide, then trim, split, a cross dissolve, a title dropped in, each on a beat | A real timeline. |
| F5 | 1320-1410 / 1410-1560 | 22.0-26.0 | Slide, then tall audio tracks with waveforms: fade in, fade out, volume to -6 dB | Audio tracks. |
| F6 | 1560-1650 / 1650-1800 | 26.0-30.0 | Slide, then delete, undo, redo, the Versions drawer, restore an older version | Undo anything. |
| F7 | 1800-1890 / 1890-2040 | 30.0-34.0 | Slide (on the top-end lift), then a real export finishing with "N of M frames reused", Copy link -> Copied | Only the change re-renders. |
| Lockup | 2010-2250 | 33.5-37.5 | 30 f crossfade out of F7; the mark snaps into focus on the final hit (f2040), name rises, second line 9 f later; to black by f2220 under the music fade | Orb Cut Lite / Edit together. |

Each feature is a pair: a **1.5 s centred title slide (title only, never a subtitle)**, then **2.5-3.5 s of the
flat, whole-editor UI** with the action landing on beats. Hard cuts everywhere; the only soft transition is the
30 f crossfade into the lockup.

## Look

- **Palette:** near-black slides (`#060708`), black lockup, white titles (`#F5F6F8`), grey second line on the
  lockup (`#8A8F98`). The one accent is the editor's agent violet (`#B48EF0`) on the word "agents", because in the
  product that colour means "an agent did this". Orange only inside the logo mark. No accent borders, bars or
  stripes, no KPI cards, no feature counter ("1 / 7" was tried and cut as clutter).
- **Type:** Inter (the editor's own font), weight 680, tracking -0.035 em, features cv11 + ss03. Slide titles
  150 px on a 1080 frame, centred, cap height on y 532 (optical centre, just above the middle); a long title
  auto-fits down (F7 sits at 138 px). Wall title 150 px. Lockup: wordmark 150 px, "Edit together." 71 px at
  weight 500 in grey. Words rise out of a soft blur with a small scale settle, staggered 2 f per word, starting
  3 f before the cut; a 2% push holds; a 6-frame exit to black. 29 words in the whole film.
- **Motion:** no camera language beyond a flat push. The UI shots are the whole editor, readable at 1080p (header
  and presence, viewer, inspector, timeline). At most an eased push of 4-8% toward where the action is (F1 1.04,
  F7 1.08 toward the Export dialog), never a macro close-up, no dolly, no tilt, no depth of field.
- **Footage / plates:** every UI frame is the real editor running a real session: a seeded demo cut, seeded
  fictional collaborators (presence, playheads, toasts), a real MCP agent, a real export whose reuse count is the
  server's own number. The montage is cut from finished films made in the editor.

## Sound

- **Music:** "Soft Minimal" by Pavel Bekirov (Pixabay 113441), Pixabay Content License: free commercial use, no
  attribution required. 120 BPM minimal deep house: soft four-on-the-floor kick, warm sub, plucked 16th arpeggio.
  The track is registered with YouTube Content ID, so a YouTube upload can draw a claim; it is cleared with the
  license certificate from the track page. Look for the same shape: pulse from frame 1, a riser into a clear drop,
  a steady groove with no fills, a top-end lift near the end, a final hit with a ring-out. Measure the grid from
  kick onsets; beat trackers lie.
- **Edit of the track:** source 22.03-52.03 s at film 0.0-30.0 (the riser runs 1.0-3.9, the **drop lands at 4.0 s
  = f240, the first slide**); then source 158.04-165.53 s (the track's own last bars and outro) at film 30.0-37.5,
  joined on the bar with a 1-frame crossfade, so the top end opens on F7's slide (f1800) and the **final hit lands
  at 34.0 s = f2040, the mark**. Music at -6 dB, fade out 36.5-37.5. Master: -15 LUFS integrated, LRA 4.4 LU,
  true peak -3.3 dBTP.
- **SFX:** "Soft luxury air whoosh #8" (Pixabay 592506) at -15.5 dB, peaking into the drop at f240; "Low Thumpy
  Kick Reverb Hit" (Pixabay 494833) at -9.5 dB on the mark hit at f2040. Both Pixabay Content License, Content ID
  free. No audio is committed here.
- **Edit rhythm:** slide 3 beats, UI shot 5-7 beats; one action per beat inside a shot; montage on 8ths and 16ths
  of the bar (30 f, then 15 f). It breathes on the lockup.

## Budgets

- Word budget: 29 on screen (wall 5, seven titles 19, lockup 5); one title per feature, 1-4 words each.
- Shot count: 6 montage + 1 wall + 7 x (slide + UI) + lockup = 22.
- Length: 37.5 s (2250 frames at 60 fps).

## Pipeline

1. **Seed a demo session.** Run the editor locally on a spare machine against a throwaway database: a seeded
   "Launch film" cut with real media, seeded fictional collaborators, an MCP agent with its own key.
2. **Capture flat.** Drive one observer tab in a headless browser (1600x900 CSS, DPR 2, dark theme) in virtual
   time at 30 fps, one PNG per step. A script fires each action (join, drag, trim, split, restore, export) on the
   exact step of its beat ([`src/capture/shots.json`](src/capture/shots.json)). Remote collaborators and the agent
   act through the product's real APIs, so presence, toasts and Activity rows are the product's own.
3. **Encode plates.** Double each step to 60 fps, scale to 1920x1080, optional eased push <= 8%, H.264 CRF 12,
   BT.709, 30 f handles each end. F1 is composited into a plain, unbranded browser window.
4. **OCR scrub.** Tesseract every 4th frame of every plate: no emails, real names, keys or local addresses.
5. **Render graphics.** Slides, wall title and lockup from JSON specs with [`src/render.py`](src/render.py). The
   editor drew ProRes alpha as black, so the wall title is composited onto its footage before upload.
6. **Assemble in OCL.** A script writes the whole cut as an orb-cut/1 document from the plate names and the beat
   grid and puts it with `--base-version` ([`src/ocl/build_doc.py`](src/ocl/build_doc.py)). Later changes (v2.1's
   title-only slides) swap only the affected clips' media, and the incremental export re-renders only those
   frames (1620 of 2250 reused).
7. **QA.** Probe, EBU R128, 16 stills at key frames plus one per slide (checked by eye and gain-boosted for a
   stray second line), then the 720p two-pass Slack copy and its stills.
