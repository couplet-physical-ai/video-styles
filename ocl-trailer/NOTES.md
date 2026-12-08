# Notes: Orb Cut Lite release trailer

## Feedback that shaped the final cut

- v1 (42 s) was rejected: "way too much dolly, not enough showcase, too vague, not enough features, too zoomed in,
  too much robotics videos. More features, more titles, more slides. -5 runtime." It was macro punch-ins and slow
  3D dolly glides over UI fragments, an 8 s montage of mostly robotics films, and four vague type moments. → v2
  was rebuilt as a feature showcase: seven features, each a title slide then the flat whole editor doing it; the
  montage cut to 2 s of mostly non-robotics films; no dolly at all; 37.5 s.
- v2 had a grey subtitle line under every slide title. Felipe's standing rule is no subtitles in any video, so
  v2.1 removed all seven (57 words → 29) before it was sent; nothing else changed.
- Felipe on v2.1: "This is fantastic. This is perfect."

## Rules this film produced

- A feature trailer shows features: one title per feature, then the real product doing exactly that, whole and
  readable. Never a macro close-up or a camera move standing in for content.
- No subtitles, ever: a title alone, centred. If a feature needs a second line to make sense, the shot is wrong.
- Never fake a UI number. The export shot needed "N of M frames reused"; the server had the real count but the
  editor did not print it. That label was then shipped in the product (OCL 0.4.2), so the shot shows what the
  product shows. If a shot needs a label the product lacks, ship the feature.
- Speed claims only from honest like-for-like benchmarks. The agent-turn benchmark against re-rendering an
  HTML/React project came out a tie, so the film says "Only the change re-renders" (true, visible in the shot)
  and puts no speed number on screen.
- The montage is proof, not mood: films actually made in the tool, mostly not robotics, at most one robotics shot.
- Colour means something or it isn't there: agent violet only on "agents", orange only in the mark.

## Traps

- The editor draws ProRes 4444 alpha as black: composite type overlays onto their footage before upload.
- Remote toasts at capture speed left half-faded copies on every drag step: coalesce to one toast per person for
  the capture.
- The one-colour change flash tinted one person's clip with another's colour mid-drag: off for the capture.
- Real export progress is uneven: retime the captured progress frames so the wait fills exactly 2 beats.
- A 62 px grey second line read small on a phone; the fix turned out to be no second line at all.
- A "1 / 7" feature index added clutter at phone size; cut.
- Check every UI capture by OCR (emails, names, keys, addresses); tesseract reads avatars as "@", which is noise.
- Swap revised plates by changing only the clip's media in the cut document with `--base-version`; the incremental
  export then re-renders just those frames.
