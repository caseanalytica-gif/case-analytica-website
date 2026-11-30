---
name: xsp-quote-check
description: Use when the user pastes or screenshots live XSP option quotes (a same-day call, put, or put spread) and asks whether the price makes sense.
---

# XSP quote check

## Read the quotes
1. Take bid and ask for the strikes shown. The index price on the broker
   screen lags: get the real level from put-call parity, strike + call mid
   - put mid, median of the 5 strikes nearest the money.
2. Time left: from the screenshot time, or solve it from the ATM option's
   broker IV (calendar convention: hours / 8760). Half days close at 1 PM.

## Single call or put (xsp-atm-model)
3. In portfolio-model/xsp-atm-model, use atm_model.py functions: history(),
   bucket(hist, vix_prev, market_up_since_open), fair(z, S, K, sig) with
   sig = live VIX1D / 100 x sqrt(hours left / 1638). Live VIX1D from Yahoo
   1-minute data at the screenshot time.
4. For the named strike and its neighbours report ask, fair, edge %,
   chance of profit, break-even, and the verdict rule: UPSIDE only if fair
   is 10%+ above the ask plus $0.65.
5. Add the snapshot to the quote log (artifact
   https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo, collection "quotes",
   same fields as output/quote_log_row.json, source "user screenshot").

## Bull put spread (xsp_alert.py)
6. Read dashboard_data/xsp_alert.json for today (run xsp_alert.py if stale).
   If SKIP, say so first. Otherwise credit at the mid = short put mid minus
   long put mid, times 100; compare with min_credit for that width; answer
   "SELL at $X or better" or "SKIP: credit $X is below the $Y minimum".
   Spreads need spread approval in a cash account.

## Always
7. Lead with the verdict and the numbers. One snapshot is not an edge: say
   so. No em dashes, no exclamation points. Statistical pattern, not advice.
