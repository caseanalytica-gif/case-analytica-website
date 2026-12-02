---
name: video-strategy-review
description: Use when the user uploads trading videos and asks for skills, rules or ideas to use in daily trading decisions.
---

# Video strategy review

1. For each video: ffprobe the length; extract one frame every 3 seconds
   (ffmpeg fps=1/3, scale 240) and tile them into 7x2 contact sheets; read
   every sheet. Note the on-screen formulas, code, charts and captions.
   Say plainly when the method is only spoken (no audio transcription).
2. Turn each video into a testable rule, or say it is a tool or concept
   with nothing to test.
3. Test each rule on the data in this folder (S&P futures and S&P hourly
   2 years, VIX, VIX1D, xsp-atm-model history paths), measured on what the
   user trades: same-day XSP options (ask $1 or less, +100% exit) and the
   VIX model's weekly rules. Compare with the normal rate, check both
   halves, count every variant tried, and give the average move, not only
   the hit rate.
4. Report one table: video, what it teaches, what was tested, result.
   Then what to do daily. "No edge" is an acceptable answer.
5. Propose the memory lines and any skill; save only what the user approves.
   No em dashes, no exclamation points.
