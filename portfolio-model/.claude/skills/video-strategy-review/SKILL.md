---
name: video-strategy-review
description: Use when the user uploads trading videos and asks for skills, rules or ideas to use in daily trading decisions, or asks whether videos were already analyzed.
---

# Video strategy review

0. Find the videos: list /root/.claude/uploads/*/ for .mp4 and .mov
   files, then mcp__claude-code-remote__list_computer_folders. If neither
   has them, ask the user to attach them in chat with @ (about five at a
   time). If deleting reviewed videos is refused, delete the frames and
   say the uploads could not be removed.
1. Check for repeats first, by content, not name: md5sum every file in
   the uploads folder and treat any upload whose md5 matches an earlier
   upload as already reviewed (on 2026-12-18, 7 of 8 uploads were exact
   copies under new names). For files with no md5 match, compare the
   topic with the review notes in portfolio-model/CLAUDE.md. Name each
   repeat and the set it came from in the reply; do not re-read it.
2. For each new video: extract one frame every 3 seconds (ffmpeg fps=1/3,
   scale 240), tile into 7x2 contact sheets, read every sheet. Note the
   on-screen formulas, code, charts and captions. Say plainly when the
   method is only spoken (no audio transcription).
3. Turn each video into a testable rule, or say it is a tool or concept
   with nothing to test.
4. Test each rule on what the user trades (same-day XSP single options: ask
   $0.50-1.00, sell at +200% or hold to expiry, real prices from the
   Webull archive and quote log where possible; and the VIX model's
   weekly rules) to the full
   standard: one trade per signal (no overlapping days), compare with the
   normal rate, both halves, rules picked using only earlier data, overlap
   with existing rules, every variant counted, average move as well as
   hit rate.
5. Report one table: video, analyzed before?, what it teaches, what was
   tested, result. Then whether it changes the model, with the evidence.
   "No change" is an acceptable answer.
6. Delete the frames. Uploaded videos are read-only and cannot be
   deleted; say so in one line and move on. Show the exact memory lines
   before saving; save only what the user approves. No em dashes, no
   exclamation points.
