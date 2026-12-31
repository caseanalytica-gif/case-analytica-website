# XSP paper trading bot

Paper only. Nothing here sends an order to Webull or anywhere else; every
fill is simulated and written to `ledger.json` (not committed).

Rules (from `portfolio-model/CLAUDE.md`, edit `config.json`):
- Buy one same-day XSP option between 9:45 and 11:30 ET when the model's
  verdict for it is UPSIDE and its ask is $0.50-1.00. Call when both qualify.
- Fill at the ask. Rest a sell limit at 3x the fill (+200%); otherwise hold
  to expiry. No stops. $0.65 a contract each way.
- One trade a day. Month stops at -$400, or after +$300 once the month falls
  to half its peak. 2 contracts once the paper account has netted $1,500.

Live use, after each scored snapshot (`xsp-atm-model/atm_model.py --quotes`):

    python3 paper_bot.py tick ../xsp-atm-model/output/quote_log_row.json
    python3 paper_bot.py settle 2026-12-28 734.12     # after the close
    python3 paper_bot.py report
    python3 paper_bot.py dbrows   # rows for the Quote Log page's Paper bot tab

Replay on real prices (quote log export + `option-archive/` 1-minute bars):

    python3 paper_bot.py replay QUOTES_EXPORT.txt ../option-archive [--any-verdict]

Each tick compares live ATM vol (from the snapshot's straddle) with the
previous check that day; a rise of 10%+ or a fall of 25%+ adds a
"Volatility moving fast" warning (VIX1D may be stale). Context only.

A target counts as hit when a 1-minute bar's high reaches it, which slightly
flatters fills; a trade not hit is valued at the last bar before 4:00 PM.

Durability: `paper_bot.py restore EXPORT` rebuilds a missing ledger from a
db_list export of the page's paper_trades. Shadow trades (type "shadow")
record the same rules without the UPSIDE filter, for comparison only.

## Marking and target fills (2026-12-28)

`tick --chain /tmp/webull_chain.csv` marks open trades from the full chain, so
a trade that has drifted far from the money is still marked (the snapshot's
chain_near holds only the 7 strikes nearest XSP). `hits BARS.json [...]` reads
Webull 1-minute bars and closes any open trade or shadow trade whose high
reached the target plus $0.02 after entry, at the target.

## Calls only (2026-12-29)

Paper trades buy calls only (config `sides`). Shadow trades still take the
first qualifying call or put, so puts stay measured for the February review.

## Late fade, 3:30 PM (2026-12-31)

`latefade DATE HH:MM XSP XSP_1030 VIX1D --chain CSV` is a second log-only
book. When the 10:30-3:30 move is at least config `latefade.min_move_sigma`
(2.45) times the 30-minute VIX1D move, it buys the ATM option against the
move at the real ask, rests a 3x sell and otherwise holds to expiry. `hits`
and `settle` close it with the others; `dbrows` writes type "latefade" and
"latefade_skip" rows, shown on the page's Shadow tab. It never counts toward
the paper account, month stops or contract size. Tested 2026-12-31: +$19 a
trade on 2 years hourly, +$15 on 5-minute bars, -$16 on 11 real archive days.
