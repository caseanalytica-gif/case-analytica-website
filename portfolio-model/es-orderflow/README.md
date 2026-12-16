# ES futures order flow test

Research only, separate from the VIX model and the XSP model. It has its own
settings (`config.json`) and output (`output/`), and no alert or scheduled task.

## Question

Does who is aggressing in ES futures (buyers lifting the offer vs sellers
hitting the bid) from 8:30 to 9:30 and 9:30 to 10:00 ET say which way the S&P
goes from 10:00 to the 4:00 close, well enough to pick the side of a same-day
XSP option? Every free direction signal tested so far was at chance; order flow
is the main input left with a known link to same-day direction.

## Data

Databento, dataset GLBX.MDP3 (CME), symbol ES.v.0 (front month by volume):
- `trades` for the two windows each day: every trade with its size and the
  aggressor side as CME reports it (B = buyer aggressed, A = seller aggressed).
- `ohlcv-1m` for the 10:00 and 4:00 prices.

The key is a network secret on the environment (host hist.databento.com,
basic auth: the key as the username, empty password), or DATABENTO_API_KEY.

## Run

```bash
../venv/bin/pip install databento
../venv/bin/python es_orderflow.py --cost
../venv/bin/python es_orderflow.py --download
../venv/bin/python es_orderflow.py --test
```

`--cost` prices the request from sampled days and spends nothing. `--download`
refuses anything over `max_cost_usd` (default $10) and caches per day in
`output/cache/` (not committed), so a rerun only fetches missing days.

## Test

Features at 10:00: aggressor imbalance (buy - sell) / (buy + sell) for each
window, the same for trades of 20+ contracts, and the 9:30-10:00 price move as
the comparison. Top and bottom 20% use thresholds from the previous 120 days
only. Reported per variant: hit rate vs the normal day, both halves, average
move in XSP points, p-values, the count of variants, flow against price
(divergence), and the correlation of flow with the price move. Adopt nothing
unless it passes the standards in `portfolio-model/CLAUDE.md`.
