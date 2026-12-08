# video-styles

A shelf of finished films we liked, and the notes on how to get that look again.

This is not a working repo. Nothing here is in progress. A film lands here only after it
shipped and we said "that one is good, keep it." Each film gets one folder with the final cut
and everything an agent or a person needs to make another film with the same flavor: the
idea, the style rules, the music choice, the edit rhythm, the prompts or skills that worked,
and the mistakes we stopped making along the way.

## Films

| Folder | Film | Length | Flavor |
| --- | --- | --- | --- |
| [`graft/`](graft/) | Graft launch video | 44.6 s | Calm motion graphics: packets moving through the system, then how it compiles in 4 steps from a real artifact; intro slide + titled graphic per idea, no subtitles, play-once |
| [`physical-ai/`](physical-ai/) | Physical AI at Exowatt launch film | 55 s | Graphics-first beat-cut hype film: the site's look as type cards, footage only in windows, every number explained |
| [`jane/`](jane/) | Jane: muscle memory for robots, pitch film | ~58 s | Pitch film for a research product, sim footage + calm type |
| [`ems-mobile/`](ems-mobile/) | EMS mobile app trailer | 30 s | App Store / WWDC-style device trailer, beat-cut to music |
| [`ocl-trailer/`](ocl-trailer/) | Orb Cut Lite release trailer | 37.5 s | Feature showcase: a title slide per feature, then the real, flat, whole editor doing it on the beat |
| [`omegastar/`](omegastar/) | OmegaStar intro film | 34 s | Platform explainer with animated product cards: short slides, drawn cards in depth (same field across apps, mismatches marked, a calm merge into one record), one bolt traced end to end, one brief real shot on devices; its NOTES list everything that was hated |

## Using it as a reference

Before making a new video, read the one or two entries closest to the job, plus every
`NOTES.md` (short, and full of rules that apply to all films). Take the principles:
structure, rhythm, word budgets, restraint, how numbers are shown, what got rejected and
why. Do not reuse a film's shots, cards, copy, track or end card. A new film should look
made for its own subject. phi agents get this as the `video-styles` skill
(`hub_install farce/video-styles`).

## How it works

1. **Only final cuts.** A film is added after it shipped and Felipe called it a keeper. No
   drafts, no rounds, no "v3 almost there." If a later cut replaces it, the folder is updated
   to the new final and the old one goes.
2. **One folder per film.** Name it after the film in kebab-case (`graft`, `ems-mobile`).
   Everything for that film lives in its folder. Never edit another film's folder.
3. **Show the result, not the process.** Keep what someone needs to reproduce the flavor.
   Drop the render logs, the scratch plates, the 14 rejected music tracks and the review
   threads. The mistakes are worth one line each in `NOTES.md`, not a diary.
4. **Copy `TEMPLATE/`** to start a folder. Each folder has:
   - `README.md` — what the film is, a link or embed of the final cut, the stills, and the
     one-paragraph "why it works."
   - `STYLE.md` — the recipe: structure (beats and seconds), type, color, motion, music,
     edit rhythm, footage rules, word budget. Concrete enough to hand to an agent.
   - `NOTES.md` — what we learned getting there: Felipe's feedback that changed the film,
     the rules it produced, and the traps.
   - Optional: `skills/` (agent skill files or prompts that worked), `stills/` (PNG/JPG
     frames), `src/` (small source: shot specs, three.js scenes, OCL cut JSON, scripts),
     `final.mp4`.
5. **Keep it small.** `final.mp4` is the Slack-size copy (720p or 1080p, under ~25 MB).
   Bigger masters go on a GitHub Release of this repo and get linked from the folder README.
   No raw footage dumps, no `node_modules`, no renders of every shot.
6. **Public repo, so scrub.** No keys, tokens, passwords, internal URLs that need a login,
   Slack/Drive IDs, customer or site data, people's personal info, or unreleased product
   numbers. Describe the tool ("assembled in Orb Cut Lite") rather than pasting its private
   endpoints.
7. **Ship it straight to `main`.** Touch only your folder (plus your row in the table above),
   `git pull --rebase`, commit, push. No PR needed for a new entry.

## House rules every film here follows

These came out of the films below and apply to new ones too:

- Every video is assembled, edited and exported in **Orb Cut Lite** (OCL). Raw plates can
  come from anywhere (three.js, Blender, a simulator, a screen capture); the cut is OCL.
- Launch films are **motion graphics, not text**: a handful of short type moments, no
  terminals, no walls of words. Numbers only where a graphic gives them meaning.
- Footage has to match the claim on screen. If the words say "optics," the shot is optics.
- No orange accent borders, bars or stripes. Brand orange is for the logo mark only.
- No KPI / stat cards.
- American English.
