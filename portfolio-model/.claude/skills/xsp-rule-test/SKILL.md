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
   the user's trades (single XSP options at a $0.50-1.00 ask, +200% target
   or hold to expiry, calls only on the paper bot; spreads dropped as they
   do not fill; the weekly VIX rules). "No edge" is a valid answer.
6. Propose the memory note as exact text; save only on approval. Email
   nothing unless it produces a trade suggestion. No em dashes, no
   exclamation points.
- For an exit, entry or stop rule, also report monthly P&L: best, worst and
  median month from resampled months and real rolling 12-month windows, with
  the monthly stops applied. Judge it by whether the bad months shrink, not
  by the average alone.

## Direction indicator ("would X help gauge direction daily")
1. Check CLAUDE.md first: point and figure, Elliott wave, Gann, Fibonacci,
   Ichimoku, slow stochastic, double top/bottom, volume profile, market profile, VIX below 20 and calendar
   effects are already tested (all failed); do not re-test without new data.
2. Code the indicator as a rule with no hand-picking: the reading known at
   10:00 (or the prior close), then whether the day closes up from there.
3. Data: SPY daily since 2001 (open-to-close, prior-close inputs only, no
   same-day VIX), and ES hourly with overnight from Webull get_futures_bars
   (no more than 180 days back for minute bars).
4. Compare with the always-up rate for the same days, both halves, eras
   since 2022, every variant counted with a Bonferroni cut, and the reach
   of 1 VIX1D in the signal's direction as well as the close.
5. A pass is a forward-test log entry, never a trade rule. Report the
   verdict first, the table, then the memory note as exact text.
