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
