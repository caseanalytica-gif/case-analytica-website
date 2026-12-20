# XSP same-day option archive

Real 1-minute prices for XSP options on their expiry day, from the Webull
connector (zero delay). Webull keeps an expired contract queryable for about
one week, so each day is saved after the close or it is lost.

- One file per expiry: `xsp_0dte_<date>.csv.gz`, columns time_utc, symbol,
  side (C/P), strike, open, high, low, close, volume. A bar exists only
  for a minute with a trade, so quiet minutes are missing.
- Strikes: every whole strike from the day's low minus 3 to its high plus 3,
  calls and puts.
- `archive.py plan` lists the symbols to fetch; `archive.py build` turns the
  saved get_option_bars results into the day's file. See its docstring.
- Backfill 2026-12-14 to 12-18 (taken 2026-12-20): full 9:30-4:00 session
  for every contract; some overnight (Cboe global hours) bars were cut off
  by the 400-bar request limit, and earlier days' bars are kept where
  returned. From 12/21 the request window is 13:00-21:15 UTC.
- 12/11 and earlier were already gone when the archive started.
- Trade prices, not bid/ask: a bar's high is a trade, so test exits with the
  $0.02 fill rule as before.
