---
name: xsp-quote-check
description: Use when the user pastes or screenshots live XSP option quotes or a VIX1D reading (a same-day call, put, or put spread) and asks whether to trade.
---

# XSP quote check

## Read the screenshot
1. Type the 0DTE chain into a CSV in the scratchpad (strike,bid_c,ask_c,
   bid_p,ask_p), strikes about 8 below to 8 above the money. Note the
   screen clock: it sets the hours left (half days close at 1 PM).
2. Skip strikes with wide or crossed quotes (spread over about 10% of the
   ask, or puts and calls out of line); they are common in the first
   minutes after the open.
3. The XSP on the broker screen can be stale (yesterday's close before
   the open, or an off header). Use the level from the options:
   forward_from_chain (strike + call mid - put mid, median of 5). Say so
   when they differ.

## Score it
4. Run `../venv/bin/python atm_model.py --chain <csv> HH:MM` in
   portfolio-model/xsp-atm-model. Before about 9:45 Yahoo has no intraday
   data: then use the VIX1D the user shows (TradingView) by scoring in
   Python with m.scan_under and m.fair and sig = VIX1D/100 x
   sqrt(hours/1638); run both buckets (market up and down since open) and,
   if VIX1D is unknown, a range (14, 16, 18) and say which level flips it.
5. Report: XSP level, option-implied move vs the calibrated VIX1D move
   (VIX1D x sqrt(hours/3456)), then a table of every ask $0.10-$1.00:
   sell price (2x), chance of doubling, edge after $1.30 fees, verdict
   (UPSIDE at 10%+). Name the most likely to double and the best edge.
   Then the ATM fair and per-point move.
6. Apply all skills: skew (calls are the cheap side), size about 3% of the
   account, sell at +100%, no tight stop, adjust "pay at most" by the
   per-point move for where XSP is now, today's 9:20 spread check and the
   weekly Difference so far. On Fridays give the VIX close that would
   trigger the weekly rules: SPY/SSO at VIX <= Monday open - 5, SVOL at
   VIX >= 20 with the Difference negative, nothing in between; size any
   SPY/SSO/SVOL trade as one position.
7. Add the snapshot to the quote log (artifact
   https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo, collection "quotes",
   doc id YYYY-MM-DD_HHMM, source "user screenshot").
8. A one-line follow-up ("xsp is at 740.06") gets a one-paragraph answer:
   shift fair by the per-point move, say whether the verdict changes.

## Rescoring ("run the test again", "check again")
8b. With a new screenshot, rescore it (steps 1-7). Without one, run
   `../venv/bin/python atm_model.py` live, but if the user's last
   screenshot is newer than Yahoo's data (Yahoo option quotes are about 15
   minutes old), trust the screenshot and say how old each source is. A
   near-UPSIDE from Yahoo in a moving market is not a signal until real
   quotes confirm it.
8c. End every verdict with the flip point for the best option: the ask,
   the VIX1D, or the XSP move that would lift its edge to +10%, so the
   user knows what to send next.

## Bull put spread (xsp_alert.py)
9. Read dashboard_data/xsp_alert.json for today (run xsp_alert.py if
   stale). If SKIP, say so first. Otherwise credit at the mid vs
   min_credit; "SELL at $X or better" or "SKIP". Needs spread approval.
9b. The user's main trade is the $1-wide bull put at a $40-50 credit.
   From a chain screenshot, give each $1 spread's mid credit (short put
   mid minus long put mid) for the strikes at, 1 and 2 below XSP, the
   "accept at least" from the 9:20 alert, and a verdict. The natural price
   (bid minus ask) is usually $5-10 worse: say to work a limit at the mid.
9c. If the screenshot shows open interest, compute the gamma reading:
   calls/puts OI within 15 points of XSP and the biggest call strike above
   price; log it under "gamma" in the quote log (logged, not a rule).

## Reviewing a trade the user made
10. Read entry, exit and times from the chart. Find what that day's
   scheduled alert said. Price fair at the live XSP level at entry, judge
   on the user's exit, and add the snapshot to the quote log.

## Trade suggestion email
10b. The user sends real-time screenshots at about 9:45 and 10:00 AM ET.
   Score each at once. Email only when a trade qualifies (an under-$1
   option at UPSIDE, a $1 bull put at or above its "accept at least"
   credit, or a weekly rule firing), to ijafri308@gmail.com and
   caseanalytica@gmail.com, subject "XSP trade: <option> <date> <time>".
   Body: the option or spread, the price limit, the exit (+100% sell
   price or hold), the size (about 3% of the account for an option buy,
   one spread per $100 for the bull put), the trend caution if it
   applies, and "Statistical pattern, not investment advice." No email
   for no-trade results. If the send fails, say so in chat.

## Always
11. Lead with the verdict and the numbers. One snapshot is not an edge.
   "No trade" is a valid answer. No em dashes, no exclamation points.
