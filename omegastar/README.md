# OmegaStar: intro film

The 34-second intro film for OmegaStar, the platform Exowatt runs on: one record for every part, shared by every
app, one login, one app on every device. It was made for the whole company, mostly people who are not software
engineers, and it explains the platform with animated product cards instead of screenshots.

- **Final cut:** [`final.mp4`](final.mp4) (1080p60; a native 1440p60 master was rendered for delivery)
- **Length / format:** 34.0 s, master 1920x1080 at 60 fps, 16:9, -14 LUFS
- **Shipped:** 2026-12-08 (v5.4, after four rejected directions and two rounds of end-transition options)
- **Made with:** drawn product-style cards, a 2D chain diagram and type, all rendered frame by frame in Python
  (skia-python, [`src/`](src/)); one shot of real product captures inside drawn device frames; assembled, mixed and
  exported in Orb Cut Lite

![Title slide: Every team built its own app.](stills/01-slide-every-team.jpg)

| | |
| --- | --- |
| ![Four app cards arrive in depth, each with the same three fields](stills/02-cards-arrive.jpg) | ![Same field, different values: thin lines, a red ✕ where values differ](stills/03-same-field.jpg) |
| ![The cards merge into one OmegaStar record; every app points at it](stills/04-one-record.jpg) | ![A new app reuses the record: green lines, ticks, same values](stills/05-reuse.jpg) |
| ![One login: each team card lights its own pages](stills/06-one-login.jpg) | ![Follow one bolt: Zip, NetSuite, received, into a kit, into a P3 unit](stills/07-bolt-chain.jpg) |
| ![Trace it back: the unit opens to its kit and the exact bolt](stills/08-trace-to-bolt.jpg) | ![One app: Web, Windows, macOS, iPhone, a different real screen on each](stills/09-one-app.jpg) |
| ![The Operating System.](stills/10-operating-system.jpg) | ![In place, perating becomes mega and ystem. becomes tar: Omega Star](stills/11-omega-star.jpg) |
| ![Lockup: the mark and OmegaStar on the final kick](stills/12-lockup.jpg) | |

## Why it works

It says one thing a non-engineer can follow from the words alone: every team built its own app, so every app kept
its own copy of the same part, and the copies disagree. The proof is a picture, not a sentence: four light product
cards float in, the same field lights in each one, a thin line joins them, and a small red ✕ sits wherever the
values differ (Rev C against Rev B, a serial with a missing zero). Then the cards glide into one record, and every
later idea reuses that record: a new app fills its fields with green ticks, one login fans out to four teams, and one
bolt is followed from purchase to the power unit it ended up in, then traced back. Short white slides on near-black
carry the story (28 words in the whole film), the cards carry the meaning, and the camera never stops moving. The
end lands the pun the film was built around, quietly: "The Operating System." stays on one line, "The" fades, and
"perating" and "ystem." turn into "mega" and "tar" in place, so the O and the S that were always there become
OmegaStar on the track's final kick. It took eight cuts and four dead directions to get here; [`NOTES.md`](NOTES.md) lists every
one of them and what we will never do again because of it.
