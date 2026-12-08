---
name: feature-showcase-trailer
description: Make a 30-45 s release trailer for a software product the way the Orb Cut Lite trailer was made - a few seconds of proof (real work made with the product), then one feature at a time as a centred title slide followed by the real, whole, flat UI doing that feature on the beat, ending on a lockup. Use for "release trailer", "feature showcase video", "launch video for our app/tool" when the product's UI is the star.
---

# Feature showcase trailer

Goal: the viewer sees what the product does, one feature at a time, in the real product, readable on a phone.
Read `../../STYLE.md` and `../../NOTES.md` first; they are the reference cut.

## Inputs to ask for (once, up front)

- The 5-8 features worth a shot, ranked, each as one short claim (1-4 words).
- A way to run the product locally with seeded demo data and fictional users (never real accounts or data).
- Finished work made with the product, for a 2 s opening montage.
- Logo mark (SVG), product name, a 2-3 word closing line.

## Hard rules

- Title slides are a title alone: no subtitles, no counters, no stat cards, no accent borders. 25-35 words total.
- UI shots show the whole product, flat and readable. At most an eased push of <= 8% toward the action. No macro
  close-ups, no dolly, no tilt, no depth of field.
- Every number and label on screen is the product's own. If a shot needs a label the product lacks, ship the
  feature first. Speed claims only from like-for-like benchmarks; if it ties, say what is true without a number.
- Colour only where it means something in the product; brand orange on the logo mark only.
- Licensed music (e.g. Pixabay Content License), track and license written down, audio never committed.
- Assemble, mix and export in Orb Cut Lite.

## Steps

1. **Grid and track.** Pick a calm track around 110-125 BPM with a riser, a clear drop, a steady groove, a late
   top-end lift and a final hit. Measure the grid from kick onsets. Lay the film on it: montage 2 s, wall + title
   2 s, the first slide on the drop, slide 3 beats + UI 5-7 beats per feature, the last slide on the lift, the
   mark on the final hit, a 30 f crossfade into the lockup, black under the music fade.
2. **Seed and script.** Run the product locally with a seeded session and fictional collaborators. For each
   feature write a shot list: used frames, push, and the action on each beat (`../../src/capture/shots.json`).
3. **Capture.** Headless browser, fixed viewport at DPR 2, virtual time at 30 fps, one PNG per step, actions fired
   on their exact step; other people and agents act through the product's real APIs. Encode to 1920x1080 60 fps
   with 30 f handles. OCR every plate for emails, names, keys, addresses.
4. **Graphics.** Render the slides, wall title and lockup from JSON specs (`../../src/render.py`): big centred
   title, words rising from a blur on the cut, a 2% push, a 6-frame exit.
5. **Assemble in OCL.** Build the cut document by script from plate names and the grid, put it with
   `--base-version` (`../../src/ocl/build_doc.py`). Hard cuts, one crossfade into the lockup. Music around
   -6 dB, a whoosh into the drop, a low hit on the mark; master near -15 LUFS.
6. **QA and export.** Stills at every shot and one per slide (look for a stray second line, unreadable UI,
   anything real), EBU R128, watch it once at full speed. Export the 1080p60 master, then the 720p two-pass
   share copy (<= 2.5 MB).

## Done when

Every feature is a title plus the real product doing it on the beat, the word count is under budget, no frame
shows real data, and the credits (track, SFX, licenses) sit next to the film.
