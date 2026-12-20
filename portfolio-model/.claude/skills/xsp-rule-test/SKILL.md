---
name: xsp-rule-test
description: Use when the user asks to test a trading rule, exit, stop, entry time or signal on same-day XSP options or the S&P 500, or asks whether an idea makes sense with evidence.
---

# XSP rule test

1. Read portfolio-model/CLAUDE.md first; do not re-test what it lists as
   tested unless there is new data.
2. Data: SPY for anything at the open (the ^GSPC 9:30 print is stale and
   fakes continuation); ^GSPC hourly (2 years) or 5-minute (60 days) for
   paths; daily since 2001 when the condition is rare intraday.
3. Option prices: VIX1D x sqrt(hours / 3456), then repeat at the real-quote
   levels (open 17-37% richer, mid-morning 15-25%), with $0.02 and $0.15
   slippage and $1.30 fees. Report both orders when a stop and target fall
   in the same bar.
4. Standard: one trade per signal, both halves, every variant counted, the
   best setting picked on the first half and judged on the second, average
   result as well as win rate, and how much the top 10 days contribute.
5. Report: one-line verdict first, then the table, then what it means for
   the user's trades (under-$1 options at +100%, the $1 bull put, the
   weekly rules). "No edge" is a valid answer.
6. Propose the memory note as exact text; save only on approval. Email
   nothing unless it produces a trade suggestion. No em dashes, no
   exclamation points.
- For an exit, entry or stop rule, also report monthly P&L: best, worst and
  median month from resampled months and real rolling 12-month windows, with
  the monthly stops applied. Judge it by whether the bad months shrink, not
  by the average alone.
