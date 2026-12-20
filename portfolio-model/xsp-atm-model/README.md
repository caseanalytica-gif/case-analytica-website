# XSP ATM call and put check (10:00 and 11:00 ET)

A separate model from the VIX model. It has its own settings (`config.json`),
its own output (`output/`) and its own scheduled task. It does not read or
change the VIX model, its config or the dashboard. It sits inside
`portfolio-model/` only so it is not published on the website and can share
the Python setup.

## The method

From the "Option Price Cheat Code" video (on-screen formulas):

1. Expected move, one standard deviation: M = S x IV x sqrt(DTE / 365)
2. ATM straddle: C + P ~ 0.8 x M (also the break-even move)
3. ATM call: C ~ 0.4 x M
4. ATM put: P ~ 0.4 x M

For same-day XSP, days to expiry becomes hours left to the 4:00 PM close over
1,638 trading hours a year (6.5 x 252), and IV is live VIX1D. The model also
prices the nearest $1 strike with Black-Scholes and gives delta, gamma, vega
and time decay per hour.

Real quotes: the alert takes today's XSP expiry from Yahoo's option chain. The
index level is read from the options themselves (strike + call mid - put mid,
median of the 5 nearest strikes), because the index print lags the quotes.
The verdict is judged on the ask at the nearest strike. Yahoo's index data and
option quotes both run about 15 minutes behind, so they line up. If the chain
is unavailable (Yahoo rate-limits it), the run retries for up to 3 minutes,
then falls back to a VIX1D estimate and says so. Cboe's free delayed feed
blocks automated clients, so it is not a backup. If the quote is under 0.6x or over 1.8x the VIX1D
estimate, an UPSIDE becomes CHECK QUOTE.

VIX1D calibration (2026-11-30): VIX1D x sqrt(hours left / 1638) overstated the
real ATM straddle by about 45%. VIX1D x sqrt(hours left / 3456) matched it
($3.25 real vs $3.23 estimate at 11:20 and 11:14 ET). Two snapshots from one
day: refit from the quote log. The fair price does not depend on this, since
history and today use the same scale.

"Fair" price is what the option would have paid on average on past days like
today: the move to the close divided by the VIX1D-implied move, from two years
of hourly S&P 500 and VIX1D data (10:30 and 11:30 entries), in the same bucket
(VIX above or below 20, market up or down since the open), scaled to today.
The verdict is UPSIDE only if fair is at least 10% above the ask plus $0.65
fees.

## Under-$1 rule with a +200% target (user rule 2026-12-01, target raised 2026-12-20)

Every run scans strikes within 8 points of the money for calls and puts whose
ask is between $0.50 and $1.00 (config: min_entry, max_entry; calls $0.10 until
2026-12-20, when $0.20-$0.40 calls lost $285-468 a month at +100%; puts $0.50
since 2026-12-19, min_entry_put: cheap puts lost 10.6% a trade in
the backtest before skew, which makes them dearer still). For each one
it replays the past days in today's bucket hour by hour: the index path to
the close, scaled to today's implied move and time left, with the option
valued along the way at today's market volatility. If the option reaches
3x the ask (target_gain_pct 200; +100% until 2026-12-20) it is sold there;
otherwise it is held to the close. The result is the chance of reaching the
target and the average exit value.
UPSIDE when the average exit, after $1.30 round-trip fees, beats the ask by
10% or more. The alert's first line leads with this rule, then the ATM read.
Hourly bars are a rough path (a double inside an hour can be missed or
counted at the bar's end), and the quote log will show how often the 2x
target is really hit.

## Exit tests (2026-12-03)

Options priced at the calibrated VIX1D estimate, sold at a target or held to
the close, after $1.30 round-trip fees. Two years of hourly bars (693 days,
10:30 and 11:30 entries) and the last 60 days of 5-minute bars.
- A +50% or +75% target was worse than +100% in every row (calls and puts,
  at the money and 0.3%/0.5% out of the money, both halves). Keep +100%;
  +150% was about the same or slightly better.
- Exit target in dollars (2026-12-20; 694 mornings hourly, 58 days 5-minute,
  18 days 1-minute): +100% wins about 50% and breaks even (avg win $75 vs
  avg loss $73 on a $77 option). +200% wins 37-41% with avg win $130-155,
  +$3 calls / +$8 puts a trade hourly, positive in both halves for both
  sides and with asks 15% richer. Target raised to +200%. Logged results
  keep hit_2x and add hit_target (the target each snapshot was scored with).
- A touch is not a fill (2026-12-18): the +100% exit counts only when the
  option trades `fill_margin` ($0.02, config.json) past the target, in both
  the alert's double test and the logged-trade scoring. On 695 past mornings
  that cut calls from -3.5% to -6.0% a trade and puts from -0.7% to -1.2%.
- 5-minute and hourly bars gave nearly the same +100% hit rate on the same
  entries (49% vs 47%), so the hourly replay is not badly biased.
- Holding out-of-the-money puts to the close shows big average gains (+51%
  to +113%) that come from a few crash days; the median is a total loss.
- The live level now comes from the S&P 500 / 10 (about 1 minute old;
  Yahoo's XSP and VIX1D run 15 minutes behind), and every logged snapshot is
  scored minute by minute (`--fill`): 2x hit, best gain, exit result.

## Gamma exposure (2026-12-04)

Past open interest by strike is not free, so the video's rule (price is
pulled to the biggest call strike above it when calls outweigh puts 3 to 1)
was tested through round SPX strikes, where open interest clusters:
2 years hourly (721 days, from 10:30) and 60 days 5-minute (58 days).
- Round 25/50 levels were reached no more often than other levels the same
  distance away (for example 4-15 points above: 68-75% vs 72%; 15-40 above:
  35-37% vs 35%). One cell reached p 0.01 (round 50 below, 4-15 points) out
  of 16 tests, and it did not repeat in the 5-minute data.
- No close pinning: the close sat 6.29 points from the nearest 25 strike on
  average (6.25 with no pin), within 2.5 points 19% of days (20% with no pin).
- Each run now logs the real reading when Yahoo's chain answers: calls/puts
  open interest near the money and the biggest call strike above price;
  `--fill` records whether that strike was reached.

## Test results

- Real moves to the close averaged about 80% of the VIX1D-implied move (on the
  1638 scale).
- Walk-forward, July 2024 to November 2026, 2,372 entries, buying the ATM
  option at an estimated market price and holding to the close. Past XSP
  quotes are not free, so the market price had to be estimated from VIX1D,
  and the answer depends entirely on that scale:
  - 1638 hours: calls -29%, puts -22%, never UPSIDE (prices too high: wrong)
  - 3456 hours (calibrated): calls +4% (won 36%), puts +13% (won 33%)
  - 8760 hours: calls +65%, puts +80% (prices too low: not plausible)
  So there is no reliable backtest yet. The quote log decides it.
- First real snapshot (2026-11-30, 11:20 ET, user screenshot): 735 call ask
  $1.40 vs fair $1.77 (UPSIDE), 735 put ask $1.85 vs fair $1.73.
- Half days (1:00 PM close) are listed in config.json under early_close_hour.

## Regime and shadow lines (2026-12-16)

Two context lines, never signals on their own:

- REGIME (fix A): on days after VIX closed 20-30 with SPY below its 200-day
  average, SPY's open-to-close moves since 2001 ran 1.23x what VIX implied
  (964 days, both halves), with big down days 10.2% and big up days 8.4%.
  The alert reruns the under-$1 scan at that larger size and prints it. It
  never flags a trade on it: on 12/15 the larger size alone would have
  flagged calls that lost. The 1.23 factor comes from the 25-year daily
  study (fix C), since hourly history only covers two years.
- Log-calibrated shadow edge (fix B): `calibration.py` fits real exit value
  over model exit value for the under-$1 call and put from the quote log and
  writes `output/log_calibration.json`; the 4:17 PM task stores it in the
  quote log (collection "calibration", doc "shadow") and the 10:02/11:02 task
  copies it back before running. First fit (13 snapshots each, 7 days, a
  falling market): calls 0.95x, puts 1.64x. It may become a signal only
  after 30+ snapshots that include up and down weeks, and only with the
  user's approval.

Direction research (2026-12-16) found no daily direction signal in free data;
see portfolio-model/CLAUDE.md. Screenshot scoring also runs a news check
(fix D) and takes gamma from the full chain in the scheduled log (fix E).

## Quote log

https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo, collection "quotes". Each
run writes output/quote_log_row.json there (bid, ask, fair, the strikes
around it, VIX1D), and the next run fills in the XSP close
(`atm_model.py --close YYYY-MM-DD`). The page shows fair against the ask and,
once closes are in, the result of buying at the ask.

## Running it

    ../venv/bin/python atm_model.py             # live, at 10:00 or 11:00 ET
    ../venv/bin/python atm_model.py --backtest  # walk-forward test

Scheduled task "XSP ATM call and put check" runs it at 10:02 and 11:02 ET on
weekdays and sends the result by phone and email.

## Real-time quotes and morning richness (2026-12-20)

- `webull_chain.py plan DATE LEVEL` lists today's symbols; fetch them with the
  Webull connector's get_option_snapshot, then `webull_chain.py build OUT.csv
  FILES` and run `atm_model.py --quotes OUT.csv`. Quotes are then real-time
  (no 15-minute lag) and include open interest. Yahoo stays the fallback.
- `richness_by_time` (config): real same-day option prices vs the VIX1D
  estimate by clock hour, from the Webull archive (1.53x at 9:45, 1.07x at
  11:00, 0.85-0.95x in the afternoon). The under-$1 replay values the option
  later in the day at that hour's richness, so the morning premium bleeds out
  as it does in real prices.
- `upside_caution` (config): UPSIDE lines carry a note that the flag is
  unproven (its 8 log picks Dec 1-18 averaged a loss). Remove it once 30+
  live UPSIDE picks show a positive average.
