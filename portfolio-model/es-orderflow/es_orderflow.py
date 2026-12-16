"""ES futures order flow test (separate from the VIX and XSP models).

Question: does who is aggressing in ES futures from 9:30 to 10:00 ET (and in the
hour before the open) say which way the S&P goes from 10:00 to the 4:00 close,
well enough to pick the side of a same-day XSP option?

Steps (each needs the Databento key, sent by the network proxy or set in
DATABENTO_API_KEY):
  python es_orderflow.py --cost        price the downloads, spend nothing
  python es_orderflow.py --download    download (only if under max_cost_usd)
  python es_orderflow.py --test        run the test on the cached data

Standards (portfolio-model/CLAUDE.md): one signal per day, thresholds from
earlier days only (walk-forward), both halves, every variant counted, average
move as well as hit rate, compared with the normal day.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE / "config.json").read_text())
CACHE = BASE / "output" / "cache"
ET = ZoneInfo("America/New_York")


def client():
    import databento as db
    # With a network secret the proxy replaces this placeholder with the real key.
    return db.Historical(os.environ.get("DATABENTO_API_KEY") or "db-placeholder-key-set-by-proxy0")


def trading_days() -> list[date]:
    end = CFG["end"] or (datetime.now(ET).date() - timedelta(days=1)).isoformat()
    days = pd.bdate_range(CFG["start"], end)
    try:
        import pandas_market_calendars  # noqa: F401  (optional)
    except ImportError:
        pass
    return [d.date() for d in days]


def window_utc(d: date, hhmm_a: str, hhmm_b: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    a = datetime.combine(d, time.fromisoformat(hhmm_a), ET)
    b = datetime.combine(d, time.fromisoformat(hhmm_b), ET)
    return pd.Timestamp(a).tz_convert("UTC"), pd.Timestamp(b).tz_convert("UTC")


def cost() -> float:
    c, days = client(), trading_days()
    step = max(1, len(days) // CFG["cost_sample_days"])
    sample = days[::step][: CFG["cost_sample_days"]]
    per_day = []
    for d in sample:
        tot = 0.0
        for a, b in CFG["windows_et"].values():
            s, e = window_utc(d, a, b)
            tot += c.metadata.get_cost(dataset=CFG["dataset"], symbols=[CFG["symbol"]], stype_in=CFG["stype_in"],
                                       schema="trades", start=s, end=e)
        per_day.append(tot)
    trades = float(np.mean(per_day)) * len(days)
    s, _ = window_utc(days[0], "00:00", "00:01")
    _, e = window_utc(days[-1], "23:59", "23:59")
    bars = c.metadata.get_cost(dataset=CFG["dataset"], symbols=[CFG["symbol"]], stype_in=CFG["stype_in"],
                               schema="ohlcv-1m", start=s, end=e + pd.Timedelta(minutes=1))
    total = trades + bars
    print(f"{len(days)} weekdays {days[0]} to {days[-1]}. Estimated cost: trades windows ${trades:.2f} "
          f"(from {len(sample)} sampled days, ${np.mean(per_day):.4f}/day), 1-minute bars ${bars:.2f}, "
          f"total ${total:.2f}. Cap ${CFG['max_cost_usd']:.2f}.")
    return total


def download() -> None:
    total = cost()
    if total > CFG["max_cost_usd"]:
        sys.exit(f"Not downloading: ${total:.2f} is over the ${CFG['max_cost_usd']:.2f} cap in config.json.")
    c, days = client(), trading_days()
    CACHE.mkdir(parents=True, exist_ok=True)
    bars_f = CACHE / "ohlcv_1m.pkl"
    if not bars_f.exists():
        s, _ = window_utc(days[0], "00:00", "00:01")
        _, e = window_utc(days[-1], "23:59", "23:59")
        b = c.timeseries.get_range(dataset=CFG["dataset"], symbols=[CFG["symbol"]], stype_in=CFG["stype_in"],
                                   schema="ohlcv-1m", start=s, end=e + pd.Timedelta(minutes=1)).to_df()
        b.to_pickle(bars_f)
    for d in days:
        f = CACHE / f"trades_{d.isoformat()}.pkl"
        if f.exists():
            continue
        parts = []
        for name, (a, bb) in CFG["windows_et"].items():
            s, e = window_utc(d, a, bb)
            try:
                t = c.timeseries.get_range(dataset=CFG["dataset"], symbols=[CFG["symbol"]], stype_in=CFG["stype_in"],
                                           schema="trades", start=s, end=e).to_df()
            except Exception as ex:  # holiday or no data
                print(f"{d} {name}: {ex}")
                continue
            if len(t):
                parts.append(t[["price", "size", "side"]].assign(window=name))
        pd.concat(parts).to_pickle(f) if parts else pd.DataFrame().to_pickle(f)
    print(f"Cached {len(list(CACHE.glob('trades_*.pkl')))} days in {CACHE}")


def features(t: pd.DataFrame, big: int) -> dict:
    """Aggressor imbalance per window. Databento trades: side B = buyer aggressed, A = seller aggressed."""
    out = {}
    for name in CFG["windows_et"]:
        w = t[t.window == name]
        buy = float(w.loc[w.side == "B", "size"].sum()); sell = float(w.loc[w.side == "A", "size"].sum())
        bw = w[w["size"] >= big]
        bbuy = float(bw.loc[bw.side == "B", "size"].sum()); bsell = float(bw.loc[bw.side == "A", "size"].sum())
        out[f"{name}_imb"] = (buy - sell) / (buy + sell) if buy + sell else np.nan
        out[f"{name}_big_imb"] = (bbuy - bsell) / (bbuy + bsell) if bbuy + bsell else np.nan
        out[f"{name}_vol"] = buy + sell
        out[f"{name}_move"] = float(w.price.iloc[-1] / w.price.iloc[0] - 1) if len(w) > 1 else np.nan
    return out


def build_table() -> pd.DataFrame:
    bars = pd.read_pickle(CACHE / "ohlcv_1m.pkl")
    bars.index = bars.index.tz_convert(ET)
    rows = []
    for f in sorted(CACHE.glob("trades_*.pkl")):
        t = pd.read_pickle(f)
        if t.empty:
            continue
        d = date.fromisoformat(f.stem.split("_")[1])
        day = bars[bars.index.date == d]
        at = lambda hhmm: day[day.index.time <= time.fromisoformat(hhmm)].close  # noqa: E731
        p10, p16 = at(CFG["decision_time_et"]), at(CFG["close_time_et"])
        if p10.empty or p16.empty:
            continue
        r = dict(day=d, **features(t, CFG["big_trade_contracts"]))
        r["ret"] = float(p16.iloc[-1] / p10.iloc[-1] - 1)
        r["pts_xsp"] = float(p16.iloc[-1] - p10.iloc[-1]) / 10
        rows.append(r)
    return pd.DataFrame(rows).set_index("day")


def test() -> None:
    from scipy.stats import binomtest, mannwhitneyu
    T = build_table()
    n_look = CFG["lookback_days_for_quintiles"]
    base_up = (T.ret > 0).mean()
    print(f"{len(T)} days {T.index.min()} to {T.index.max()}. 10:00 to close up {base_up*100:.1f}%, avg {T.pts_xsp.mean():+.2f} XSP pts")
    feats = [c for c in T.columns if c.endswith("_imb")] + ["open30_move"]
    rows = []
    for fcol in feats:
        x = T[fcol]
        lo = x.rolling(n_look, min_periods=n_look).quantile(0.2).shift(1)
        hi = x.rolling(n_look, min_periods=n_look).quantile(0.8).shift(1)
        for lab, m, want_up in (("top 20%", x >= hi, True), ("bottom 20%", x <= lo, False)):
            g = T[m & lo.notna()]
            if len(g) < 20:
                continue
            right = (g.ret > 0) if want_up else (g.ret < 0)
            b = base_up if want_up else 1 - base_up
            hh = len(g) // 2
            rest = T[~m & lo.notna()]
            rows.append((fcol, lab, len(g), right.mean() * 100, right.iloc[:hh].mean() * 100, right.iloc[hh:].mean() * 100,
                         b * 100, g.pts_xsp.mean(), binomtest(int(right.sum()), len(g), b).pvalue,
                         mannwhitneyu(g.ret, rest.ret).pvalue))
    print(f"{len(rows)} variants; about {len(rows)*0.05:.1f} expected at p<0.05 by chance")
    print(f"{'feature':18s} {'group':10s} {'n':>4s} {'right':>6s} {'h1':>4s} {'h2':>4s} {'normal':>6s} {'avg pts':>8s} {'p':>6s} {'p move':>6s}")
    for r in rows:
        print(f"{r[0]:18s} {r[1]:10s} {r[2]:4d} {r[3]:5.0f}% {r[4]:3.0f}% {r[5]:3.0f}% {r[6]:5.0f}% {r[7]:+8.2f} {r[8]:6.3f} {r[9]:6.3f}")
    # Does flow add anything once the price move is known? Flow against the price move.
    x, mv = T["open30_imb"], T["open30_move"]
    for lab, m in (("buying while price fell", (x > 0) & (mv < 0)), ("selling while price rose", (x < 0) & (mv > 0))):
        g = T[m]
        if len(g) >= 20:
            print(f"Divergence, {lab}: n{len(g)}, up {(g.ret>0).mean()*100:.0f}% vs {base_up*100:.0f}%, avg {g.pts_xsp.mean():+.2f} XSP pts")
    print("Correlation of open30 flow with the open30 price move:", round(float(x.corr(mv)), 2))
    T.to_csv(BASE / "output" / "es_orderflow_table.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--cost", action="store_true")
    g.add_argument("--download", action="store_true")
    g.add_argument("--test", action="store_true")
    a = ap.parse_args()
    cost() if a.cost else download() if a.download else test()
