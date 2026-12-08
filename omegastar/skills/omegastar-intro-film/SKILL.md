---
name: omegastar-intro-film
description: Make a 30-40 s film that explains a software platform to non-engineers with animated product cards, the way the OmegaStar intro was made - short white slides on near-black alternating with light shots of drawn, product-style cards in depth (same field across apps, mismatches marked, a calm merge into one record, reuse, one login, one item traced end to end), one brief real-product shot on devices, a quiet lockup on the music's final kick. Use for "intro film for our platform", "explain our internal system in a video", "data platform / ERP / one-record explainer", when there is no single UI feature to show off.
---

# Software platform explained with animated product cards

Goal: someone who has never written code watches once and can say what the platform does and why it matters.
Read `../../STYLE.md` and `../../NOTES.md` first; they are the reference cut, and the "Never again" list in NOTES is
binding.

## Inputs to ask for (once, up front)

- The one problem in one sentence (e.g. "every team built its own app, so every app keeps its own copy").
- 3-5 ideas the platform adds, ranked, each as a 1-4 word line ("One record.", "Add your app.", "One login.").
- The real apps, teams, fields and IDs it touches (names only; values can be test IDs), and one real object to follow
  end to end.
- The product's font and light-mode colours, a handful of clean real screens for one "it is real" shot, the logo
  mark (SVG), the name and the end-card line.
- The length ceiling. Ask; don't assume 50 s.

## Hard rules

- Prototypes or a 15 s look test with the real track first; the full film only after a yes.
- Cards, not metaphors: no liquid, chrome, paper, thread, machined blocks, 3D objects or explosions. One 2D visual
  language from start to end.
- The words explain: plain sentence-case slides, 1-6 words, about 25-35 words in the film. No slogans, no caps
  slams, no subtitles, and never zero words.
- Highlight the field's row, not the value; a thin line joins the same field across cards; red ✕ where values
  differ, grey where they match, green tick for the one record and reuse. Orange only in the logo mark. No KPI cards,
  no accent bars.
- Every shot moves (eased camera on perspective cards), one idea moving at a time; calm, never bouncy or quirky.
- Real screenshots: one short shot at most, cropped or framed so text reads, nothing private.
- Licensed music (e.g. Pixabay Content License), warm 115-125 BPM house with a drop, a breath, a lift and a stop;
  track and license written down, audio never committed. Assemble, mix and export in Orb Cut Lite.

## Steps

1. **Grid and track.** Run a music shootout anchored on known loved and hated tracks (forced-choice pairs, both
   orders); cut the winner to length on downbeats; mark drop, breath, lift, stop.
2. **Beat sheet.** Slide (3 beats) then shot (5 beats) per idea; the problem shot lands on the drop, the journey's
   quiet half sits in the breath and its big move on the lift, the lockup on the stop.
3. **Cards.** Build one `Card` type in the product's look (header dot + name, label/value rows, soft shadows) as a
   perspective plane, and draw every shot from it (`../../src/film.py`). Values that drift on purpose (Rev C vs B, a
   serial missing a zero).
4. **Shots.** Arrive in depth one per beat → same field lit row by row with lines and ✕ → a one-second glide into one
   record, renamed while it moves → a new app filling from it with green ticks → teams fanning out from one login →
   one object's path as a diagram, then traced back to the exact item → the product on its devices → lockup.
5. **Render.** Deterministic frames at 1920x1080 60 fps, plates with 30 f handles, on a spare machine.
6. **Assemble in OCL** from an ops list (`../../src/ocl/`); a new cut per version, only changed plates swapped.
7. **QA.** 1 fps sheet, phone-width strip (390 px), every real-UI frame checked for names, emails, sites, faults,
   loudness -14 LUFS, a 720p two-pass share copy.
8. **Revisions** in minutes: re-render only what changed. For a contested moment, render 3-4 short options and let
   the person pick.

## Done when

A non-engineer can retell the story from the slides alone, every card value reads at phone width, nothing on screen
is private, and the credits (track, hit, licenses, Content ID note) sit next to the film.
