# Portfolio model: VIX Risk Model

This folder holds the VIX-centred portfolio and risk model, its weekly trade
alert and the data behind the online dashboard. Read this file before changing
anything here.

## Where things live

- `main.py`: entry point. `config.json`: settings and alert rules.
  `README.md` explains the method in full.
- `portfolio_model_output.xlsx`: the Excel workbook.
- `dashboard_data/vix_model_data.json`: the one data file the online dashboard reads.
- `dashboard_data/alert.txt`: the latest alert text.
- Online dashboard: https://claude.ai/artifact/GF3qDARTNu88NeCm8aAPxk
  Every dataset on it is a file source pointing at one uploaded copy of
  `vix_model_data.json`; the page (`files/index.html`) is not touched by refreshes.
- This folder lives on branch `claude/trusting-curie-8rxokh`. That branch is the
  copy the scheduled tasks run. The repo's `main` branch deploys the
  caseanalytica.com website: never push model work to `main`.
- The user's original workbooks (`Copy_of_VIX_Algo.xlsx`, `algo_with_chart.xlsx`)
  are kept outside the repo. Their hand-entered values do not match the dates
  they carry; do not treat them as data.
- The workbooks compute Spread Total two ways (sum in algo_with_chart, sum / 6
  in Copy_of_VIX_Algo); the model follows algo_with_chart. Only the Difference
  row drives trades: Spread Total and Average did not predict next week's VIX
  or SPY.
- Dashboard page: every drawing goes through the `draw()` wrapper, which clears
  the loading shimmer (`dash-skeleton`). Keep it in any page edit; without it
  the tables stay blank.
- The Mac folder "Portfolio model ai" sits in iCloud (under ~/Library), which
  cloud sessions cannot attach. Send Mac updates as a zip of that folder.
- `xsp-atm-model/`: a separate model, not part of the VIX model. Own script
  (`atm_model.py`), settings, output and README. Do not merge it into
  main.py, config.json or the dashboard. Quote log (real quotes and
  closes): https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo

## Weekly dashboard update: every Friday

The dashboard is updated twice every Friday by scheduled tasks, so it always ends
the week on the correct, official closing numbers:

1. **3:07 PM ET, "VIX Difference Friday alert"** (`trig_01PvLcwztJwLPk72Pw9dXFHU`):
   runs the model on live prices, refreshes the dashboard, and sends the trade
   alert by phone and email. Numbers are preliminary: VIX is the 3:07 PM price,
   not the close. Keep this time; it lets the user trade before the close.
2. **4:47 PM ET, "VIX dashboard Friday final-close refresh"**
   (`trig_01FKwGtYteGAK4p9Lzb5dgzX`): reruns the model after the close and
   replaces the dashboard data with the official Friday closes. Reports the final
   Difference and says plainly if the final close changed which alerts fired.
3. **3:37 PM ET weekdays, "VIX daily alert (QQQ / GLD)"**
   (`trig_01Ry8NEzqzshedkS81C8zQse`): runs `daily_alert.py` (rules in
   config.json under "daily"). VIX close minus open +3 or more: buy QQQ at
   the close, sell next close. -3 or less: buy GLD at the close, sell 5
   trading days later. Also sends HOLD and SELL reminders. Does not touch the dashboard.
4. **9:20 AM ET weekdays, "XSP morning spread check"**
   (`trig_015RRSJ8Lp6zhjKpgp9vBFUB`): runs `xsp_alert.py` (settings in
   config.json under "xsp"). Same-day XSP bull put spread at 50 delta (short
   strike at the open), $2 or $3 wide, sold 9:35 to 9:40, held to the close.
   SKIP when VIX closed 30+, SPY premarket is 0.5%+ below the prior close,
   VIX fell 3+ points the day before, or it is a monthly options expiry
   Friday (added 2026-12-19). Otherwise gives the minimum credit
   (break-even plus $1.30 fees plus $5). Does not touch the dashboard.
   Spreads do not get filled for the user (2026-12-19): single option
   buys are the main trade. The spread check still runs for reference.
   Earlier main trade (2026-12-10): a $1-wide bull put at a $40-50
   credit, max loss the rest of $100. The alert names the strike furthest
   below XSP whose VIX1D fair credit reaches max(break-even + $1.30 + $4,
   $40) (config xsp.one_wide). Since 2010, non-SKIP days: ATM kept 55%,
   profitable 61%; 1 below kept 67%, profitable 70%, avg +$12; 3-4 below
   is the most profitable per trade (+$15, 83-87%) but pays only $28-33.
   VIX 20-30 thins every edge to about +$7-8. Fill at the mid, never the
   natural (natural credits ran $5-10 under break-even on 12/10).
5. **10:02 and 11:02 AM ET weekdays, "XSP ATM call and put check"**
   (`trig_011vJ5YFuNxqx52d7vT6h5Ee`): runs `xsp-atm-model/atm_model.py`.
   Prices the same-day ATM XSP call and put from real Yahoo quotes (index
   level taken from the options by put-call parity), with greeks, against
   a fair price from two years of moves to the close. UPSIDE only if fair
   is 10%+ above the ask plus $0.65. Leads with the user's rule (2026-12-01):
   only calls or puts with an ask of $1.00 or less (and $0.50 or more
   since 2026-12-20; puts since 2026-12-19, calls were $0.10),
   sold at the target (+100% until 2026-12-20, +200% since) or held to
   the close; replays about 170 similar past days
   hour by hour and flags UPSIDE when the average exit beats the ask by 10%
   after $1.30 round-trip fees. Prices are about 15 minutes old, so each
   line says how fair moves per XSP point. Retries the Yahoo chain for 3
   minutes (Cboe blocks automated clients). Writes each snapshot to the
   quote log and fills in earlier closes. Does not touch the dashboard.
   Since 2026-12-16 the alert also prints a REGIME line (VIX 20-30 with SPY
   below its 200-day: under-$1 scan at 1.23x moves) and a log-calibrated
   shadow edge (calibration.py fit, stored in the quote log collection
   "calibration", doc "shadow", by task 7 and loaded by task 5). Both are
   context only: never flag or email a trade from them. First fit
   (13 snapshots, 7 down-market days): calls 0.95x, puts 1.64x.
   Since 2026-12-20 it pulls the real-time chain from Webull first
   (webull_chain.py plan/build, then atm_model.py --quotes FILE) and
   falls back to Yahoo; the last line names the source. Fair now scales
   by time of day (config richness_by_time) and UPSIDE lines carry an
   unproven caution (config upside_caution).
6. **9:47 AM, 12:47 PM, 2:47 PM ET weekdays, "XSP chain log (fixed
   times)"** (`trig_01UtNCfhS69YirSZk3c9Bgmi`): runs atm_model.py
   --source "scheduled log" and writes the real chain to the quote log.
   No alert, no email. Removes screenshot selection bias.
7. **4:17 PM ET weekdays, "XSP nightly calibration report"**
   (`trig_019TWkdcEiyRxDicgyvyUKMb`): fills the day's snapshot results,
   scores forecasts (Brier vs base rate) with calibration.py. Email and
   push off at the user's request (2026-12-11); read the report on ask. The 10:02/11:02 task (5) now also adds an "Events today:" line
   from a news and calendar search. First reading 2026-12-11 (20
   snapshots): under-$1 calls doubled 35% vs 46% predicted, puts 53% vs
   34%; real ATM straddle 1.12x the VIX1D estimate.
8. **3:27 PM ET weekdays, "XSP chain log 3:27 PM (late-day reversal
   check)"** (`trig_011u8JwgSzgA4csibJFU2EtA`, added 2026-12-16): same as
   task 6 with source "scheduled log 1527". No alert, no email. Builds real
   late-day option prices to recheck the late-day reversal.

- Rate-limited days log little: on 2026-12-16 only 1 of 6 scheduled
  snapshots (12:48) reached the quote log; the 11:03 run priced from
  VIX1D estimates because Yahoo's chain was rate-limited. A run that
  shows estimates is not a real-quote snapshot; the user's screenshots
  are the fallback.

The two Friday runs use `main.py --refresh`, upload the new `vix_model_data.json` to the
dashboard, repoint every dataset at it in one batch, and delete the old file.

The daily section (datasets daily_now, daily_orders, daily_rules, daily_log,
daily_held, Alerts tab) reads daily_alert.json, uploaded by the 3:37 PM weekday
run, which repoints only those five datasets. main.py also folds the same tables into
vix_model_data.json, so the Friday runs repoint all datasets to one file.

If a Friday run fails or a refresh is done by hand, do the same steps: run
`main.py --refresh`, check `alert_now[0].week` is this Friday, then upload and
repoint as above. A Friday market holiday means the week ends Thursday; the
model handles that from the data.

Deleting the old data file is a permanent delete: in Auto mode it can be
refused. That is harmless (the old file is unused); the user can approve it
in another mode.

## The alert rules (`config.json`, `alerts.rules`)

The signal is the weekly Difference: VIX Friday close minus VIX Monday open, in
points. Every trade is entered at the Friday close and exited at the next
Friday close. The user is long-only (buy only) and has decided against
Monday-open entries: do not reintroduce them.

| Difference | Rule | Status |
|---|---|---|
| +5 or more | Buy SCO (-2x daily crude). Take profit at +5% from entry, else sell next Friday close. Optional -8% stop. | trade |
| +5 or more | Buy XLU (utilities). Hold the week. Since 2010 won 68% (normal week 56%), avg +0.87%. Optional take profit +2.5% (won 70%, avg +0.74%). | trade |
| -5 or less | Buy SPY. Hold the week. Since 2010 won 67% (normal week 58%), avg +0.85%. Optional take profit +1% (won 78%, avg +0.72%). | trade |
| -5 or less | Buy SSO (2x S&P 500) in place of SPY, about half the size. Since 2010 won 67%, avg +1.70%, worst week -13.2%. Optional take profit +1% (won 83%, avg +1.25%). | trade |
| Negative, VIX close 20+ | Buy SVOL. Since 2021 won 71%, avg +1.11%, walk-forward 73%, worst week -6.1%. Size small, never on margin. | trade |
| +5 or more | Long GLD; short natural gas | watch |
| +5 or more | Oil lower next week | signal |
| +3 or more | VIX lower next week (risk read, not a trade) | signal |

- A rule fires on `min_difference` (at or above) or `max_difference` (at or below).
- A rule can also require `min_vix` (minimum VIX close) and carry its own `trigger_text`.
- Cash account only, no margin (user, 2026-11-07). Margin alerts are off
  (alerts.margin.enabled = false); the margin study still runs for the
  dashboard. Lower margin bars were tested: at 0.30%/week only QQQ on
  Difference -0.5 or less passed walk-forward, and that is mostly normal
  drift. Watch for cash-account settlement: reusing unsettled sale money
  for a trade that is sold before settlement is a good faith violation.
- Hold to +1% (added 2026-11-07, `hold_to_target` and `extend_cap_days`): a
  trade below its buy price at its planned exit is held until it closes 1%
  above the buy price, up to 63 trading days for QQQ, SPY, SSO and XLU and 21
  for SVOL and GLD. SCO is never held past plan. Since 2010, every losing QQQ,
  SPY, SSO and XLU trade reached +1% (medians: QQQ 7, SSO 11, SPY 14, XLU 23
  trading days; average dip while waiting 5-9%). SVOL: all recovered, one took
  235 days. GLD: half within a month, one took 9 years, two from Mar 2026 never
  did. SCO: 5 of 11 losers never recovered (fell 94-99% in 2020-2022). These
  results come from a mostly rising market; a long bear market would be worse.
  The daily alert sends HOLD and SELL reminders and fills the daily_held table.
- The alert's Orders block gives each trade's entry price, take-profit price and exit date (`take_profit` in each rule).
- Margin alert: only for a rule that clears 0.5% a week net and a 55% win rate,
  both in-sample and walk-forward. As of 2026-11-07 none qualify.
- Live record starts 2026-11-06 (first live alert: Difference +6.59; SCO bought
  at $18.77, take profit $19.71; XLU at $43.13; exit at the Nov 13 close).
  Earlier weeks are a backtest of rules chosen on the same data.
- First live XSP trade 2026-12-01: bought the 738 call at $1.78 at 10:03
  after the 10:03 alert (UPSIDE, fair $2.07 priced as of 9:48), sold at
  $2.15 about 10:48 (+20.8%, $37 a contract). At the live 737.6 level fair
  was about $1.57: the alert's prices were stale. The user trades with a
  take-profit, so judge trades on that exit, not the close.
- About 80% of -5 weeks come within 4 weeks of a +3 spike.
- Daily rules (since 2010): QQQ next day after a +3 VIX day won 64% of 117
  (normal 54%), avg +0.58%, walk-forward 64%, worst day -6.3%. GLD over 5 days
  after a -3 day won 63% of 86, avg +1.05%, walk-forward 66%. SVXY after +3 won
  69% of 70 (avg +0.87%) but was not chosen (crash risk). Daily moves of +1 or
  +2 have little or no edge.
- XSP 50-delta spreads (tested 2026-11-24, SPY open to close since 2010,
  scaled to XSP 713): the bull put was kept in full 54% of days; $2 break-even
  $72 overall, $75 at VIX 20-30, $88 at VIX 30+; both halves $68/$73. One
  contract a day at a $75 credit roughly breaks even, at $80 it lost in 3 of
  17 years. Bear calls have no edge (VIX1D-priced credit $86 vs $87 payout).
  Gap signals use SPY: the S&P 500 open print is partly stale. Spreads need
  spread approval; the user's cash account may not allow them.
- XSP ATM options (video "Option Price Cheat Code", 2026-11-26 to 11-30):
  M = S x IV x sqrt(time), ATM call or put ~0.4 x M, straddle ~0.8 x M.
  Use live VIX1D (that day's implied vol), never VIX or prior-close VIX1D.
  VIX1D x sqrt(hours left / 3456) matched the real straddle; the 1638
  scale overstated it by 45% (calibrated on one day, refit from the log).
  The backtest priced past options from VIX1D, so its answer depends on
  that scale (calls -29% to +65%): no reliable result until the quote log
  has real prices with closes. Yahoo index prints lag the option quotes;
  take the level from put-call parity.
- 4-hour candles (ES futures, Jul 2024 to Nov 2026, 589 days): the 6-10 AM
  candle predicted the 10 AM-2 PM candle's direction 53% of the time
  (p 0.10), no better than drift. Not a signal.
- 4-hour direction research (ES futures, Jul 2024 to Nov 2026, 579 days,
  102 variants, about chance-level hits): trend, breakouts, streaks, RSI,
  candle shapes and the 6 AM candle do not predict the 10 AM-2 PM candle or
  the close. Strong overnight rises (0.5%+) raise the up rate to 63-67% but
  the average move stays near zero. VIX 20+ is the only consistent lean:
  up from 10 AM about 60% of days in both halves, avg +0.1% (already used
  by the XSP ATM model's history buckets). Not a signal; do not re-test
  without longer data.
- Trading videos reviewed 2026-12-02 (stop loss, Kalman filter, vanna,
  Markowitz strategy mix, linear regression). Stop-loss on same-day XSP
  options (sell at +100%, 1,386 past mornings): stops at -30/-50/-64%
  never added return (0 to -8 points depending on intrabar order); they
  only cap the worst loss. Use position size, not stops, for risk. Kalman
  trend at 10 AM: no edge (12 variants). Vanna proxy (VIX1D down and S&P up
  in the first hour): up 62% of 127 days (p 0.05) but avg +0.05%, watch
  only; real vanna needs paid dealer data. Add a strategy only if its
  Sharpe > correlation x current Sharpe.
- Trading videos reviewed 2026-12-02, set 2 (mean reversion, vol
  targeting, Ito's lemma, volatility smile, put-call parity). VIX is
  mean-reverting (half-life 18 days, DF t -9.2); SPY is not.
  SPY 20-day z-score rule tested 2026-12-03 and not adopted: as one trade
  per signal (since 2010) z <= -2 won 62% of 92 vs 61% normal, avg +0.65%
  vs +0.28% (p 0.24); walk-forward +0.49%, 61%. Fridays-only z <= -1.5:
  +1.01%, p 0.03 of 6 variants, watch only. The earlier 70% counted
  clustered days. Barely overlaps the Difference -5 rule (6 of 92).
  Vol targeting (15% / VIX, capped at
  100%) kept Sharpe (0.86-0.90 vs 0.87) and cut the worst drawdown from
  -32% to -17/-19%. SSO volatility drag: 21.9%/yr vs 27.4% for 2x SPY
  since 2010. Skew: OTM XSP puts carry about 2.5 IV points more than equal
  OTM calls (2026-12-01), which is why calls are the cheap side.
- Trading videos reviewed 2026-12-02, set 3 (Kelly, PCA, GARCH, gamma
  exposure, binomial model). Kelly on the weekly rules since 2010 is
  194-744% of the account (in-sample), so cash is the limit, not Kelly.
  XSP option trades: half Kelly 8% at the alert's +13% edge, 3% at +5%,
  0 with no edge; keep each XSP trade at 3% of the account or less until
  the quote log proves the edge. PCA: SPY, QQQ, SSO and SVOL are one bet
  (first component 53%, SSO 1.00 and SVOL 0.70 correlated with SPY); GLD,
  SCO and XLU are separate. Size same-week SPY/SSO/SVOL alerts as one
  position. GARCH(1,1) persistence 0.966, half-life 20 days; it gets the
  size of tomorrow's move right (actual/forecast 0.94) while VIX overstates
  it by 22% but ranks days slightly better (corr 0.53 vs 0.49). Gamma
  exposure tested 2026-12-04 through round SPX strikes (where open
  interest clusters; past OI is not free), 721 days hourly and 58 days
  5-minute: multiples of 25/50 were reached no more often than other
  levels the same distance away (1 of 16 cells p < 0.05) and the close did
  not pin (6.29 pts from the nearest 25 vs 6.25 random). Not a rule. Each
  XSP run now logs the real OI reading (calls/puts ratio, biggest call
  strike above price) and `--fill` records whether it was reached.
- Live session 2026-12-02: user sends Webull Desktop chain screenshots
  (8:16, 9:35, 10:19) and TradingView VIX1D; score with
  `atm_model.py --chain file HH:MM`. Yahoo has no intraday data until
  about 9:45 and the broker's XSP header can be stale, so take the level
  from the options and VIX1D from the user. VIX1D fell 14.3 to 11.1; all
  under-$1 options were 12-38% over fair, no buy. Robinhood has no
  official stock/options API; Webull's needs approval plus a paid OPRA
  API subscription (the Mac Remote Control screen capture is the
  cheapest automation). Delete reviewed videos after analysis.
- Live session 2026-12-04 (Friday, down day, VIX1D 14.5 to 15.6): six
  snapshots, no buy. Yahoo's 15-minute-old quotes showed -8% edge at 10:18
  while the user's real-time chain two minutes later showed -26%; trust
  real-time screenshots. As VIX1D rose the gap closed from the put side
  (729 put -7%, ATM put at fair by 11:03). First real gamma reading:
  calls/puts OI 0.5, biggest call strike above price 742.
- XSP model fixes 2026-12-03: live level from the S&P 500 / 10 (about 1
  minute old; Yahoo XSP and VIX1D lag 15 minutes); every logged snapshot is
  scored minute by minute (`--fill`, volatility follows VIX1D). Exit test
  (2 years hourly, 693 days; 60 days 5-minute): +50%/+75% targets were
  worse than +100% in every row, both halves; keep +100% (+150% similar).
  5-minute and hourly +100% hit rates matched (49% vs 47%). First scored
  log days: 5 of 7 under-$1 calls the model passed on touched +100% on
  12/1-12/2 rallies, 1 of 6 puts; three days, not yet evidence.
- Tested 2026-12-10 and not adopted: a +/-$1 bracket on same-day XSP
  options over $2 hit +$1 first on about 42% of days, avg -$15 a contract
  (2 years hourly; 60 days 5-minute: following the morning direction 52-53%,
  +$3 to +$6). $100 a day in options: at real quote levels (15% richer
  than VIX1D) buying loses about $8 a day and selling the $1 bull put
  makes about $8; a $100 daily gain is not achievable.
- Hidden Markov regime model (videos set 4, 2026-12-03), tested and not
  adopted: 2-state calm/wild fit on SPY daily, walk-forward 2013-2026 (725
  weeks). Regimes are real (calm 0.61%/day, wild 1.70%, wild spell about
  19 days) but do not predict next week (calm +0.15%, wild +0.59%, normal
  +0.28%, p 0.24-0.27). As a risk switch it cut drawdown -32% to -19% but
  Sharpe fell 0.91 to 0.72; vol targeting does better. Market maker video:
  real moves run below implied, already in the model.
- Videos set 5 (2026-12-11): backtest overfitting, Brownian motion, jump
  diffusion (concepts, already in the method); "every quant strategy".
  Trend filter on the $1 bull put (1 below, non-SKIP since 2010, credit at
  0.8x prior-VIX fair): VIX 20-30 with SPY above its 200-day average +$11.0
  (477 days, halves 10.6/11.4), below it +$2.3 (278 days, halves 2.6/2.0),
  kept 66% vs 58%. VIX 12-20 shows no penalty. Not adopted: 200-day filter
  on the weekly -5 rule (halves disagree), golden cross (Sharpe 0.73 vs
  0.63, return lower), 12-month momentum rotation (other lookbacks worse,
  equal weight better), GLD 80-day breakout (p 0.38). Jumps: SPY drops
  beyond 2 VIX-implied sd on 0.6% of days vs 2.3% expected.
- Stop/target grid on same-day XSP options (2026-12-11; 1,388 entries at
  10:30/11:30, Feb 2024 to Dec 2026, VIX1D-calibrated prices, $0.02 slip
  each way, $1.30 fees, hourly paths): 75% stop / 75% target lost 25-36% a
  trade on under-$1 options (stopped out 71%). Every stop (-25/-50/-75%)
  was worse than none, in every row, both halves, all four option types.
  Wider targets beat narrower; picked on the first half, the best setting
  failed the second (+3.5% to -12.3%). Under-$1 puts held to the close
  +63%, all from 10 crash days of 688 (without them -14 option-$): crash
  insurance, not a plan. Use size, not stops.
- Opening burst test (2026-12-11; 694 days, buy ATM at 9:30, sell 10:30,
  VIX1D re-priced): the first hour carries 22% of the day's variance vs 15%
  uniform, but real quotes near the open ran 17-37% richer than the VIX1D
  estimate (user screenshots 12/2-12/10), so the burst is priced. Gap
  direction looked strong on ^GSPC (57-65%, +19-33% a trade) but that was
  the stale index open print; on SPY's traded open it was 51% (p 0.62),
  +2.5% at $0.05 slip and -7% to -9% at $0.15. Never test the open on
  index prints. No opening trade.
- Daily direction deep dive (2026-12-16): 92 pre-open signals since 2001
  and 33 at 10:30 (2 years hourly) were at chance (4 and 1 at p<0.05);
  walk-forward logistic and boosted models had negative Brier skill vs the
  base rate (53.5% and 51.8% vs 54.3% always-up; 10:30 rolling 51.6% vs
  54.1%). OPEX Friday (up 40-44% 2001-2021) and gap-up 0.66%+ (52-72%)
  faded to chance since 2022. 60% hit-rate signals average near zero.
  Tails beyond one VIX move: down/up 6.0/3.4% (VIX<20), 10.2/8.4% (VIX
  20-30 below 200d), 7.6/9.5% (VIX 30+). Do not re-test direction without
  paid data (dealer gamma, put/call, flow) or option-price history.
- 4-hour chart levels (2026-12-16; ES hourly, 585 days, 10:00 to close):
  6-10 AM and 2-6 AM candle highs/lows, overnight and prior-day highs/lows
  were reached as often as random levels at the same distance (p 0.13 to
  0.86) and rejected no more often. Hint only: prior-day high, once
  reached, closed above it 63% vs 53% random (about 116 days, 1 of 24
  comparisons). Do not re-test without 10+ years of 4-hour data.
- Pattern matching (2026-12-16): 30 nearest past days on 20-day shape,
  trend, VIX, 200-day distance and drawdown, walk-forward 2006-2026: next
  day right 50-51% vs 54-55% always-up (no skill). Weekly, one trade a
  week: analogs UP 61.9% vs 56.9% (252 weeks, halves 60/63%, p 0.11, avg
  +0.42%), hint for the weekly rules only. Trend persistence: past 5/10/20
  /60-day direction does not carry into the next day; after 5 down days
  the next week averaged +0.38% (mild snap-back, not adopted).
- Opening 30 minutes (2026-12-16): 15 inputs at 10:00 (SPY move, range,
  range position, VWAP, relative volume, QQQ/IWM/RSP/SMH vs SPY, TLT, HYG,
  UUP, VIX and VIX1D change), 60 days of 5-minute data: 0 of 30 tests
  significant for direction or move size. Opening-range breakout: 60 days
  down-breaks closed beyond 57% (falling market); 2 years with the 9:30-
  10:30 range up 55% (p 0.09), down 51% (p 0.73), chance. Each snapshot
  from 10:02 now logs these inputs ("open30"); retest at about 120 days.
  Since 2026-12-16 open30 also logs SPY prior-day high/low/close
  (unadjusted) and, at each snapshot's time, took_pdh / broke_pdl and
  distance from each level; retest the failed-PDH put idea at 120 days.
- Intraday momentum / late-day reversal (2026-12-16; SPY hourly, 720
  days): the published first-half-hour -> last-half-hour momentum has
  reversed. Last 30 min went against the 10:30-15:30 move 55% (p 0.002,
  halves 52/58%), 62% on the biggest 20% of days (halves 61/62%), +0.44
  XSP pts; 2024 47%, 2025 60%, 2026 57%. As a 3:30 ATM fade option priced
  on those days' volatility it lost about 12% a trade after fees. Real
  but too small; recheck only with real 3:30 option quotes.
- Weekly Power of Three (PO3) test, 2026-12-16 (SPY weekly since 2000,
  1,158 weeks, Wed close to Fri close): 0 of 9 direction claims beat
  chance (bearish PO3 down 47% vs 46% normal, bullish up 53% vs 54%).
  Range only: in weeks down 2%+ by Wednesday, Friday closed above the
  Mon-Wed high 4% of the time and below the Mon-Wed low 36% (n106). Use
  it to cap targets and place spread strikes, never for direction.
- Overnight bounce after a big midday drop (2026-12-16): buy SPY at 3:30
  (or the close) when 10:30-3:30 falls into the worst 20% of earlier days,
  sell at the next open. Hourly walk-forward (600 days): 65% up, +0.161%
  vs 57%, +0.024% other days (p 0.001); without a VIX +3 day 69%, +0.213%
  (114 days, halves 72/67%); with VIX +3 40% (20 days, the QQQ rule's
  days). Daily proxy since 2001: no edge 2001-2022 (55% vs 54%, p 0.13),
  only 2023-2026 (63%, +0.147% vs 56%, +0.024%). Recent-era effect: watch
  only. 3-7 day XSP calls priced at VIX made about +6-7% a trade before IV
  changes; shares are the cleaner vehicle. daily_alert.py prints a "WATCH
  ONLY, not a trade" line on these days (overnight_watch); no order, no
  email. Promote only after about 3 months of live signals still winning
  60%+ with a positive average.
- Dollar-bar / Kalman / triple-barrier / meta-labeling pipeline (user code,
  2026-12-16), run on SPY and ES 5-minute (60 days): taking every signal
  won 33-35% (break-even 33% for its 2:1 barrier), the random-forest filter's
  top 25% won 23% (SPY) and 41% (ES) vs 35% +/- 10 with shuffled labels;
  the 0.60 gate never fired. 94% of signals repeat the prior bar, labels
  overlap the test set, and it predicts index barriers, not option payoffs.
  Not adopted. Revisit meta-labeling on the quote log at 100+ UPSIDE picks.
- Failed prior-day high (2026-12-16; SPY hourly, 720 days, unadjusted
  prices): opened below the PDH and still under it at 10:30/11:30/12:30
  fell to the close 46-48% vs 46% all days; taking it out 46-48% too.
  0 of 32 variants significant (below open, below prior close, near the
  low, gap down, prior day down, broke the PDL, VIX 20+, below 200-day).
  Best hint: below open + below 200-day + VIX 20+ 62% down (24 days, p
  0.15), avg move still slightly positive. A first run showing 65% (p
  0.001) came from mixing adjusted daily highs with unadjusted hourly
  prices: always use auto_adjust=False when comparing daily levels with
  intraday prices. Puts are favored by the regime and the log fit, not
  this level.
- Videos set 6 (2026-12-16): NQ/ES/ZN stat-arb residual gap, NQ GEX +
  order flow recap, GEX for beginners (net premium flow), weight decay,
  trading psychology, LeetCode 121. Residual gap on SPY vs QQQ+TLT
  (5-min, 60 days, 403 gaps beyond P90): reverted 46-50%, chance, and
  0.03-0.05 XSP pts, below one option spread. Cboe SKEW (since 2011): no
  direction edge (top 20% next day down 46% vs 45%); high SKEW means
  smaller moves vs VIX at every VIX level, both halves (t -5.1), but
  vs VIX1D it adds nothing (t 0.1, 695 days): VIX1D already prices it.
  Net premium flow needs paid options trade data. No model change.
- Webull OpenAPI for real-time XSP quotes (checked 2026-12-17,
  developer.webull.com docs): the market data FAQ lists "US options,
  including SPX and SPXW (0DTE included)" under OPRA Real-Time
  Non-Display; XSP is not named, confirm with one contract-list call.
  Endpoints: option contract list (index options, INDEX_CALL_OPTION type),
  option snapshot (bid/ask, volume, greeks), ticks, bars; 300 requests
  per 60s in production. Needs a funded Webull account, an API
  application in the Developer Console (1-2 business days), and a
  separate paid OPRA Non-Display subscription for the API (app and desktop
  data do not carry over; price not in the docs); without it, quotes are
  15 minutes delayed. Requests are signed with the App Secret, so it goes
  in an environment variable, not a network secret; leave the IP
  whitelist off (cloud runs have no fixed IP); allow the API host in the
  environment. Status: not applied for; screenshots remain the real-time
  source.
- ES futures order flow test (2026-12-16): es-orderflow/ (own config and
  output, no alert). Databento GLBX.MDP3, ES.v.0; aggressor imbalance
  8:30-9:30 and 9:30-10:00 (all trades and 20+ contracts) vs the 10:00 to
  close move, walk-forward quintiles, divergence check. --cost prices it
  first, --download refuses anything over $10 (config max_cost_usd).
  hist.databento.com is allowed; waiting on the Databento key as a
  network secret (basic auth: key as username, empty password). Not run.
- Videos set 7 (2026-12-17): GEX for beginners (exact repeat of set 6),
  back propagation (concept), three-timeframe prior-day-low sweep and
  reclaim with 4H rejection and 15M order block (BTC, one example).
  Reclaim tested: same day (SPY hourly, 720 days, 184 reclaims) up to the
  close 52% vs 52% from any hour, avg -0.01 XSP pts; next day (SPY daily
  since 2000, 1,458 days) up 54% vs 54%, open-to-close 54% vs 53%.
  Chance. No model change.
- Videos set 8 (2026-12-18): seven exact repeats of sets 6-7; one new,
  "How to Short the Top" (ES sell limit at the day's high hedged with a
  call; a touch is not a fill, the order fills only if volume traded
  exceeds the queue ahead). Fill test on the +100% exit (695 mornings at
  10:30, option nearest $0.50, hourly paths): needing the option to trade
  $0.02 past the target cut calls from -3.5% to -6.0% a trade (fills
  50.5% to 49.2%), puts -0.7% to -1.2%; $0.05 past, calls -9.0%, puts
  -3.8%. Both halves agree. Touch-based exits overstate by 2-6 points.
- Fair-vs-ask gap as a put/call picker (2026-12-18; quote log, 13 days,
  31 snapshots): the side with the bigger gap won on 6 of 13 days vs
  always-put 8 and always-call 5. The gap leans call on 10 of 13 days
  because the model's fair leaves out put skew, so it mostly shows skew,
  not direction. Idea to test at about 40 more snapshot days (mid-Feb):
  lean put only when the put gap minus the call gap is above -10 (usual
  -15 to -30); 12/2 and 12/4 fit, too few to trust. Not a signal.
- Video set 9 (2026-12-18): "Can Every Seed Learn?" (ML concept: a 2-hidden-
  neuron net failed XOR on 809 of 1,000 random seeds, 16 neurons on 3).
  No trading rule. Habit: any ML signal must hold across many seeds
  before it is trusted. No model change.
- 12/18 miss: passed the 725 call at $0.84 (9:45, VIX1D 14.8, doubles
  37%, edge -26%); XSP rallied 721.4 to 725.2 by 10:30; the call
  reached $2.06, so the +100% sell at $1.68 would have filled (about
  +$84 a contract after fees). Log calls calibrated (49% predicted
  vs 50% real; passed calls 43% vs 37%). VIX1D overnight drops (worst
  fifth, 2 years) did not mean bigger moves (0.64 vs 0.62 implied, up 60%
  vs 52%, p 0.11); day after SPY +2.5% (since 2001) up 53% vs 53%.
  No model change.
- 7-day moving average (2026-12-18; SPY since 2001, 6,530 days): open vs
  the prior 7 closes' average, in five equal groups, closed above the
  open 52.5-54.2% vs 53.3% all days (p 0.54-0.89), avg move +0.00 to
  +0.03%, halves disagree. Far below means bigger moves (1.00% vs 0.45-
  0.65%), already in VIX1D. An expiring option's own chart sits below
  its average from time decay. Not a signal.
- VIX1D at the open (2026-12-18; 2 years hourly, 500 days): the 9:30 bar
  was a median 0.79x the prior close (middle 60% 0.66-0.90x), 0.82x by
  10:30. Pre-open scores use 0.8x; at the prior close they overstate the
  move (12/18: 23.12 to 14.8 turned four UPSIDE calls into NO UPSIDE).
- Expiry Fridays (2026-12-19): $1 bull put 1 below the open, SPY since
  2010 in XSP points: monthly OPEX Fridays paid back $10.1 more per
  spread than VIX-matched days (198 days, t 2.9, halves +7.0/+13.1,
  2010-21 +9.2, 2022-26 +12.3); quad witching +$15.1. VIX1D does not
  price it (2023-26: same VIX1D as other Fridays, moves 1.2x, close
  -0.32 implied vs open). 0-2 below +$8.5-10.1, 3-4 below +$3-4. 9
  calendar groups tested; other weekdays and month ends no effect.
  xsp_alert.py now SKIPs third Fridays (skip_rules.skip_monthly_opex);
  atm_model.py prints an EXPIRY FRIDAY context line.
- Quote log by side (2026-12-19; 13 days, 66 picks): calls 52% doubled
  vs 49% predicted, edge ranks exits (rank corr +0.30; edge >= -10%
  avg +18% real, below -8%); puts 48% vs 37%, edge does not rank
  (-0.01), miss mostly in morning snapshots (56% vs 31%). Both sides
  average near zero real return.
- $100 a day, month view (2026-12-19). Real quote log Dec 1-18 (13
  days, +100% or close, $1.30 fees): the model's UPSIDE under-$1 picks
  (all calls, excluding the 12/18 pre-open one) 7 trades, 6 won, about
  +$475; best call every day +$60 (13), best put -$120 (13). Most picks
  came from 12:47 logging runs on 15-minute-old Yahoo quotes with no
  alert sent, exits scored before the $0.02 fill rule, in-sample: not
  evidence until 30+ live picks. $1 bull put 1 below, all skip rules
  incl. expiry Fridays, credit 0.8x VIX fair (avg $34), one spread a
  day: since 2010 +$56/month (median +$38, 40% losing months, worst
  -$589), last 24 months +$23, last 12 months +$1 (58% losing).
  Realistic month on $100 a day: about $0 to +$60.
- Single options only (2026-12-19): the user's spreads do not get
  filled, so improve option buys, not spreads. 694 mornings at 10:30
  (+100% or close, fees, $0.02 fill rule): asks near $0.80 calls -1.7%,
  puts +0.2%; near $0.50 calls -6.6%, puts -1.8%; near $0.25 calls
  -15.9%, puts -10.6% (both halves); doubling 48-51% at every price.
  Puts get a $0.50 minimum ask (skew makes cheap puts dearer than
  modeled); calls keep $0.10-$1.00, prefer the strike nearest $1.
  Selling at 12:30/1:30/2:30 if not doubled was worse than holding
  (calls -8.3 to -9.1% vs -6.6%, puts -4.1 to -7.0% vs -1.8%). Expiry
  Fridays: down-reach 44% vs 42% (2023+), up-reach 29% vs 43% (since
  2010 12% vs 14%), no rule. Term structure (VIX9D, VIX3M, VVIX): no
  rule. 10:30 vs 11:30 entry conflicts with the log, no rule.
- Trailing stop on under-$1 XSP options (2026-12-20; 10:30 entries,
  2 years hourly, 58 days 5-minute, 18 days 1-minute, 110 variants,
  fees, $0.02 fill rule, both bar orders): stop to breakeven at +50%
  then trail did not beat +100% or close. Kept with the +100% target
  (stop up 25% per 25%): calls -6/-5/+11% vs -2/+4/+13% now, puts
  -2/-11/-10% vs -1/+4/-2% (hourly/5-min/1-min); total losses 45% to
  31%. Trails with no target won on hourly bars (+24% calls, +45% puts)
  but faded at 5-minute and 1-minute resolution and rested on the top
  10 days; coarse bars hide the dips a real stop hits. 76% of options
  that reached +50% went on to double. Keep +100% or close, no stop.
- +200% target with breakeven stop after +50% (2026-12-20; same setup
  as the trailing stop test): worse than +200% with no stop in every
  resolution, mixed vs +100% (calls -25/+7/+36% vs -2/+4/+13% now,
  puts -11/-1/-9% vs -1/+4/-2%, hourly/5-min/1-min, worse bar order).
  Of 431 calls that reached +50% (hourly), 274 hit breakeven, 65 of
  them later reached +200%. +200% or close with no stop: calls
  +4/+22/+69%, puts +11/+21/-2%, both hourly halves positive. Real log
  (13 days, 33 picks a side): calls +200% about 0% vs -9% at +100%,
  puts -23% vs -3%. Keep +100%; re-check +200% on calls at 30+ live
  picks.
- Video set 10 (2026-12-20): "Gamma Fragility" (Barbon and Buraschi
  2021): short dealer gamma means intraday momentum, long gamma mean
  reversion. Free proxy, 58 days 5-minute: 9:30-11:00 autocorrelation
  did not change the rest of the day's move (0.90 vs 0.88 of implied,
  p 0.95); momentum-like mornings continued the morning direction 41% vs
  66% for reverting mornings, the opposite of the claim. Real dealer
  gamma needs paid data. No model change.
- Exit target in dollars (2026-12-20; under-$1, about $77 a trade, 10:30,
  fees, $0.02 fill rule; hourly 2 years / 5-min 58 days / 1-min 18 days):
  +100% wins 49-50%, avg win $75 vs avg loss $73, about break-even
  (-$1/-$1 hourly calls/puts). +200% wins 37-41%, avg win $130-155,
  avg loss $72-78: calls +$3/+$17/+$57, puts +$8/+$19/-$2 a trade, both
  hourly halves positive, positive at asks 15% richer and without the
  top 10 days. +300% and hold-to-close average more but lean on a few
  days. Real log (13 days): calls better at +200%, puts worse. Target
  switched to +200% (config target_gain_pct 200). Expect streaks: 43%
  chance of 8 losses in a row in 60 trades (12% at +100%).
- Entry price x exit target, monthly P&L (2026-12-20; 694 days hourly,
  34 months, one option a day at 10:30, contracts under $100, fees):
  at +200% calls $0.20 -$285/mo, $0.40 -$6, $0.60 +$102, $0.80 +$33,
  $1.00 +$184; puts $0.20 -$2, $0.40 +$117, $0.60 +$145, $0.80 +$129,
  $1.00 +$120; $0.60-1.00 positive in both halves, losing months
  38-50%. Calls min ask raised to $0.50 (puts already $0.50). Monthly
  stop at -$400 cut the worst month to about -$460 at little cost
  (tighter caps raised losing months). Quote log ATM gap (14 days):
  calls fair 10%+ over ask +12% at +200% vs -80% under (3 days); puts
  inverted (rich puts +51%, 7 falling days), watch only.
- Monthly profit stop (2026-12-20; same setup as the entry x exit test,
  with the -$400 loss stop): stopping after +$100/+200/+300/+400/+600
  never raised the average; it raised months positive. +$300 is the
  balance: 56-62% positive vs 50-59%, average +$22 to +$115 vs +$38
  to +$143, median usually higher; +$100 gave 65-79% positive but cut
  the average by half or more ($1.00 puts went negative). Worst month
  stays about -$460 (set by the loss stop). Replaced the same day by
  the give-back-half rule below.
- Monthly stops, revised (2026-12-20): the fixed +$300 lock capped the
  best month at $418-513 while the worst stayed -$431 to -$495. Rule
  now: stop at -$400; after +$300, keep trading and stop if the month
  falls to half its peak. Six entry groups, 34 months: best month
  +$609 to +$1,228, worst -$431 to -$495, avg winning month +$255 to
  +$429 vs avg losing -$199 to -$334, positive 56-62% (same as the
  lock); average month up in 4 of 6 groups (down for $0.80 and $1.00
  calls). Tighter loss stops (-$200 to -$300) cut the worst month to
  about -$250 to -$400 but one half's average fell to about zero.
- Video set 11 (2026-12-20): 0DTE dealer exposure sheet (gamma line, put
  wall, max volume strike, net DEX/vanna, GEX/VEX shift) and a flow-tool
  ranking (static walls mid, 4 PM levels miss 0DTE, intraday GEX map and
  Cboe Open-Close rated best; both paid). Logged biggest-call-OI strike
  above price reached 2 of 9 days (12/4-12/18). No model change.
- Webull connector (2026-12-20): real-time XSP chain (bid/ask, greeks, IV,
  OI, 0 delay) via mcp__Webull__get_option_snapshot, and 1-minute bars for
  expired same-day contracts for about one week (12/14 yes, 12/11 gone).
  Archive in option-archive/ (archive.py plan/build, one csv.gz per
  expiry, 12/14-12/18 backfilled); the 4:23 PM archive task
  (trig_01G7yCRKgBC2uQKX1kMq6KtB) never received Webull and is off since
  2026-12-26: the paper bot's 4:10 PM routine archives instead. Tasks
  made with create_trigger store no connectors; routines bound to this
  session keep Webull. Retest +200%, the $0.50 minimum and
  entry times on archived prices at about 30 days. Never call Webull
  order or account tools unless the user asks.
- Blind-spot review, current rules (2026-12-20). Quote log Dec 1-18,
  asks $0.50-1.00, +200% or close: calls -$6 (20), puts -$20 (31);
  UPSIDE picks -$8 calls (7), -$77 put (1); several NO UPSIDE options
  reached +200%. Webull archive 12/14-12/18 (5 days, 3 rallies): one
  side won every strike each day, so it measures direction, not the
  rules. Real price vs VIX1D estimate: 1.53x at 9:45, 1.35x at 10:00,
  1.20x at 10:30, 1.07x at 11:00. Fixes: Webull quotes in the alerts,
  time-of-day richness in fair, UPSIDE as context until 30+ live picks,
  retest entries and targets on about 30 archive days.
- Midday reversal (2026-12-22; SPY hourly, 720 days, 12:30 to close by the
  open-to-12:30 move in fifths): closed above 12:30 51-55% vs 53.8% all
  days (p 0.62-0.93), worst-fifth mornings avg -0.05%, up mornings
  reversed 46-47%. Chance. Call tie-breaker (added to atm_model.py, config
  prefer_call_on_tie): when both under-$1 options flag UPSIDE, the
  headline names only the call (log: call edge ranks exits +0.30, put
  edge -0.01). Not a direction call. 12/22: 729 call and put both UPSIDE at
  12:42; the put was emailed and fell to $0.20; the user bought the call
  at $0.54 and sold at $1.60 (+$104.70 net, first trade in the tracker).
- ATM at $0.60 or less (2026-12-22): buy the strike nearest XSP the first
  time its ask is $0.60 or less (10:30-3:30), +200% or close, fees, $0.02
  fill rule. 2 years hourly, VIX1D-priced with time-of-day richness: an
  ATM that cheap appears on 18-20% of days, median 2:30 PM at $0.52-0.53;
  calls -$21 a trade (won 11%, halves -10/-31, 12% of months positive),
  puts -$18 (won 16%, halves -11/-24, 25%); +100% no better (-$18 to
  -$24). 12:30-1:30 entries near break-even (-$1 to -$12), 2:30 entries
  -$28 to -$31. Real Webull archive 12/14-12/21: 10 trades, 2 won, -$169.
  About $20-25 a trade worse than the current $0.50-1.00 rule. Not adopted.
- VIX / 16 as the day's move (2026-12-22; 694 days hourly, 9:30 and 10:30
  to the close, a correct 1-sd forecast gives |move| / forecast 0.80):
  VIX/16 0.46 at 9:30 and 0.41 at 10:30 (overstates by 60-70%), corr with
  |move| 0.48/0.43; VIX1D 0.73/0.64, corr 0.54/0.52, both halves agree.
  VIX/16 ran a median 1.64x VIX1D (middle 60% 1.35-1.96x), so no fixed
  scale replaces it. Pre-open use prior-close VIX1D x 0.8; VIX/16 x 0.6
  only as a rough fallback. Live VIX1D from TradingView beats waiting
  for Yahoo.
- Video set 12 (2026-12-23): TradeX "ORB Sniper" (15-min opening range,
  MNQ, "80% of 2,270 trades"), round-number stop clustering (Osler 2003
  idea via "don't copy research papers"), SSRN plus AI summaries (concept,
  intraday momentum already tested 12/16). 15-min ORB on the S&P 500, 59
  days of 5-minute bars: closed beyond the first break 42% (p 0.30), 1x
  range target vs other-side stop 25 won / 25 lost, both sides broken on
  56% of days. Round numbers: after crossing a 50-point level (hourly, 2
  years, n1164) the next bar continued 51%; 25-point (5-min, 60 days,
  n970) 49%, same as non-crossing moves. No change.
- First-hour heat (2026-12-23; S&P 500 hourly, 674 days, 10:30 entry,
  option nearest $0.80 in $0.50-1.00, +200% or close, fees, $0.02 fill
  rule, VIX1D-priced at 10:30 richness): the 9:30-10:30 range as a
  multiple of VIX1D's implied one-hour move ranks the rest of the day's
  reach (rho +0.10, halves +0.08/+0.13). Walk-forward top 20%: calls
  +$2.7 vs -$14.4 other days, puts +$9.4 vs -$4.1; call plus put +$12
  vs -$18 (shuffle p 0.004; top 10-40% p 0.000-0.019; both halves;
  every VIX1D third). At 1.15x/1.30x richer entries the gap held
  ($12-18 a side) but all groups lost. 11:30 entry about half the edge
  (VIX1D rose 0.5 vs 0.2 by 11:30). Prior realized/implied (1, 5, 20
  days), VIX1D change and level: no ranking (rho -0.05 to +0.05). FOMC
  days 1.23x reach (19), Friday calls -$22 vs -$8: watch only. Real
  checks: Webull archive 6 days, no extra markup on hot days; quote log
  4 hot days, 8 picks -$29 vs +$4 (13), mostly 12:30 entries.
  atm_model.py prints a FIRST HOUR context line from 10:30 (config
  first_hour_heat) and logs first_hour; never flags or emails from it.
  Retest on real quotes at about 20 hot days.
- Richness refit (2026-12-23; Webull archive 12/14-12/22, 7 days, 686
  trades $0.30-3): the current time-of-day curve held on days it never
  saw (12/21-22 error 0.168 vs 0.231 uncorrected); a 7-day refit was no
  better (leave-one-day-out 0.192 vs 0.188), so config is unchanged.
  Puts run richer than calls in the morning (1.67x vs 1.37x at 9:45,
  1.25x vs 1.09x at 10:30); separate curves cut error only to 0.187 and
  would deepen the morning-put pessimism the log already shows, so not
  adopted. 12/22 archived by hand from chat (the 4:23 PM task missed it).
- Video set 13 (2026-12-24): fibsandflow "VIX has GEX levels" (VIX
  option gamma as a volatility floor; paid data, not tested), TradeX ORB
  Sniper (exact repeat of set 12), kwaant MFE take-profit placement,
  Titans of Tomorrow market profile "80% rule". MFE on real Webull
  prices (8 days, 33 options $0.50-1.00 at 10:30): reached +50% 58%,
  +100% 39%, +200% 33%, +300% 27%, +400% 24%; median peak 1.71x, 75th
  percentile 4.9x; one side won each day, so 8 direction calls, not 33
  trades. Supports the +200% target. 80% rule (SPY 5-min, 60 days, 18
  qualifying days): crossed the value area 44-46%, the same distance the
  other way 61-62%. No change.
- Video set 14 (2026-12-26): tradionquant hidden Markov model
  (calm/stormy, cash on stormy days; its own chart: $35,950 vs $80,893
  holding since 2000; topic tested in set 4, not adopted) and "NASA
  rocket scientist barely uses stop losses" (efficiency ratio = net
  distance / path; choppy paths revert, so stops get hit). ER 9:30-10:30
  on SPY 5-min (58 days): choppy mornings continued 32%, trending 58%,
  rho +0.31 (p 0.02), but ER tracks the morning move's size (rho 0.87)
  and adds nothing given size (+0.07, p 0.59). Hourly 2 years (720 days,
  ER 9:30-12:30): continued 55% vs 46% low ER, avg +0.02%, rho +0.03
  (p 0.36). No change; agrees with the no-stop rule.
- SPX 0DTE strategy prompt (2026-12-26, user-pasted institutional
  research prompt): answered from our tests, no new rule. Short premium
  (VRP real: realized/implied 0.73 vs 0.80 fair; $1 bull put +$56/mo
  since 2010, +$1 last 12 months; spreads do not fill), long convex
  single options (current rules, Module A), momentum/ORB/GEX (no
  free-data edge). Stops do not apply to long options (size sets risk);
  hold to expiry (cash-settled, no pin risk for buyers). Open question:
  UPSIDE vs every qualifying option on real prices, judge at about 30
  archive days (early February).
- Paper bot blind spot review (2026-12-26), fixed: entry cutoff 11:45
  (the scheduler runs the 11:30 check at about 11:34; a clock cutoff of
  11:30 blocked it); the ledger rebuilds from the page's paper_trades
  when missing (container loss would have dropped open trades and month
  stops); shadow trades record "any qualifying option, no UPSIDE" for a
  faster UPSIDE-vs-all comparison (8-day replay: UPSIDE 1 trade -$83,
  all 6 trades +$157); no closing fee when an option expires worthless.
  Runs wait behind chat turns: keep weekday mornings 9:40-11:40 to quick
  requests.
- Paper bot tab live panel (2026-12-26): "Live price" under the open
  trade polls the viewer's own Webull connection (mcp capability, only
  get_option_snapshot and get_stock_snapshot) every 10 seconds while the
  tab is open, weekdays 9:30-4:00 ET: bid/ask, P&L if sold now, progress
  to the sell limit, a price line, live XSP. Watching only; the bot still
  decides at its checks. First real Webull call from the page untested
  until the first open trade (12/28).
  Since 2026-12-28 it also shows the open shadow trade (tagged shadow).
- Shadow tab (asked 2026-12-29): the XSP Quote Log page has a third tab,
  Shadow, with its own net, win rate, +200% count, running P&L chart, open
  trade and trade table, plus a strip comparing shadow with the paper bot.
  The Paper bot tab shows only paper trades (its shadow line was removed);
  shadow never counts toward paper totals, stops or size. The live price
  panel for an open shadow trade stays on the Paper bot tab.
- Live broker options (asked 2026-12-29): Webull is the path to live
  trades (connected, quotes drive the bot, has a single-option order
  tool; still off unless the user asks). Robinhood: no connector found and
  no official stock/options API (crypto only); unofficial login tools are
  against its terms, not recommended. Zacks Trade: no connector (Zacks
  Data is research only); it clears through IBKR, but a Zacks login is
  likely not an IBKR login (unconfirmed). IBKR has a connector (balances,
  positions, orders, prices; option ordering unconfirmed); a direct IBKR
  account is the second-broker option. Questrade (Canada) has option
  order tools. Before live: pass the ~30-day review, 1 contract, limit
  orders with the 3x sell placed after the fill, hard caps in code, each
  buy approved by the user at first.
- Shadow trades (explained to the user 2026-12-29): the bot also logs the
  first option that meets every rule except UPSIDE (ask $0.50-1.00, one a
  day, +200% sell or expiry), never counted in the paper account or month
  stops; it measures whether UPSIDE beats taking any qualifying option.
  First day 12/28: shadow 740 call $0.69 at 9:47 (NO UPSIDE, edge -25%,
  22% to +200%) traded $2.15 at 2:32 PM, sold at $2.07, +$136.70 (held to
  the close $1.90, about +$119); the UPSIDE 738 put lost $62.65. One day,
  no rule change; judge at about 30 days (early February).
  Shadow runs every trade check with no end date (user, 2026-12-29). At
  about 30 trading days compare UPSIDE trades vs shadow on real prices:
  average and total P&L, win rate, +200% hit rate, both halves, and
  without the best day. Expect about 25-30 shadow trades and only 10-20
  UPSIDE ones; a small gap means not settled, keep running to about 60
  days. Shadow clearly better: propose dropping or rescoring the UPSIDE
  filter; UPSIDE clearly better: keep it. Change only on approval.
- Long puts are the weak side (user, 2026-12-29). Real prices: quote log
  Dec 1-18 puts -$20 a trade (31) vs calls -$6 (20); at +200% puts -23%
  vs calls about 0%; put edge does not rank exits (rank corr -0.01, calls
  +0.30); morning puts 1.67x the VIX1D estimate vs 1.37x for calls (skew
  the fair price leaves out). UPSIDE puts 12/22 and 12/28 both lost. Treat
  an UPSIDE put as weaker than an UPSIDE call; the 30-day review splits
  UPSIDE and shadow results by side, and a puts-off or higher put bar is
  the first rule to test there. No rule change until then.
- Put blind spot review (2026-12-29, Webull archive 12/14-12/28, 10 days):
  every qualifying option nearest $0.75 at 6 checks, calls +$47 a trade
  (58, 43% hit +200%) vs puts -$25 (60, 20%); puts ahead on 2 of 10 days
  (12/14, 12/15 down days), lost at every check time. Logged picks: UPSIDE
  puts 0 of 11 hit vs 41% predicted, -$71, worse than NO UPSIDE puts -$51;
  highest-edge puts (68, 43, 40) lost too. 2 years from 10:30: a one-move
  drop 19% vs rise 12%, so the cause is rich put prices, not direction.
  Caveat: the archive was mostly a rally, which also flatters calls.
  Paper bot calls only from 2026-12-29 (user; trading-bot config sides);
  shadow trades still take either side so puts stay measured. The XSP
  alert still scores both sides. Revisit puts at the February review.
- Side switch rule (user, 2026-12-30: decide on data, no bias). After
  each close, recount settled UPSIDE picks on real 1-minute prices since
  2026-12-14, skipped ones included at full weight. Puts back on when
  UPSIDE puts reach 15+, average P&L at or above UPSIDE calls, +200% hit
  30%+, and both halves agree. Calls off (no trades) when UPSIDE calls
  reach 15+ with average P&L below zero in both halves. Never switch on
  one day. Report the count in the scorecard line; change the bot's
  sides setting only when a rule is met, and say so.
- Overnight and prior-day momentum (2026-12-30; ES hourly, 574 days, 10:00
  to close): overnight, Asia, Europe and premarket moves, gap, overnight
  range vs VIX, position in it, overnight volume, prior-day move, range,
  close location and levels, 5-day move, NQ vs ES, ZN, CL, GC, JPY, BTC
  overnight: 0 of 48 tests pass p<0.001 for direction; walk-forward
  logistic and boosted Brier skill -0.02/-0.06. Gap down, overnight drop
  and NQ lag predict a bigger move than the prior VIX1D close but not
  than VIX1D at 10:30 (the model's input). Also at chance: Asian closes,
  prior Europe close, AUD/JPY, copper, VVIX (daily since 2001, 0 of 20);
  morning trend patterns at 10:00-11:30 (move so far, trend efficiency,
  VWAP side, distance and crosses, opening-range side, last 30 min; Webull
  5-min SPY, 124 days, 0 of 36); VIX1D change by 10:30 (572 days); sector
  breadth at 10:30 (11 SPDR sectors, 90 days). Hint only: 10:00 below the
  overnight low (75 days) up 41% vs 55% (p 0.02, halves 41/42, 2024-26
  40/45/38%), 11:00-close avg -0.05%; daily proxy (SPY open below prior
  low, 2001-2026) chance. Logged on each snapshot as open30
  below_on_low_10 / above_on_high_10; retest at about 60 snapshot days.
  Next direction test is order flow: Webull footprint (large-order
  buy/sell volume, up to 1,200 bars, SPY and ES) needs the FOOTPRINT
  market-data subscription; capital flow gives only 5 records. Webull
  stock minute bars reach back 180 days (period limit). No model change.
- Direction equations (2026-12-30; ES hourly, 572 days, 10:00 to close,
  each using only earlier data): Lo-MacKinlay variance ratio VR(2,3,6)
  1.007/1.031/1.038 (z +0.4 to +1.3, a random walk); drift P(up) =
  Phi(mu*sqrt(t)/sigma) 51-53% (the always-up baseline); AR(1) on the
  prior day 51.0% vs 53.3%; Kalman local linear trend slope at 10:00
  52-54% (p 0.56-0.71, 3 noise settings); Hurst follow/fade rule 47.9%
  (median H 0.48); Hamilton 2-regime model fit on the first half, tested
  on the second 49.0% vs 52.8%. No equation predicts direction on the
  data available; equations predict move size (VIX1D, ATM IV, GARCH),
  already used. Order flow (Webull FOOTPRINT) is the one untested source.
- Point and figure (2026-12-30; 3-box reversal, high/low, double-top buy /
  double-bottom sell): SPY daily 2001-2026, boxes 0.5/1/2%, state at the
  prior close -> next day: hit 50.7-53.8% vs 53.3-54.1% always-up, up
  after a buy about the same as after a sell (1%: 53.0 vs 54.3%). ES hourly
  with overnight, 572 days, boxes 0.1/0.2/0.4%, state at 10:00 -> close:
  50.3-52.8% vs 53.3%. Not a direction signal. No model change.
- Elliott wave (2026-12-30; rule-based: causal zigzag pivots, wave 3 =
  follow wave 1 after a 38-79% retrace that holds its start, wave 5 done =
  reverse after 5 legs with wave 3 not shortest and wave 4 not overlapping
  wave 1): SPY daily 2001-2026, 2/3/5% swings, hit 45-50% vs 51-61%
  always-up (worse; bearish calls still rose 52-62%). ES hourly with
  overnight, 0.3/0.5/1% swings, state at 10:00: 49-56% vs 54-61%; best 1%
  wave 3 62% on 58 days (p 0.15, halves 55/69), one of 18 tests. Not a
  direction signal. No model change.
- Gann angles (2026-12-30; 1x1 from the last causal zigzag pivot, bullish
  above the 1x1 from a low, bearish below the 1x1 from a high; scale 0.5,
  1 and 2 x the average range per bar): SPY daily 2001-2026, 5% swings,
  hit 48.0-48.4% vs 53.3% always-up, up after bullish 54% vs bearish 53%.
  ES hourly with overnight, 0.5% swings, state at 10:00: 44.4-46.7% vs
  53.0%; bearish readings rose 55-57%, so the angles point the wrong way
  (fading them about 53-56%, near always-up). Not a direction signal. No
  model change.
- Fibonacci retracements (2026-12-30; causal zigzag swings, first touch of
  38.2/50/61.8% vs 30/45/55/70%, trend resumed = back to the swing extreme
  before the swing start breaks): SPY daily 2001-2026, 3/5/10% swings, Fib
  resumed 38.5/36.9/30.2% vs other 38.0/36.3/30.3% (p 0.69/0.76/1.00); ES
  hourly with overnight, 0.5/1% swings, 41.2/36.2% vs 40.4/35.7%. Resume
  rate falls smoothly with depth (30% 44% ... 70% 28%), no bump at Fib
  levels; next period with the trend 49-55%, same as other levels. Not a
  direction signal. No model change.
- Ichimoku (2026-12-30; 9/26/52, cloud shifted 26 so it uses only past
  prices; price vs cloud, Tenkan/Kijun cross, cloud color, Chikou, all-four
  "strong"): SPY daily 2001-2026, hit 50.7-52.2% vs 53.3% always-up (4 of 5
  significantly worse); since 2022 48.8-50.2%, bearish readings rose more
  often (55-61%). ES hourly with overnight at 10:00: 49.8-57.1% vs
  52-53%, none significant; best "strong" 57.1% on 224 days (halves 57/57,
  p 0.16, bearish strong days up 42% n69), one of 15 tests, same lean as
  the below-overnight-low hint. Not a direction signal. No model change.
- Slow stochastic (2026-12-30; 14/3/3; oversold<20 buy / overbought>80
  sell, K vs D, fresh cross in zone, fresh cross, K vs 50): SPY daily
  2001-2026 hit 45.1-50.4% vs 53.3-57.7% always-up (all 5 significantly
  worse); oversold next day up 55.2% vs overbought 53.5%, so selling
  overbought fights the drift. Since 2022 46.8-50.3%. ES hourly with
  overnight at 10:00: 45.7-53.7% vs 49-57%, none better. 0 of 15. Not a
  direction signal. No model change.
- Direction score (2026-12-30, logged in each snapshot as "direction",
  forward test only): -1 ES below the overnight low at 10:00, +/-1 ES
  hourly Ichimoku all-four state at 10:00, +1 prior VIX close 20+; below
  0 = down lean. 572 days: down-lean 87 days rose 39% vs 56% (p 0.005;
  2024/25/26 38/41/38%), down-reach 1.0 VIX1D 29% vs 15%; score -2..+2
  rose 31/41/53/57/74%. Parts picked after seeing the data (first-half
  selection kept none), so not a rule. Retest at ~40 logged down-lean
  days; if it holds, consider skipping calls on down-lean days.
- Direction tab live bid/ask (2026-12-31, user ask): a strip above the
  chart shows Webull bid / ask, spread and quote time for the same-day
  XSP at-the-money call and put and the call and put nearest $0.80 with
  ask $0.50-1.00 (price filter only, not the bot's pick), plus XSP.
  Polls get_stock_snapshot XSP and get_option_snapshot (strike K to K+9
  calls, K-9 to K puts, 20 symbols) every 10 s while the tab is open,
  9:30-4:00 ET weekdays. SPX has no bid/ask and ES is 10 min delayed, so
  neither is shown.
- Direction tab (2026-12-30) on the XSP Quote Log page: live Webull ES
  front-month 5-min chart from 6 PM the prior evening (10 min delayed),
  overnight high/low, hourly Ichimoku cloud with Tenkan/Kijun, 10:00
  marker, the 10:00 score and its three votes, the same score on the
  latest bar (untested), and the live test count from logged snapshots.
  Refreshes each minute while open; the page declares Webull
  get_futures_bars for it. Display only, never used to trade.
  Since 2026-12-30: ES until 9:30, then live Webull SPX 5-min bars (0
  delay, get_stock_bars, declared); ES and the cloud are shifted into SPX
  terms by the latest shared-bar ES minus SPX gap. Webull SPX has no
  overnight data (night quotes not subscribed), TradingView has no API.
  The score still runs on ES, as tested.
  Hour labels and gridlines on the time axis (every 2 hours, 3 on a
  phone); touch or hover snaps to the nearest 5-min bar and shows its
  open time (ET) and price.
  Rolls to the next session at 6 PM ET (Friday evening to Monday;
  weekends show Friday until Sunday 6 PM); the new overnight line is
  shifted into SPX terms by the last ES minus SPX gap. Holidays are not
  skipped.
  Default view is yesterday and today (prior 6 PM open through now):
  regular hours as SPX in black for both days, ES overnight in grey,
  each piece drawn separately; overnight high/low start at today's 6 PM
  open; cloud drawn from the evening start. A "Today only" button
  switches to one session. Webull SPX bars fetched 400 at a time.
- All-expiry open interest log (started 2026-12-31, forward test only):
  xsp-atm-model/oi_log.py at the 9:45 bot run pulls Webull OI for the next
  5 daily expiries plus the next monthly, 10 strikes either side (252
  contracts, 13 calls), and writes oi-log/oi_<date>.json: calls/puts
  ratio, call wall, put wall, max pain (logged strikes only) per expiry
  and combined. Past OI is not free, so no backtest. Judge at ~40 days.
- Double top / bottom break at 10:00 (2026-12-30, after the user read
  today's ES chart: tops 7471 at 1:15 and 7472 at 7:45, 10:00 below the
  7457 neckline, fell to 7420 by 10:45). ES hourly with overnight, 572
  days, 9 variants (peaks within 0.05/0.1/0.2%, 2/3/4 h apart): top break
  rose 47-55% vs 53.3%, avg -2 to -7 bp, p 0.27-0.89, halves disagree;
  bottom break 51-57%. Slight bearish lean, not a signal. Hourly is
  coarse; a 5-min retest needs Webull bars (180 days). No model change.
- VIX below 20 as buy-vol / sell-market (2026-12-30; SPY + VIX daily
  1993-2026, 8,538 days): SPY 20d after VIX<20 +0.74% (down 34%) vs all
  +0.90%; VIX<13 +0.83% (down 30%); every era positive. Short SPY when
  VIX<20: -5.1%/yr, -85% max drawdown. Same day by prior-close VIX: down
  46.4% vs 47.2% (p 0.49). VIX spot does revert up (VIX<13: +11% in 20d,
  up 67%) but VIXY since 2011 is up only 33% with median -5% (futures
  already price it). Not a trade. No model change.
- Calendar and gap edge search (2026-12-30; SPY open-to-close 1993-2026,
  8,538 days, 20 tests, Bonferroni p<0.0025, both halves and 3 eras):
  passed: monthly opex Friday up 44.6% vs 52.7% (p 0.0017; rises >0.5%
  11% vs 23% in 1993-2017) and last trading day up 43.6% vs 52.8% (p
  0.0004). Walk-forward (setups picked each year on earlier years only):
  down calls right 53.9% vs 46.4% in 2015-2026 (p 0.015) but 46.2% vs
  46.5% in 2022-2026: real once, gone now. Failed: gaps, prior day,
  weekdays, pre-holiday, Fed days, prior VIX 20+ (52.3% both; the
  direction score's VIX vote has no long-run support). opex_friday and
  month_end now logged with "direction". No model change.
- Volume profile (2026-12-30; ES hourly with overnight, 456 days, volume
  spread over each bar's range in 0.25 bins, 70% value area, 12 tests,
  Bonferroni p<0.0042): 10:00 vs prior value area 51.2%, vs prior POC
  51.8%, vs overnight value area 50.2%, vs overnight POC 52.8% (p 0.54),
  overnight vs prior POC 51.9%, inside value lean to POC 47.1%, against
  51.3% always-up; reach of 1 expected move its way 6-8% vs 7-9% the
  other way. Prior POC reached 35% vs 37% at the same distance the other
  way: no magnet. Hourly bars are coarse; tick profile needs FOOTPRINT.
  Not a signal.
- Market profile (2026-12-30; SPY hourly bars from 9:30, 710 days, prior
  day TPO profile, first bar = initial balance, 12 tests, Bonferroni
  p<0.0042): open vs prior value area 48.6%, vs POC 49.3%, outside prior
  range 48.6%, fade open outside value inside range 51.5% (always-up
  51.3%); 10:30 vs value area 52.8%, vs POC 51.0%, first-hour direction
  54.7% (p 0.54; always-up 53.5%); follow first IB break 52.8%, after a
  narrow IB 54.0% (p 0.59; always-up 52.4%). IB holds both sides only 6%
  of days. Open types need 30-min data (60 days free). Not a signal.
- Live ATM IV vs delayed VIX1D (2026-12-26; Webull archive 12/14-12/23,
  48 snapshots 10:00-1:30, forecast of |move| to the close): VIX1D 15 min
  late rank corr +0.61, error 0.748 (leave-one-day-out); VIX1D live +0.61,
  0.747; Webull ATM straddle +0.54, 0.779. VIX1D moved a median 2% in 15
  minutes (80th pct 4%, max 20% on 12/14 12:30). ATM straddle vs VIX1D
  move fell from 0.84x at 10:00 to 0.50x at 1:30. Keep VIX1D; Webull does
  not carry VIX1D. Retest on a fast-volatility day. The paper bot warns
  (context only) when live ATM vol rises 10%+ or falls 25%+ between
  checks (config vol_warn_rise / vol_warn_fall); warnings show on the
  Paper bot tab.
- Paper trading bot (2026-12-26): portfolio-model/trading-bot/
  (paper_bot.py, config.json, README.md). Paper only, never sends an
  order. Rules = the current XSP rules. Ledger in trading-bot/ledger.json
  (not committed). Replay 12/14-12/23 on real 1-minute prices: with the
  UPSIDE filter 1 trade, -$83; without it 6 trades, 3 wins, +$157 (too few
  to judge). Runs on weekday routines bound to this session: trade
  checks at 9:45, 10:00, 10:30, 11:00, 11:30; log-only checks at 12:30
  and 2:30 (no new trades, they mark open trades and log real prices for
  the February entry-time retest); 4:10 PM settle, scorecard and archive
  (Fridays add a weekly review). Separate tasks cannot get Webull through the tools, so
  the old 4:23 PM archive task is turned off (2026-12-26).
  Paper bot tab (2026-12-26) on the XSP Quote Log page
  (https://claude.ai/artifact/TxFpYgXUtituqcCqxMiewo), collection
  paper_trades: after each tick or settle run `paper_bot.py dbrows` and
  write trading-bot/output/db_rows.json with db_write set (ifVersion for
  existing docs). Rows with test true (the 12/22 replay) do not count
  toward month stops or the 2-contract step.
  Daily scorecard (standing approval, 2026-12-26): after each close,
  save one line here without asking: date, model verdicts and edge at
  9:45/10:00 for call and put, what each did (peak multiple, close
  value), right / wrong / skipped a winner, paper P&L. Anything bigger
  (rule changes, new notes) is still shown first and saved on approval.
  Scorecard lines:
  - 2026-12-28 (XSP 739.50 open, 737.91-742.26, close 741.90, VIX1D 9.3
    to 7.7-9.2): 9:47 call 740 $0.69 NO UPSIDE (edge -25%, 22%) peaked 3.26x,
    closed $1.90, skipped a winner; put 737 $0.75 NO UPSIDE (-4%, 30%) peak
    0.92x, $0, right. 10:06 put 738 $0.62 UPSIDE (+14%, 37%) peak 0.94x, $0,
    wrong (paper buy -$62.65); call 740 $0.64 NO UPSIDE (-7%, 27%) peak 3.52x,
    skipped a winner. Shadow 740 call (any qualifying) hit $2.07 at 14:32,
    +$136.70. 11:35 call 740 UPSIDE peak 3.26x (logged only). Paper day
    -$62.65, month -$62.65; shadow +$136.70.
  - 2026-12-29 (XSP open 740.69, 737.67-741.80, close 739.34, VIX1D 6.95
    to 9.55; calls only from today): 9:51 no UPSIDE, shadow call 742 $0.60
    peak 1.37x, $0. 10:35 put 740 $0.57 UPSIDE (+19%, 37%) skipped by calls
    only, peaked 4.07x at 13:44, closed $0.66: skipped a winner (+200% hit).
    11:04 put 740 $0.90 UPSIDE (+22%) skipped, peak 2.58x, $0.66. 11:35
    call 739 $0.93 UPSIDE (+10%, 23%) paper buy, peak 1.45x at 11:47,
    settled $0.34, wrong (-$60.30). 14:34 call 738 $0.52 UPSIDE peak 3.46x,
    closed $1.34 (logged only). Paper day -$60.30, month -$122.95; shadow
    -$60.65 (total +$76.05). One day: no rule change.
  - 2026-12-30 (XSP open 739.73, 730.06-740.17, close 733.14; direction
    score 0, ES above the overnight low at 10:00, broke it by 10:30): no
    paper buy, no UPSIDE call in the window. Puts all ran: 10:07 put 739
    $0.88 UPSIDE skipped by calls only, peaked 10.1x, closed $5.86; 11:04
    put 736 $0.72 UPSIDE 8.5x; 11:35 put 735 $0.80 UPSIDE 6.1x: skipped
    winners. Calls 741-736 peaked 0.7-1.3x, $0: NO UPSIDE right. 14:34
    call 731 $0.52 UPSIDE 5.4x (logged only). Shadow call 741 $0.61 peak
    1.0x, $0, -$61.65 (total +$14.40). Paper day $0, month -$122.95. Side
    switch count (first UPSIDE per side per day, 9:45-11:45, since 12/14):
    puts 4, 2 hit +200%, avg +$34.95; calls 2, 1 hit, avg +$38.20; no rule
    met (15 needed). One day: no rule change.
  - 2026-12-31 (XSP open 731.44, 721.79-732.26, close 726.56, VIX1D 11.2
    to 17.3; direction score -1 down lean from 11:35): no paper buy, no
    UPSIDE call in the window. Morning puts all NO UPSIDE and all ran:
    9:47 put 726 $0.91 (edge -40%, 19%) peaked 4.7x, 10:07 put 727 $0.82
    (-12%) 6.5x, 10:35 put 725 (-9%) 4.0x, 11:04 put 724 (+6%) 3.1x:
    skipped winners. Calls 9:47-11:04 NO UPSIDE peaked 0.9-1.1x, $0: right.
    11:35 put 723 $0.94 UPSIDE (+14%, 36%) peak 2.0x, $0: wrong (skipped by
    calls only). 12:31 call 725 $0.61 UPSIDE peak 3.3x, closed $1.56 (logged
    only); 12:31 put 722 and 14:34 put 724 UPSIDE, $0. Shadow call 732 $0.86
    peak 1.4x, $0, -$86.65 (total -$72.25). Late fade: no trade (1.46
    sigma). Paper day $0, month -$122.95. Side switch count: puts 5, 2 hit
    +200%, avg +$9.03; calls 2, 1 hit, avg +$38.20; no rule met.
- Overnight high/low break 9:30-10:00 (2026-12-31, user /goal; option
  nearest $0.80 at 10:00, +200% or close, VIX1D-priced at 10:00
  richness, fees, $0.02 fill rule). Break alone (ES hourly, 587 days):
  low break put -$15.6 vs -$17.9 other days, high break call -$33.8 vs
  -$24.3, up 10:00-close 51%/56% vs 53%: no edge. Still beyond at 10:00:
  below ON low put +$9.5 vs -$21.3 (77 days, p 0.03, halves -7/+24), up
  42% vs 55%; above ON high call -$31.6 vs -$26.6 (121), no edge;
  reclaims (back inside by 10:00) lost both sides (put -$33.1). Exact
  window, SPY 5-min Jul-Dec 2026 (122 days): held below put +$60 (15,
  60% hit), held above call -$2.4 vs -$37.9 (23). Real Webull archive
  12/14-12/29: held-high calls 3 of 4 won (+$88 avg), held-low put 1 of
  1 (+$163), reclaim days lost both sides. 16 groups, none passes
  Bonferroni; the put lean is the existing below_on_low_10 hint, recent
  era only. 10:00 check misses later breaks (12/30 broke the low about
  10:30). No rule change; flags already logged in open30 and the
  direction score; retest at about 60 snapshot days.
- Wins larger than losses (user, 2026-12-31): the +200% rule makes each
  win about +$159 and each loss at most about -$81 on a $0.80 option, so
  break-even is about a 34% hit rate. Asymmetry is not enough by itself:
  rich morning prices pull the hit rate below that (backtest 10:00 puts
  25%, calls 20%; real archive calls 43%, puts 20%). The 30-day review
  reports per side: average win, average loss, the break-even hit rate
  they imply, and the real hit rate.
- Last 30 minutes (2026-12-31, user /goal): real Webull 3:30 ATM prices
  sit near VIX1D (calls 0.39, puts 0.34 of a 1-sd 30-min move; straddle
  0.92x VIX1D vs 1.35-1.53x in the morning). Straddle at 3:30: +$8 a day
  2 years, halves +$18/-$2, 2026 late move 0.71 of sigma vs 0.74 price:
  no edge now. Late fade (option against the 10:30-3:30 move, ATM at
  3:30, +200% or close, fees): every day +$9 (692); walk-forward biggest
  40% mornings +$19 (236, se 7, halves +21/+17, 2026 +18; +$13 at 15%
  richer; without top 10 days +$4); 5-min Jul-Dec 2026 +$15 (52, 23% hit
  +200%), biggest 20% +$24 (25); follow side -$0. Fade rate 55.5% (p
  0.004), 2024 47%, 2025 60%, 2026 58%. 13 last-30-min ideas: only the
  big-move fade passes Bonferroni (59.6%, p 0.0017); month end, quarter
  end, opex, Fridays, VIX1D level, continuing 2:30-3:30 all chance. Real
  archive 11 days -$16 (big days +$2, n5). Corrects the 12/16 "-12% a
  trade" (priced too rich). Candidate only.
  Late-fade shadow book (user, 2026-12-31): paper_bot.py latefade at 3:30
  PM weekdays (routine trig_012Hd6vcgvyYFn8S3HEthWqw, paper-bot-run Late
  fade section), config latefade min_move_sigma 2.45 (60th percentile, 2
  years), ATM option against the move at the real ask, 3x sell or expiry,
  rows type latefade / latefade_skip on the Shadow tab. Log only, never
  emailed, never in the paper account. Judge at the February review
  (about 12 signals): average, win rate, +200% hits, halves, without the
  best day.
  First run 2026-12-31: no trade (10:30 728.28 to 3:32 726.07, -2.21
  pts, 1.46 sigma at VIX1D 17.3, under 2.45). It trades on about 4 days
  in 10, roughly 2 a week. 12/30 would have qualified (about -6 pts, 4.8
  sigma): 732 call $0.12, settled $1.14.
- Video set 15 (2027-01-01): Kwaant "7 steps to find an edge" (method
  already in our standards: reason, clean data, walk-forward, deflated
  Sharpe, PBO, costs, peer asset). Its example, buy NQ up 1% by 3:30 and
  above the 20-bar average, sell 4:00: QQQ hourly 2 years up 1%+ (149
  days) continued 44%, last 30 min avg -0.042% vs +0.005% all days; SPY
  (78) 41%, -0.041%; down 1%+ days continued 45% both. Big days fade into
  the close, same as the late-fade test. No change.
- Videos reviewed (Quant Finance From Scratch), skip when re-sent: stop
  loss, Kalman filter, vanna exposure, strategy (Markowitz), linear
  regression, put-call parity, Ito's lemma, mean reversion, vol targeting,
  volatility smile, gamma exposure, Kelly, PCA, GARCH, binomial model,
  Markov chains, hidden Markov models, market makers.
- Tested 2026-11-07 and not adopted (do not re-test without a new reason):
  - Rotation: hold SPY (or GLD), switch to SCO on a +5 alert, back after the
    take-profit. 3 years: +109% vs +75% SPY alone; +156% vs +104% GLD alone.
  - After the SCO take-profit, buy GLD for the rest of the week: added +1.05%
    on average (16 of 24 alerts hit the take-profit early).
  - Rejected: KOLD on +5 (worst week -38%); SVXY on positive weeks (+0.58%
    since 2018, worst -20%); GLD as a trade (44% won since 2021); SPY on +5
    (t-stat 0.95); any rule on Difference between 0 and -5 (no edge).
  - $5,000 per SCO alert, last 3 years: 5 trades, +$1,225.
- VIX ETFs, tested 2026-11-07 (not yet alerts):
  - Never buy long-VIX ETFs (VIXY, VXX, UVXY, UVIX, VIXM): they lose in every
    Difference bucket and decay 18% to 82% a year.
  - Inverse VIX ETFs work only after fear starts easing, never after a spike.
    Signal "Difference negative and VIX 20 or above", Friday close to Friday close:
    SVIX (since 2022) won 81% of 43, avg +4.35%, worst week -12%;
    SVXY (since Mar 2018) won 72% of 88, avg +1.27%, worst week -18.4%;
    SVOL (since 2021) won 71% of 51, avg +1.11%, walk-forward 73%, worst week -6.1%.
  - The same signal does not work for stock ETFs since 2010 (SSO, UPRO, SPY won
    55-56% vs 58% normal; walk-forward fails). SVIX's 81% is partly a 2022-2026
    effect. SVOL is the preferred way to take it; SVIX is watch-only.
  - Crash risk: SVIX fell 39% and SVXY 21% in one day (2024-08-05). Size small,
    never on margin.
  - On Difference -5 or less (since 2010, 46 trades): SSO (2x S&P 500) won 67%,
    avg +1.70%, walk-forward 67%, worst week -13.2%; with a +1% take profit it
    won 83%, avg +1.25%. Same odds as SPY at about twice the payoff.
  - JEPI after +5 weeks won 11 of 13, avg +1.53%, worst week -0.6%: watch only,
    too few trades.
  - SVOL and SSO added as trade alerts on 2026-11-07.

## Standards for any new signal or rule

- Test against the normal week, not against zero, and check both halves of the
  sample. Say how many variants were tried: a 2026-11-07 scan of 574 tests found
  about as many "significant" results as chance would.
- Pick thresholds walk-forward before calling anything an edge.
- Use tradable ETFs for results, not continuous futures series (roll jumps).
- Yahoo VIX opens are unreliable in 2008 and 2009: start Difference studies in 2010.
- SVXY changed from -1x to -0.5x in Feb 2018: use only data after that.
- Say plainly when a result is weak. Never present in-sample results as a forecast.

## Keeping this memory current

At the end of a session that changed rules, ran new tests or opened or closed a
live trade, run the `reflect` skill (`.claude/skills/reflect/`). It reviews the
session, shows the exact edits to this file and any new skills, and saves only
what the user approves.

## Writing rules for anything the user reads

No em dashes and no exclamation points. Plain, direct sentences. Lead with the
answer and the numbers.

## Working with the user

- Short instructions ("run it on xsp", "approve") mean: carry it through to
  the script, the scheduled task, this file (after approval) and the Mac zip.
- Every alert gives a verdict first: SKIP with the reason, or the exact price
  to accept. Say plainly when a trade makes no sense.
- "approve" covers only the edit just shown. Ask again for anything older.
- A strategy the user calls separate gets its own folder, settings, output
  and scheduled task, and is never merged into the VIX model.
- "No edge" is an acceptable answer: say it plainly with the numbers. When
  real prices contradict an earlier result, say the earlier result was wrong.
- Dated screenshots ("11/30/26: ...") are live quotes to analyse now: use the
  xsp-quote-check skill.
- If the user's pictures are not there yet, run the day's checks anyway and
  score the pictures as soon as they arrive (uploads can lag the message).
  On Yahoo rate-limit days the user's screenshots are the only real quotes.
- Email only trade suggestions (asked 2026-12-11), to ijafri308@gmail.com,
  catherinejsidoti@gmail.com (added 2026-12-22) and caseanalytica@gmail.com: a specific option or spread to place, with
  the price limit, the exit and the size. No email for no-trade results,
  research, memory changes or anything else. If a send fails, say so.
  Paper bot alerts (2026-12-26) go only to ijafri308@gmail.com and
  caseanalytica@gmail.com: a
  paper buy, a target hit, and the day's result when a trade closed
  (paper-bot-run skill). Nothing else from the bot is emailed.
- The user sends real-time XSP same-day chain screenshots at about 9:45
  and 10:00 AM ET. Score each at once with the xsp-quote-check skill.
  Scheduled alerts go only to the account owner; the
  user can forward them with a Gmail filter.
- If the session starts in a new container, rebuild portfolio-model/venv
  first; the Mac-folder zip copy lives only in the scratchpad and is lost.
  Rebuild it from the branch (layout: top-level CLAUDE.md with paths
  prefixed portfolio-model-code/, .claude/skills, and the full folder in
  portfolio-model-code/):
  F="<scratchpad>/maczip/Portfolio model ai"; mkdir -p "$F/portfolio-model-code"
  git archive HEAD . | tar -x -C "$F/portfolio-model-code"
  sed 's#^- `main.py`: entry point#- `portfolio-model-code/main.py`: entry point#' CLAUDE.md > "$F/CLAUDE.md"
  mkdir -p "$F/.claude" && cp -r .claude/skills "$F/.claude/"; then zip the
  folder and send it with SendUserFile.
  Send the zip only after the command that rebuilds it has finished, never
  in the same parallel batch (12/22 sent a stale copy that way).
- "Save", "save note", "save to memory", "save and build", "approve
  and save", "approve all", "approve both", "both" and "do both" mean
  write the change now, commit, push and refresh the Mac zip; no second
  preview is needed.
- When the user says picks were wrong, run the xsp-postmortem skill: own
  the miss with numbers, separate skipped winners from losing picks, and
  propose fixes. Direction has no free-data edge (2026-12-16 notes);
  improve pricing and sizing instead of forecasting direction.
- XSP option buys (user, 2026-12-19): recommend single calls or puts
  only, never spreads. Hold each one until the +200% sell fills or it
  expires at the close (cash-settled: its value in the money, $0 out
  of it). No stops, no midday exits; risk is set by size (about 3%).
- Account tracker (2026-12-20): https://claude.ai/artifact/PPc6PpSJWGCTU4qd8udved,
  collections account (doc settings: start_balance, start_date) and trades
  (date, option, buy, sell or null if open, qty, fees). Read it with
  ArtifactData before stating balance, the month's stop status or contract
  count; if it is empty, say so and ask for numbers, never assume them.
  The database is read and written with ArtifactData or, where that is
  gone, the claude-artifacts db tools (db_get, db_list, db_write). When
  the user reports a fill, write it to trades at once (date, option, buy,
  sell, qty, fees, net, buy time, the signal at scoring, how it exited),
  read it back, then give the month's total and stop status.
- A /goal that only the user's input can meet (an account balance, a
  screenshot, a choice): say so once, name what is needed and that
  /goal clear ends it, then stop. Do not re-check or repeat the message.

## Running it

    python3 -m venv venv
    venv/bin/pip install pandas numpy yfinance scipy openpyxl
    venv/bin/python main.py --refresh

`--refresh` downloads fresh prices and updates the cache.
