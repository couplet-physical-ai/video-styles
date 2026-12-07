---
name: graft-flavor-launch-film
description: Make a ~30 s developer-tool launch film in the Graft flavor. Motion graphics carry the pitch (packets moving through a small system), with at most 25 words, numbers drawn to scale, a 139 BPM trap track with a drop on the reveal, paper/graphite cards and one live color. The plates are rendered with skia-python; the cut is assembled and exported in Orb Cut Lite.
---

# Graft-flavor launch film

Use for a launch video of a tool whose value is a mechanism: something gets faster, cheaper or skipped.

1. **Find the one mechanism.** Write it as a system of 2-4 nodes and the packets that flow between them
   (agent → tool → big model). The before/after of that flow is the film. Pick at most 3 exact, sourced numbers,
   and only ones a graphic can show to scale (a bar, a grid of cells, real-time timing).
2. **Card list on the beat grid.** 139 BPM, beat = 25.9 frames at 60 fps; the music starts at its beat 8 so the
   drop lands on film beat 20. Use: hook (the pain, in grey) 10 beats, build 10 beats into a white flash, the drop
   reveal with the live system 14 beats, 1-2 proof cards of 14-16 beats, and an end card of 9 beats.
3. **Budgets.** ≤ 25 words before the end card, ≤ 6 per moment, no terminals, no paragraphs, no KPI cards.
   A number lives inside its graphic. Labels are boxed mono uppercase on elbow connectors.
4. **Look.** Copy `STYLE.md` → Look exactly: alternate paper and graphite cards, Inter 500 + a mono face, one
   live color only for the good path, grey for the slow/expensive path. Diagrams fill ~80% of the width; packets
   are 40-44 px with short trails; nothing under 26 px.
5. **Motion = data.** Every packet is a question at an honest ratio and an honest speed (real-time milliseconds
   vs seconds). Something changes every half beat on the drop card. Cards enter mid-motion and leave with a
   5-frame slide. Ambient: digit field on night cards, scanning hairline on paper, a 2-4.5% push.
6. **Render** with the skia renderer in `src/` (one plate per card, exact frame counts), make a storyboard strip,
   critique it against the budgets, and fix before assembly.
7. **Assemble and export in Orb Cut Lite only** (plates back to back on V1, music on A1 at −16 LUFS, music-only
   fade-out). Slack/X copies are transcodes of that export.
