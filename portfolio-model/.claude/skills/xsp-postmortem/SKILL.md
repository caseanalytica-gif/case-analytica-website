---
name: xsp-postmortem
description: Use when the user says recent XSP picks or recommendations were wrong, or asks for blind spots in the XSP model's calls.
---

# XSP post-mortem

1. Export the quote log: ArtifactData "list" on
   https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo, collection "quotes",
   out_dir a new scratchpad folder. Read the days in question: verdicts,
   under1_call/put, their _result fields, atm results, gamma.
2. Separate the two kinds of miss: a NO UPSIDE that skipped a winner, and
   an UPSIDE (or bull put) that lost. Only the second is a bad pick.
3. Score predicted vs real over the whole log, per side: doubling rate,
   model edge vs real exit, UPSIDE results (calibration.py prints this).
4. Rescore the missed days with explicit inputs (XSP from the options,
   VIX1D, VIX prev, morning direction, hours left) using m.history,
   m.bucket, m.scaled and m.scan_under. Never use --chain for a past day:
   it pulls today's live data.
5. Check the news for those days with one web search (Fed, CPI, jobs,
   earnings, shocks).
6. Test any candidate cause on long data (SPY daily since 2001) to the
   xsp-rule-test standard before calling it a blind spot; say when a
   fix would have made the result worse (12/15: bigger moves alone
   flagged calls that lost).
7. Report: the honest verdict first, the log table, a numbered list of
   blind spots with evidence, then fixes split into free (build now) and
   paid. Email nothing. Show memory edits as exact text; save on approval.
