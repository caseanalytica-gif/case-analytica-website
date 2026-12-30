"""XSP same-day ATM call and put check, run at 10:00 and 11:00 ET.

Separate from the VIX model: own settings (config.json here), own output
(output/), touches nothing else.

What it does at run time:
1. Live XSP and VIX1D (1-minute prices) and the real bid/ask for today's XSP
   expiry at the strike nearest XSP, from Yahoo (about 15 minutes delayed, so
   everything is priced as of that moment). Hours left to the close.
2. If the chain is unavailable, the price falls back to the video's formulas:
     M (expected move, 1 std dev) = S x IV x sqrt(hours left / 1638)
     ATM call ~ ATM put ~ 0.4 x M, straddle ~ 0.8 x M (break-even move)
   and Black-Scholes at the nearest $1 strike with the same IV, plus greeks.
3. Fair price: the average payout the option would have had on past days,
   using how far the index actually moved to the close per unit of VIX1D-implied
   move (2 years of hourly data, 10:30 and 11:30 entries), in the same bucket
   (VIX above or below 20, market up or down since the open), scaled to today.
4. Verdict per option: UPSIDE only if fair beats the market price by the
   minimum edge plus fees, judged against the ask (what you would pay).
   Otherwise NO UPSIDE. No upside is the normal answer.

    ../venv/bin/python atm_model.py            # live run
    ../venv/bin/python atm_model.py --backtest # walk-forward test of the verdict
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yfinance as yf
from scipy.stats import norm

BASE = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")
CFG = json.loads((BASE / "config.json").read_text())
HPY = CFG["trading_hours_per_year"]
VHPY = CFG["vix1d_hours_per_year"]  # VIX1D scale that matches real 0DTE quotes
CAL_HPY = 8760  # calendar hours, the convention broker IVs use


def _dl(sym, **kw):
    d = yf.download(sym, auto_adjust=False, progress=False, **kw)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    if d.index.tz is not None:
        d.index = d.index.tz_convert(ET)
    return d


def bs(S, K, sig, h):
    """Black-Scholes (r = 0) for h trading hours left. Prices per share of XSP."""
    T = h / HPY
    st = sig * math.sqrt(T)
    d1 = (math.log(S / K) + 0.5 * st ** 2) / st
    d2 = d1 - st
    call = S * norm.cdf(d1) - K * norm.cdf(d2)
    put = K * norm.cdf(-d2) - S * norm.cdf(-d1)
    pdf = norm.pdf(d1)
    theta_hr = -S * pdf * sig / (2 * math.sqrt(T)) / HPY
    return {
        "call": call, "put": put,
        "call_delta": norm.cdf(d1), "put_delta": norm.cdf(d1) - 1,
        "gamma": pdf / (S * st), "vega_per_pt": S * pdf * math.sqrt(T) / 100,
        "theta_per_hour": theta_hr,
    }


def history() -> pd.DataFrame:
    """Past days: move to close per unit of live VIX1D-implied move, at 10:30 and 11:30."""
    s = _dl("^GSPC", period=CFG["history_period"], interval="1h")
    v = _dl("^VIX1D", period=CFG["history_period"], interval="1h")
    d = _dl("^VIX", start="2022-06-01")
    d.index = pd.to_datetime(d.index).date
    vix_close = d["Close"]
    rows = []
    for day, g in s.groupby(s.index.date):
        if g.index[-1].hour < 15:
            continue
        prev = vix_close[vix_close.index < day]
        if not len(prev):
            continue
        gv = v[v.index.date == day]
        h930 = first_hour_ratio(g, gv, day)
        if h930 is not None:
            HEAT_HIST[day] = h930
        op, cl = float(g.Open.iloc[0]), float(g.Close.iloc[-1])
        for hh in (10, 11):
            t = pd.Timestamp(day).tz_localize(ET) + pd.Timedelta(hours=hh, minutes=30)
            if t not in g.index or t not in gv.index:
                continue
            S = float(g.Open[t])
            h = 15.5 - hh
            sig = float(gv.Open[t]) / 100 * math.sqrt(h / HPY)
            after = g[g.index >= t]
            # path to the close, bar by bar: high and low in units of the implied move,
            # and hours left when each bar ends (for a take-profit exit)
            path = [((float(r.High) / S - 1) / sig, (float(r.Low) / S - 1) / sig,
                     max(15.5 - (ts.hour + ts.minute / 60) - 0.5, 0.0))
                    for ts, r in after.iterrows()]
            rows.append({"day": day, "hour": hh, "z": (cl / S - 1) / sig, "sig": sig,
                         "vix_prev": float(prev.iloc[-1]), "morning_up": S >= op, "path": path})
    return pd.DataFrame(rows)


HEAT_HIST = {}  # day -> first-hour range ratio, filled by history()


def first_hour_ratio(g, gv, day):
    """9:30-10:30 range of the S&P 500 (hourly bar) as a multiple of the one-hour move VIX1D
    implied at 9:30. None when the bars are missing."""
    t0 = pd.Timestamp(day).tz_localize(ET) + pd.Timedelta(hours=9, minutes=30)
    if t0 not in g.index or t0 not in gv.index:
        return None
    r = g.loc[t0]
    sig1 = float(gv.Open[t0]) / 100 * math.sqrt(1 / HPY)
    if sig1 <= 0 or float(r.Open) <= 0:
        return None
    return (float(r.High) - float(r.Low)) / float(r.Open) / sig1


def first_hour_heat(now):
    """Context only (2026-12-23 test): today's first-hour ratio and its percentile among past
    days. Needs the 9:30 hourly bar to be complete (10:30 ET or later)."""
    fh = CFG.get("first_hour_heat")
    if not fh or not HEAT_HIST or (now.hour, now.minute) < (10, 30):
        return None
    try:
        g = _dl("^GSPC", period="1d", interval="1h"); gv = _dl("^VIX1D", period="1d", interval="1h")
        g, gv = g[g.index.date == now.date()], gv[gv.index.date == now.date()]
        r = first_hour_ratio(g, gv, now.date())
    except Exception:
        return None
    if r is None:
        return None
    past = [x for d, x in HEAT_HIST.items() if d < now.date()]
    pct = float(np.mean([x < r for x in past])) if past else None
    return {"ratio": round(r, 2), "pctile": None if pct is None else round(pct * 100),
            "hot": pct is not None and pct >= fh["hot_pctile"] / 100, "days": len(past)}


def heat_bucket(b, hist, heat, day):
    """Heat-aware fair (2026-12-23): on a hot first hour, price the under-$1 scan from past days
    whose first hour was also in the top 20%. Walk-forward, 488 days: put UPSIDE picks -$6.0 a
    trade vs -$16.5 (halves -6.3/-5.7 vs -15.3/-24.5), edge ranking better on both sides."""
    fh = CFG.get("first_hour_heat") or {}
    if not fh.get("use_in_fair") or not heat or not heat.get("hot"):
        return b
    past = {d: x for d, x in HEAT_HIST.items() if d < day}
    if not past:
        return b
    thr = float(np.quantile(list(past.values()), fh["hot_pctile"] / 100))
    hot_days = {d for d, x in past.items() if x > thr}
    bh = b[b.day.isin(hot_days)]
    if len(bh) < fh.get("min_days", 30):
        bh = hist[hist.day.isin(hot_days)]
    return bh if len(bh) >= fh.get("min_days", 30) else b


def bucket(hist: pd.DataFrame, vix_prev: float, morning_up: bool):
    hi = vix_prev >= CFG["split_vix"]
    b = hist[((hist.vix_prev >= CFG["split_vix"]) == hi) & (hist.morning_up == morning_up)]
    label = f"VIX {'20+' if hi else 'under 20'}, market {'up' if morning_up else 'down'} since open"
    if len(b) < CFG["min_bucket_days"]:
        return hist, "all days (bucket too small)"
    return b, label


def fair(z, S, K, sig):
    end = S * (1 + sig * z)
    cp, pp = np.maximum(end - K, 0), np.maximum(K - end, 0)
    return float(cp.mean()), float(pp.mean()), end


def rich_at(clock_hr):
    """Real 0DTE price vs the VIX1D estimate at a clock hour (ET), from the Webull archive
    (config richness_by_time). Interpolated; flat before the first and after the last point."""
    pts = CFG.get("richness_by_time")
    if not pts:
        return 1.0
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return float(np.interp(clock_hr, xs, ys))


def double_test(b, S, K, sig, st_mkt, h, ask, call=True):
    """Buy at `ask`, sell when the option is worth 2x ask, else hold to the close.
    Replays each past day in the bucket: the index path to the close in units of the
    implied move, scaled to today; option value along the way from today's market
    volatility for the time left. Returns (chance of doubling, average exit value)."""
    target = ask * (1 + CFG["target_gain_pct"] / 100)
    hits, exits = 0, []
    # Morning quotes carry extra premium that bleeds out by midday: value the option later in
    # the day at that hour's richness, not at today's (rich_at). 16 = the usual close.
    r_now = rich_at(16 - h)
    for z, path, hh in zip(b.z.values, b.path.values, b.hour.values):
        h_hist = 15.5 - hh  # hours left at that day's entry; past paths are squeezed to today's time left
        hit = False
        for zhi, zlo, hrem in path:
            hrem = hrem / h_hist * h
            x = S * (1 + sig * (zhi if call else zlo))   # best price for us in this bar
            if hrem > 0.05:
                val = price_st(x, K, st_mkt * math.sqrt(hrem / h) * rich_at(16 - hrem) / r_now, hrem)["call" if call else "put"]
            else:
                val = max(x - K, 0) if call else max(K - x, 0)
            if val >= target + CFG.get("fill_margin", 0.0):   # a touch is not a fill
                hit = True
                break
        end = S * (1 + sig * z)
        hits += hit
        exits.append(target if hit else (max(end - K, 0) if call else max(K - end, 0)))
    return hits / len(exits), float(np.mean(exits))


def scan_under(b, S, K0, sig, st_mkt, h, m, est_fn):
    """Strikes near the money whose ask is at or below max_entry, tested with the
    100% take-profit exit. m: real chain (or None, then est_fn(K, call) prices)."""
    out = {"call": [], "put": []}
    fee2 = 2 * CFG["fees_per_contract"] / 100
    for K in range(K0 - 8, K0 + 9):
        for side in ("call", "put"):
            if m is not None:
                r = m[m.strike == K]
                if not len(r):
                    continue
                ask = float(r["ask_c" if side == "call" else "ask_p"].iloc[0])
                bid = float(r["bid_c" if side == "call" else "bid_p"].iloc[0])
            else:
                ask, bid = est_fn(K, side == "call"), None
            lo = CFG.get("min_entry_put", CFG["min_entry"]) if side == "put" else CFG["min_entry"]
            if not (lo <= ask <= CFG["max_entry"]):  # puts: skew makes cheap puts dearer than modeled
                continue
            p2, ex = double_test(b, S, K, sig, st_mkt, h, ask, side == "call")
            edge = (ex - fee2) / ask - 1
            out[side].append({"strike": K, "bid": bid, "ask": round(ask, 2), "target": round(ask * (1 + CFG["target_gain_pct"] / 100), 2),
                              "p_double": round(p2 * 100, 1), "exit_value": round(ex, 2), "edge_pct": round(edge * 100, 0),
                              "verdict": "UPSIDE" if edge >= CFG["min_edge_pct"] / 100 else "NO UPSIDE"})
    best = {s: (max(v, key=lambda o: o["edge_pct"]) if v else None) for s, v in out.items()}
    return best, out


def verdict(fair_px, mkt_px):
    fee = CFG["fees_per_contract"] / 100
    need = mkt_px * (1 + CFG["min_edge_pct"] / 100) + fee
    return ("UPSIDE" if fair_px >= need else "NO UPSIDE"), fair_px - fee


def price_st(S, K, st, h):
    """Black-Scholes (r = 0) from the total standard deviation to the close (st),
    which is the same whatever time convention an IV uses. h = hours left."""
    st = max(st, 1e-6)
    d1 = (math.log(S / K) + 0.5 * st ** 2) / st
    d2 = d1 - st
    pdf = norm.pdf(d1)
    return {
        "call": S * norm.cdf(d1) - K * norm.cdf(d2), "put": K * norm.cdf(-d2) - S * norm.cdf(-d1),
        "call_delta": norm.cdf(d1), "put_delta": norm.cdf(d1) - 1, "gamma": pdf / (S * st),
        # one volatility point of broker-style (calendar) IV
        "vega_per_pt": S * pdf * math.sqrt(h / CAL_HPY) / 100,
        # value lost per real hour if nothing moves
        "theta_per_hour": -S * pdf * st / (2 * h),
    }


def implied_st(px, S, K, h, call=True):
    """Total standard deviation to the close that matches an option price (None if none does)."""
    from scipy.optimize import brentq
    intrinsic = max(S - K, 0) if call else max(K - S, 0)
    if not px or px <= intrinsic + 1e-6:
        return None
    f = lambda st: price_st(S, K, st, h)["call" if call else "put"] - px
    try:
        return brentq(f, 1e-5, 0.5)
    except ValueError:
        return None


GAMMA_OI = None


def gamma_read(S):
    """Gamma exposure reading (video set 3): call vs put open interest within
    15 points of XSP, and the biggest call strike above the price (the claimed
    magnet). Logged forward; not a trading rule until the log proves it."""
    if GAMMA_OI is None or not len(GAMMA_OI):
        return None
    g = GAMMA_OI[(GAMMA_OI.strike >= S - 15) & (GAMMA_OI.strike <= S + 15)]
    c, p = float(g.openInterest_c.sum()), float(g.openInterest_p.sum())
    above = g[g.strike > S]
    if not len(above) or c + p == 0:
        return None
    top = above.loc[above.openInterest_c.idxmax()]
    return {"call_put_oi_ratio": round(c / p, 2) if p else None, "magnet_strike": float(top.strike),
            "magnet_call_oi": int(top.openInterest_c), "positive_gamma": bool(p and c / p >= 3)}


QUOTES_FILE = sys.argv[sys.argv.index("--quotes") + 1] if "--quotes" in sys.argv else None


def chain_file(path):
    """Real-time chain written from the Webull connector (webull_chain.py): strike,bid_c,ask_c,
    bid_p,ask_p and optionally oi_c,oi_p. Returns (chain, None) or (None, reason)."""
    try:
        m = pd.read_csv(path)
        global GAMMA_OI
        if {"oi_c", "oi_p"} <= set(m.columns):
            GAMMA_OI = m[["strike", "oi_c", "oi_p"]].rename(columns={"oi_c": "openInterest_c", "oi_p": "openInterest_p"})
        m = m[(m.ask_c > 0) & (m.ask_p > 0) & (m.ask_c >= m.bid_c) & (m.ask_p >= m.bid_p)]
        return (m[["strike", "bid_c", "ask_c", "bid_p", "ask_p"]].reset_index(drop=True), None) if len(m) else (None, "no two-sided quotes in the Webull file")
    except Exception as e:
        return None, f"Webull quotes file unreadable: {e}"


def chain_today(day):
    """Today's XSP expiry from Yahoo (about 15 minutes delayed): (calls, puts) or (None, reason)."""
    import time
    try:
        exp, opts = str(day), ()
        waits = CFG.get("chain_retry_waits_sec", [20, 40, 60, 60])
        for attempt in range(len(waits) + 1):  # Yahoo returns an empty list when it rate-limits
            t = yf.Ticker("^XSP")
            opts = t.options
            if opts or attempt == len(waits):
                break
            time.sleep(waits[attempt])
        if not opts:
            return None, "Yahoo option chain unavailable (rate limit or outage)"
        if exp not in opts:
            return None, f"no XSP expiry listed for {exp}"
        ch = t.option_chain(exp)
        global GAMMA_OI
        GAMMA_OI = pd.merge(ch.calls[["strike", "openInterest"]], ch.puts[["strike", "openInterest"]],
                            on="strike", suffixes=("_c", "_p")).fillna(0)
        m = pd.merge(ch.calls[["strike", "bid", "ask"]], ch.puts[["strike", "bid", "ask"]],
                     on="strike", suffixes=("_c", "_p")).fillna(0)
        m = m[(m.ask_c > 0) & (m.ask_p > 0) & (m.ask_c >= m.bid_c) & (m.ask_p >= m.bid_p)]
        if not len(m):
            return None, "no valid two-sided quotes in today's chain"
        return m.reset_index(drop=True), None
    except Exception as e:  # rate limits, network
        return None, f"chain download failed: {e}"


def forward_from_chain(m, S_guess):
    """Index level the options are priced on: strike + call mid - put mid (put-call parity),
    median over the 5 strikes nearest S_guess. Removes the lag between index and quotes."""
    near = m.iloc[(m.strike - S_guess).abs().argsort()[:5]]
    f = near.strike + (near.bid_c + near.ask_c) / 2 - (near.bid_p + near.ask_p) / 2
    return float(f.median())


def regime_now(vix_prev, day):
    """Fix A: True when VIX closed 20-30 and SPY closed below its 200-day average the day before."""
    rc = CFG.get("regime_scale")
    if not rc or not (rc["vix_lo"] <= vix_prev < rc["vix_hi"]):
        return False
    try:
        sp = _dl("SPY", period="2y")
        sp.index = pd.to_datetime(sp.index).date
        c = sp["Close"]; ma = c.rolling(200).mean()
        prev = c[c.index < day]
        return bool(float(prev.iloc[-1]) < float(ma[ma.index < day].iloc[-1]))
    except Exception:
        return False


def scaled(b, k):
    """History bucket with every move to the close and every path scaled by k."""
    b = b.copy()
    b["z"] = b.z * k
    b["path"] = [[(a * k, c * k, t) for a, c, t in p] for p in b.path]
    return b


def regime_scan(b, S, K0, sig, st, h, m, est_fn, vix_prev, day):
    """Under-$1 scan at the regime's larger move size, or None outside the regime."""
    if not regime_now(vix_prev, day):
        return None
    k = CFG["regime_scale"]["scale"]
    best, _ = scan_under(scaled(b, k), S, K0, sig, st, h, m, est_fn)
    return {"scale": k, "call": best.get("call"), "put": best.get("put")}


def shadow_calibration():
    """Fix B: log-fitted exit multipliers per side, or {} if none fitted yet."""
    sc = CFG.get("shadow_calibration")
    try:
        return json.loads((BASE / sc["file"]).read_text()) if sc else {}
    except Exception:
        return {}


def shadow_lines(best, regime):
    out = []
    if regime:
        def f(n):
            o = regime.get(n)
            return f"{n} {o['strike']} at ${o['ask']:.2f}: reaches target {o['p_double']:.0f}%, edge {o['edge_pct']:+.0f}%" if o else f"{n}: none"
        out.append(f"REGIME: VIX 20-30 with SPY below its 200-day average. Since 2001 these days moved {regime['scale']:.2f}x what VIX implies, "
                   f"both ways. At that size: best {f('call')}; best {f('put')}. Verdicts above use the normal size; "
                   f"the larger size alone never flags a trade. Direction is still a coin flip (no tested signal).")
    d0 = datetime.now(ET).date()
    if d0.weekday() == 4 and 15 <= d0.day <= 21:
        out.append("EXPIRY FRIDAY (monthly options expiry): since 2023 these days had the same VIX1D as other Fridays but moved "
                   "1.2x as far, with the close averaging 0.3 implied moves below the open (41 days); since 2010 the $1 bull put "
                   "lost about $10 more per spread. Context only: verdicts above do not include it, and it never flags a trade alone.")
    cal = shadow_calibration()
    fee2 = 2 * CFG["fees_per_contract"] / 100
    parts = []
    for n in ("call", "put"):
        o, c = best.get(n), cal.get(n)
        if o and c and c.get("n"):
            e = (o["exit_value"] * c["mult"] - fee2) / o["ask"] - 1
            parts.append(f"{n} {o['strike']} edge {e*100:+.0f}% (log x{c['mult']:.2f}, {c['n']} snapshots)")
    if parts:
        need = CFG["shadow_calibration"]["min_snapshots"]
        out.append("Log-calibrated (shadow, not a signal until " + str(need) + "+ snapshots over up and down weeks): " + "; ".join(parts) + ".")
    return out


def live() -> dict:
    now = datetime.now(ET)
    x = _dl("^XSP", period="1d", interval="1m")
    v = _dl("^VIX1D", period="1d", interval="1m")
    x = x[x.index.date == now.date()]
    v = v[v.index.date == now.date()]
    if not len(x):
        # Yahoo's ^XSP feed sometimes fails (rate limits): fall back to the S&P 500 / 10.
        g = _dl("^GSPC", period="1d", interval="1m")
        g = g[g.index.date == now.date()]
        if len(g):
            x = g.copy()
            for c in ("Open", "High", "Low", "Close"):
                x[c] = x[c] / 10
    if not len(x) or not len(v) or now.weekday() >= 5:
        return {"run_at": now.strftime("%Y-%m-%d %H:%M ET"), "status": "NO DATA"}
    op = float(x.Open.iloc[0])
    S_now, iv_now = float(x.Close.iloc[-1]), float(v.Close.iloc[-1])
    # Live level: the S&P 500 index on Yahoo is about 1 minute behind (XSP and VIX1D about 15).
    gl = _dl("^GSPC", period="1d", interval="1m")
    gl = gl[gl.index.date == now.date()]
    S_live = float(gl.Close.iloc[-1]) / 10 if len(gl) else None
    t_live = gl.index[-1].strftime("%H:%M") if len(gl) else None
    # Option quotes run about 15 minutes behind: take VIX1D and time at that moment.
    t_ref = x.index[-1] - pd.Timedelta(minutes=0 if QUOTES_FILE else CFG["quote_delay_min"])
    xr, vr = x[x.index <= t_ref], v[v.index <= t_ref]
    if not len(xr) or not len(vr):
        xr, vr = x.iloc[:1], v.iloc[:1]
    S_idx, t_px, iv = float(xr.Close.iloc[-1]), xr.index[-1], float(vr.Close.iloc[-1])
    close_hr = CFG.get("early_close_hour", {}).get(str(now.date()), 16)
    h = max((pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=close_hr) - t_px).total_seconds() / 3600, 0.25)
    d = _dl("^VIX", period="10d")
    d.index = pd.to_datetime(d.index).date
    vix_prev = float(d.Close[d.index < now.date()].iloc[-1])

    m, q_err = chain_file(QUOTES_FILE) if QUOTES_FILE else chain_today(now.date())
    if QUOTES_FILE and len(gl):  # real-time quotes: price them against the live index time
        t_px = gl.index[-1]
        h = max((pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=close_hr) - t_px).total_seconds() / 3600, 0.25)
    S = forward_from_chain(m, S_idx) if m is not None else S_idx
    K = round(S)
    row = None if m is None else m[m.strike == K]
    if row is not None and not len(row):
        row, q_err = None, f"strike {K} not quoted"
    q = None if row is None else {
        "call": {"bid": float(row.bid_c.iloc[0]), "ask": float(row.ask_c.iloc[0])},
        "put": {"bid": float(row.bid_p.iloc[0]), "ask": float(row.ask_p.iloc[0])}}

    st_v = iv / 100 * math.sqrt(h / VHPY)          # VIX1D, calibrated to real quotes
    est = price_st(S, K, st_v, h)
    sig = iv / 100 * math.sqrt(h / HPY)            # same scale as the history (fair price)
    hist = history()
    b, label = bucket(hist, vix_prev, S >= op)
    fc, fp, end = fair(b.z.values, S, K, sig)
    fc1, fp1, _ = fair(b.z.values, S + 1, K, sig)  # fair after a 1-point XSP rise

    st_q = None
    if q:
        sts = [implied_st((q[s]["bid"] + q[s]["ask"]) / 2, S, K, h, s == "call") for s in ("call", "put")]
        sts = [s for s in sts if s]
        st_q = sum(sts) / len(sts) if sts else None
    lo, hi = CFG["quote_iv_sanity"]
    stale = q is not None and (st_q is None or not lo <= st_q / st_v <= hi)
    sides = {}
    for side, f in (("call", fc), ("put", fp)):
        pay, src = (q[side]["ask"], "ask") if q else (est[side], "VIX1D estimate")
        vd, mx = verdict(f, pay)
        if vd == "UPSIDE" and stale:
            vd = "CHECK QUOTE (quote far from VIX1D, may be stale)"
        payoff = np.maximum(end - K, 0) if side == "call" else np.maximum(K - end, 0)
        sides[side] = {
            "bid": q[side]["bid"] if q else None, "ask": q[side]["ask"] if q else None,
            "price_used": round(pay, 2), "price_source": src, "vix1d_estimate": round(est[side], 2),
            "fair": round(f, 2), "max_pay": round(mx, 2), "verdict": vd,
            "fair_per_point": round((fc1 - fc) if side == "call" else (fp1 - fp), 2),
            "edge_pct": round((f / pay - 1) * 100, 0),
            "prob_profit": round(float((payoff > pay).mean() * 100), 1),
            "breakeven": round(K + pay if side == "call" else K - pay, 2),
        }
    st_use = st_q or st_v
    g = price_st(S, K, st_use, h)
    est_fn = lambda k, c: price_st(S, k, st_v, h)["call" if c else "put"]
    heat = first_hour_heat(now)
    b_scan = heat_bucket(b, hist, heat, now.date())
    if heat is not None:
        heat["fair_days"] = int(len(b_scan)) if b_scan is not b else None
    best, scan = scan_under(b_scan, S, K, sig, st_use, h, m if q else None, est_fn)
    regime = regime_scan(b_scan, S, K, sig, st_use, h, m if q else None, est_fn, vix_prev, now.date())
    near = [] if m is None else [
        {"strike": float(r.strike), "call_bid": float(r.bid_c), "call_ask": float(r.ask_c),
         "put_bid": float(r.bid_p), "put_ask": float(r.ask_p)}
        for r in m[(m.strike >= K - 3) & (m.strike <= K + 3)].itertuples()]
    return {
        "run_at": now.strftime("%Y-%m-%d %H:%M ET"), "status": "OK",
        "quotes": ("Webull real-time" if QUOTES_FILE else "Yahoo chain") if q else f"VIX1D estimate ({q_err})",
        "xsp_now": round(S_now, 2), "xsp_index": round(S_idx, 2), "xsp": round(S, 2),
        "xsp_live": None if S_live is None else round(S_live, 2), "live_time": t_live,
        "price_time": t_px.strftime("%H:%M"), "xsp_open": round(op, 2),
        "vix1d_now": round(iv_now, 2), "vix1d": round(iv, 2), "vix_prev": round(vix_prev, 2), "hours_left": round(h, 2),
        "option_iv_broker_style": None if st_q is None else round(st_q / math.sqrt(h / CAL_HPY) * 100, 1),
        "expected_move": round(S * st_use, 2), "video_atm": round(0.4 * S * st_use, 2),
        "video_straddle": round(0.8 * S * st_use, 2),
        "strike": K, "greeks": {k: round(val, 4) for k, val in g.items()},
        "bucket": label, "bucket_days": int(len(b)),
        "realized_vs_implied": round(float(np.abs(b.z).mean() / math.sqrt(2 / math.pi)), 2),
        "up_share": round(float((b.z > 0).mean() * 100), 1),
        "call": sides["call"], "put": sides["put"], "chain_near": near,
        "under1_best": best, "under1_all": scan, "gamma": gamma_read(S), "regime": regime,
        "first_hour": heat,
    }


def open30():
    """9:30-10:00 inputs for today, logged so they can be retested on real days
    (free 5-minute history is only 60 days). None before 10:00 or without data."""
    try:
        now = datetime.now(ET)
        t930 = pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=9.5)
        t10 = t930 + pd.Timedelta(minutes=30)
        if now < t10:
            return None
        def win(sym):
            x = _dl(sym, period="1d", interval="5m")
            return x[(x.index >= t930) & (x.index < t10)]
        a = win("SPY")
        if len(a) < 5:
            return None
        op, c10 = float(a.Open.iloc[0]), float(a.Close.iloc[-1])
        hi, lo = float(a.High.max()), float(a.Low.min())
        vw = float((a.Close * a.Volume).sum() / max(float(a.Volume.sum()), 1.0))
        r = lambda x: float(x.Close.iloc[-1] / x.Open.iloc[0] - 1) if len(x) >= 5 else None
        spy_r = c10 / op - 1
        out = {"spy_30m_pct": round(spy_r * 100, 3), "range_pct": round((hi / lo - 1) * 100, 3),
               "close_in_range": round((c10 - lo) / max(hi - lo, 1e-9), 2), "vs_vwap_pct": round((c10 / vw - 1) * 100, 3),
               "volume": int(a.Volume.sum()), "or_high_spy": round(hi, 2), "or_low_spy": round(lo, 2)}
        for sym, key in (("QQQ", "qqq_vs_spy"), ("IWM", "iwm_vs_spy"), ("RSP", "rsp_vs_spy"), ("SMH", "smh_vs_spy")):
            v = r(win(sym)); out[key] = None if v is None else round((v - spy_r) * 100, 3)
        for sym, key in (("TLT", "tlt_pct"), ("HYG", "hyg_pct"), ("UUP", "uup_pct")):
            v = r(win(sym)); out[key] = None if v is None else round(v * 100, 3)
        for sym, key in (("^VIX1D", "vix1d_chg"), ("^VIX", "vix_chg")):
            x = win(sym); out[key] = round(float(x.Close.iloc[-1] - x.Open.iloc[0]), 2) if len(x) >= 3 else None
        out.update(prior_day_levels(now))
        out.update(overnight_levels(now))
        return out
    except Exception:
        return None


def prior_day_levels(now) -> dict:
    """SPY prior-day high/low vs today so far, unadjusted (CLAUDE.md 2026-12-16: never compare
    dividend-adjusted daily levels with intraday prices). Empty dict on any failure."""
    try:
        d = _dl("SPY", period="10d", interval="1d")
        prev = d[d.index.date < now.date()].dropna(subset=["High", "Low"])
        if prev.empty:
            return {}
        pdh, pdl, pdc = float(prev.High.iloc[-1]), float(prev.Low.iloc[-1]), float(prev.Close.iloc[-1])
        pdc = None if math.isnan(pdc) else round(pdc, 2)
        t930 = pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=9.5)
        x = _dl("SPY", period="1d", interval="5m")
        x = x[(x.index >= t930) & (x.index <= now)]
        if len(x) < 3:
            return {}
        op, last = float(x.Open.iloc[0]), float(x.Close.iloc[-1])
        hi, lo = float(x.High.max()), float(x.Low.min())
        return {"pdh_spy": round(pdh, 2), "pdl_spy": round(pdl, 2), "pdc_spy": pdc,
                "open_vs_pdh_pct": round((op / pdh - 1) * 100, 3), "open_vs_pdl_pct": round((op / pdl - 1) * 100, 3),
                "last_vs_pdh_pct": round((last / pdh - 1) * 100, 3), "last_vs_pdl_pct": round((last / pdl - 1) * 100, 3),
                "took_pdh": hi >= pdh, "broke_pdl": lo <= pdl,
                "levels_as_of": x.index[-1].strftime("%H:%M")}
    except Exception:
        return {}


def overnight_levels(now) -> dict:
    """ES futures overnight session (6 PM to 9 AM ET) high/low vs the price at 10:00 and now.
    Logged for a forward test (CLAUDE.md 2026-12-30: below the overnight low at 10:00 went up
    41% vs 55% of days, 75 days, p 0.02, both halves; not a rule). Empty dict on any failure."""
    try:
        x = _dl("ES=F", period="7d", interval="1m")  # period="5d" returns nothing for ES=F
        day = pd.Timestamp(now.date()).tz_localize(ET)
        prev = day - pd.Timedelta(days=3 if day.weekday() == 0 else 1)
        on = x[(x.index >= prev + pd.Timedelta(hours=18)) & (x.index < day + pd.Timedelta(hours=9))]
        at10 = x[(x.index >= day + pd.Timedelta(hours=10)) & (x.index <= now)]
        if len(on) < 50 or len(at10) < 1:
            return {}
        onh, onl = float(on.High.max()), float(on.Low.min())
        p10, last = float(at10.Open.iloc[0]), float(at10.Close.iloc[-1])
        return {"es_on_high": round(onh, 2), "es_on_low": round(onl, 2), "es_10": round(p10, 2),
                "below_on_low_10": p10 < onl, "above_on_high_10": p10 > onh,
                "es_last_vs_on_low_pct": round((last / onl - 1) * 100, 3)}
    except Exception:
        return {}


def direction_score(o30: dict, vix_prev) -> dict:
    """Direction score, logged for a forward test only (CLAUDE.md 2026-12-30): -1 if ES at 10:00
    is below the overnight low, +/-1 for the ES hourly Ichimoku all-four state at 10:00, +1 if
    the prior VIX close is 20+. Score below 0 = down lean. 572 days: down-lean days rose 39% vs
    56% (p 0.005); parts were picked after seeing the data, so not a rule. {} on failure."""
    try:
        now = pd.Timestamp.now(tz=ET)
        h = _dl("ES=F", period="60d", interval="60m")
        h = h[h.index <= pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=9)]
        hi, lo, c = h.High.astype(float), h.Low.astype(float), h.Close.astype(float)
        mid = lambda n: (hi.rolling(n).max() + lo.rolling(n).min()) / 2
        tk, kj = mid(9), mid(26)
        sa, sb = ((tk + kj) / 2).shift(26), mid(52).shift(26)
        x, A, B, T, K, C26 = c.iloc[-1], sa.iloc[-1], sb.iloc[-1], tk.iloc[-1], kj.iloc[-1], c.iloc[-27]
        ichi = 1 if (x > max(A, B) and T > K and A > B and x > C26) else -1 if (x < min(A, B) and T < K and A < B and x < C26) else 0
        below = -1 if o30.get("below_on_low_10") else 0
        vix = 1 if (vix_prev or 0) >= 20 else 0
        sc = below + ichi + vix
        d = now.date()
        nxt = pd.bdate_range(d + pd.Timedelta(days=1), periods=1)[0]
        return {"score": sc, "lean": "down" if sc < 0 else "up" if sc > 0 else "none",
                "below_on_low": below, "ichimoku": ichi, "vix20": vix,
                # calendar flags, logged only (CLAUDE.md 2026-12-30): weak days on 33 years of SPY,
                # faded since 2022
                "opex_friday": d.weekday() == 4 and 15 <= d.day <= 21,
                "month_end": nxt.month != d.month}
    except Exception:
        return {}


def log_row(a: dict) -> dict:
    """One record for the quote log (artifact database, collection 'quotes')."""
    if a.get("status") != "OK" or a["call"]["ask"] is None:
        return {}
    return {
        "id": a["run_at"][:16].replace(" ", "_").replace(":", ""), "run_at": a["run_at"],
        "date": a["run_at"][:10], "price_time": a["price_time"], "hours_left": a["hours_left"],
        "xsp_forward": a["xsp"], "xsp_index": a["xsp_index"], "vix1d": a["vix1d"], "vix_prev": a["vix_prev"],
        "strike": a["strike"], "option_iv": a["option_iv_broker_style"],
        "call_bid": a["call"]["bid"], "call_ask": a["call"]["ask"], "call_fair": a["call"]["fair"],
        "put_bid": a["put"]["bid"], "put_ask": a["put"]["ask"], "put_fair": a["put"]["fair"],
        "vix1d_est_call": a["call"]["vix1d_estimate"], "vix1d_est_put": a["put"]["vix1d_estimate"],
        "call_verdict": a["call"]["verdict"], "put_verdict": a["put"]["verdict"],
        "chain_near": a["chain_near"], "xsp_close": None,
        "under1_call": a["under1_best"].get("call"), "under1_put": a["under1_best"].get("put"),
        "gamma": a.get("gamma"), "first_hour": a.get("first_hour"),
        "source": SOURCE, "open30": (o := open30()),
        "direction": direction_score(o, a["vix_prev"]),
    }


def live_line(a, c, p):
    """Pay-at-most moved to the live XSP level (S&P 500 / 10, about 1 minute old)."""
    if a.get("xsp_live") is None:
        return "Live XSP level unavailable: adjust 'pay at most' by the per-point move yourself."
    d = a["xsp_live"] - a["xsp"]
    cm = max(c["max_pay"] + c["fair_per_point"] * d, 0); pm = max(p["max_pay"] + p["fair_per_point"] * d, 0)
    return (f"Live XSP {a['xsp_live']:.2f} at {a['live_time']} (S&P 500 / 10, {d:+.2f} vs the priced level): "
            f"pay at most about ${cm:.2f} for the {a['strike']} call and ${pm:.2f} for the {a['strike']} put.")


def heat_lines(fh):
    """First-hour context line. Never flags or emails a trade."""
    if not fh:
        return []
    tag = "HOT FIRST HOUR" if fh["hot"] else "First hour"
    kind = "sets the under-$1 fair" if fh.get("fair_days") else "context, not a rule"
    return [f"{tag} ({kind}): 9:30-10:30 range {fh['ratio']:.2f}x the move VIX1D implied for that hour, "
            f"percentile {fh['pctile']} of {fh['days']} past days. "
            + (f"The under-$1 scan is priced from {fh['fair_days']} past hot-first-hour entries. " if fh.get("fair_days") else "")
            + CFG["first_hour_heat"]["note"]]


def message(a: dict) -> str:
    if a["status"] != "OK":
        return f"XSP ATM {a['run_at']}: NO DATA (market closed or no live price)."
    c, p, gk = a["call"], a["put"], a["greeks"]
    any_up = [n for n, o in (("CALL", c), ("PUT", p)) if o["verdict"] == "UPSIDE"]
    chk = [n for n, o in (("CALL", c), ("PUT", p)) if o["verdict"].startswith("CHECK")]
    ub = a["under1_best"]
    u_up = [f"{n.upper()} {o['strike']} at ${o['ask']:.2f}" for n, o in ub.items() if o and o["verdict"] == "UPSIDE"]
    # Tie-breaker (2026-12-22): when both sides flag UPSIDE, name the call. In the quote log the
    # call edge ranked real exits (rank corr +0.30) and the put edge did not (-0.01). Not a direction call.
    tie = ""
    if len(u_up) == 2 and CFG.get("prefer_call_on_tie", True):
        u_up = [u for u in u_up if u.startswith("CALL")]
        tie = " (both sides UPSIDE: call preferred, tie-breaker)"
    head = (f"XSP {a['run_at']}: " + (f"UPSIDE under $1, +{CFG['target_gain_pct']:.0f}% target: {' and '.join(u_up)}{tie}" if u_up else "NO UPSIDE under $1")
            + " | ATM: " + (f"UPSIDE in {' and '.join(any_up)}" if any_up else
                            f"CHECK QUOTE on {' and '.join(chk)}" if chk else "no upside"))

    def uline(name, o):
        if not o:
            lo = CFG.get("min_entry_put", CFG["min_entry"]) if name == "put" else CFG["min_entry"]
            return f"- {name}: no strike with an ask between ${lo:.2f} and ${CFG['max_entry']:.2f}."
        q = (f"bid ${o['bid']:.2f} / ask ${o['ask']:.2f}" if o["bid"] is not None else f"estimated ${o['ask']:.2f}")
        return (f"- Best {name}: {o['strike']} {name}, {q}. Sell at ${o['target']:.2f} (+{CFG['target_gain_pct']:.0f}%). "
                f"Reached it before the close on {o['p_double']:.0f}% of similar days; average exit ${o['exit_value']:.2f} "
                f"({o['edge_pct']:+.0f}% after fees). {o['verdict']}{CFG.get('upside_caution', '') if o['verdict'] == 'UPSIDE' else ''}. "
                f"If ${o['target']:.2f} is not reached, hold to the close (4:00 PM, 1:00 PM on half days): XSP settles in cash, "
                f"so in the money it pays its value, out of the money it expires at $0. No midday exit (tested worse). " + CFG.get("size_rule", ""))

    def line(name, o):
        if o["ask"] is not None:
            q = f"bid ${o['bid']:.2f} / ask ${o['ask']:.2f} (${o['ask']*100:.0f})"
        else:
            q = f"estimated ${o['price_used']:.2f} (${o['price_used']*100:.0f})"
        return (f"- {a['strike']} {name}: {q}, fair ${o['fair']:.2f} ({o['edge_pct']:+.0f}% vs price). {o['verdict']}. "
                f"Pay at most ${o['max_pay']:.2f}. Profit on {o['prob_profit']:.0f}% of similar days, break-even {o['breakeven']:.2f}. "
                f"If XSP is now above {a['xsp']:.2f}, fair moves {o['fair_per_point']:+.2f} per point higher (and the reverse below).")

    return "\n".join([
        head,
        f"Under ${CFG['max_entry']:.2f}, exit at +{CFG['target_gain_pct']:.0f}% or the close:",
        uline("call", ub.get("call")),
        uline("put", ub.get("put")),
        *shadow_lines(ub, a.get("regime")),
        *heat_lines(a.get("first_hour")),
        "At the money:",
        f"Quotes: {a['quotes']}; " + ("real-time, " if a['quotes'].startswith("Webull") else "Yahoo runs about 15 minutes behind, so ") + f"prices are as of {a['price_time']}: XSP {a['xsp']:.2f} {'from the option prices (index print ' + format(a['xsp_index'], '.2f') + '), option IV ' + str(a['option_iv_broker_style']) + '%' if a['option_iv_broker_style'] is not None else '(index print)'}, VIX1D {a['vix1d']:.2f} (now {a['xsp_now']:.2f} and {a['vix1d_now']:.2f}). Open {a['xsp_open']:.2f}, VIX yesterday {a['vix_prev']:.2f}, {a['hours_left']:.1f} hours to the close.",
        f"Expected move to the close: {a['expected_move']:.2f} points (1 std dev). Video formula: ATM call or put about ${a['video_atm']:.2f}, straddle about ${a['video_straddle']:.2f}.",
        f"Greeks at {a['strike']}: delta call {gk['call_delta']:.2f} / put {gk['put_delta']:.2f}, gamma {gk['gamma']:.3f}, vega ${gk['vega_per_pt']*100:.0f} per IV point, time decay about ${-gk['theta_per_hour']*100:.0f} per hour per contract.",
        line("call", c),
        line("put", p),
        f"Fair is from {a['bucket_days']} past entries ({a['bucket']}): real moves were {a['realized_vs_implied']:.0%} of what VIX1D implied, index higher at the close {a['up_share']:.0f}% of the time.",
        live_line(a, c, p),
        (f"Gamma (logged, not a rule): calls/puts open interest {a['gamma']['call_put_oi_ratio']} near the money; biggest call strike above price {a['gamma']['magnet_strike']:.0f}."
         if a.get("gamma") else "Gamma: no open interest data this run."),
        f"These prices are as of {a['price_time']}" + ("." if a['quotes'].startswith("Webull") else ", about 15 minutes old.") + f" Compare the live 'pay at most' with your broker's live ask. Statistical pattern, not investment advice.",
    ])


def backtest(scale_hours=None):
    """Walk-forward: each day's fair price uses only earlier days. Report flagged trades.
    Past market prices are not available, so they are estimated from VIX1D with
    scale_hours (default: the calibrated vix1d_hours_per_year)."""
    scale_hours = scale_hours or VHPY
    hist = history().sort_values("day").reset_index(drop=True)
    res = []
    for i, r in hist.iterrows():
        past = hist[hist.day < r.day]
        if len(past) < 200:
            continue
        b, _ = bucket(past, r.vix_prev, r.morning_up)
        S, K, sig = 100.0, 100.0, r.sig
        h = 15.5 - r.hour
        mk = price_st(S, K, sig * math.sqrt(HPY / scale_hours), h)
        fc, fp, _ = fair(b.z.values, S, K, sig)
        end = S * (1 + sig * r.z)
        for side, f, m, pay in (("call", fc, mk["call"], max(end - K, 0)), ("put", fp, mk["put"], max(K - end, 0))):
            v, _ = verdict(f / S * 713, m / S * 713)
            res.append({"day": r.day, "hour": r.hour, "side": side, "flag": v == "UPSIDE", "ret": pay / m - 1})
    df = pd.DataFrame(res).sort_values("day")
    print(f"Market priced with VIX1D x sqrt(hours / {scale_hours}). Walk-forward entries: {len(df)} ({df.day.min()} to {df.day.max()})")
    for side in ("call", "put"):
        g = df[df.side == side]
        f = g[g.flag]
        h2 = len(f) // 2
        print(f"  {side}: all avg {g.ret.mean()*100:+.0f}% won {(g.ret>0).mean()*100:.0f}% | flagged UPSIDE {len(f)} "
              + (f"avg {f.ret.mean()*100:+.0f}% won {(f.ret>0).mean()*100:.0f}% (halves {f.ret[:h2].mean()*100:+.0f}%/{f.ret[h2:].mean()*100:+.0f}%)" if len(f) else ""))


def fill_results(doc_dir):
    """For logged snapshots from earlier days (or today after 4:05 PM), replay the
    S&P 500 minute by minute from the snapshot to the close and score the user's
    exit: did the option reach 2x the ask, best gain seen, and the result of
    selling at the target (config target_gain_pct) else at the close. Option values along the way use the
    snapshot's own implied volatility. Writes fill_updates.json:
    [{doc_id, data}] for the scheduled run to merge into the quote log."""
    import glob
    now = datetime.now(ET)
    out = []
    for f in sorted(glob.glob(str(Path(doc_dir) / "**" / "*.json"), recursive=True)):
        r = json.loads(Path(f).read_text())
        r = r.get("data", r)
        if r.get("after_high") is not None or not r.get("date") or not r.get("price_time"):
            continue
        day = pd.Timestamp(r["date"]).date()
        if day > now.date() or (day == now.date() and now.hour * 60 + now.minute < 16 * 60 + 5):
            continue
        close_hr = CFG.get("early_close_hour", {}).get(str(day), 16)
        g = _dl("^GSPC", start=str(day), end=str(day + pd.Timedelta(days=1)), interval="1m")
        if not len(g):
            continue
        t0 = pd.Timestamp(f"{day} {r['price_time']}", tz=ET)
        end_t = pd.Timestamp(day).tz_localize(ET) + pd.Timedelta(hours=close_hr)
        p = g[(g.index >= t0) & (g.index < end_t)]
        if not len(p):
            continue
        S0, close = float(r.get("xsp_forward") or p.Open.iloc[0] / 10), float(p.Close.iloc[-1]) / 10
        h0 = max((end_t - t0).total_seconds() / 3600, 0.1)
        iv = r.get("option_iv")
        st0 = (iv / 100 * math.sqrt(h0 / CAL_HPY)) if iv else (r.get("vix1d", 15) / 100 * math.sqrt(h0 / VHPY))
        hi = p.High.values / 10; lo = p.Low.values / 10
        # Option volatility follows VIX1D through the day (a fall in VIX1D shrinks option prices).
        vv = _dl("^VIX1D", start=str(day), end=str(day + pd.Timedelta(days=1)), interval="1m")
        vv = vv[(vv.index >= t0 - pd.Timedelta(minutes=20)) & (vv.index < end_t)] if len(vv) else vv
        if len(vv):
            v0 = float(vv.Close[vv.index <= t0].iloc[-1]) if (vv.index <= t0).any() else float(vv.Close.iloc[0])
            vscale = vv.Close.reindex(p.index, method="ffill").bfill().values / v0
        else:
            vscale = np.ones(len(p))
        hrem = np.array([max((end_t - ts).total_seconds() / 3600 - 1 / 60, 0) for ts in p.index])

        def score(K, ask, call, tgt=None):
            if not K or not ask:
                return None
            best = 0.0
            for x_hi, x_lo, hr, vs in zip(hi, lo, hrem, vscale):
                x = x_hi if call else x_lo
                val = (price_st(x, K, st0 * vs * math.sqrt(hr / h0), hr)["call" if call else "put"] if hr > 0.02
                       else (max(x - K, 0) if call else max(K - x, 0)))
                best = max(best, val)
            fin = max(close - K, 0) if call else max(K - close, 0)
            tgt = tgt or ask * (1 + CFG["target_gain_pct"] / 100)   # the target the snapshot was scored with
            fm = CFG.get("fill_margin", 0.0)
            hit = best >= tgt + fm   # must trade past the target to fill
            return {"strike": K, "ask": ask, "target": round(tgt, 2), "hit_target": bool(hit),
                    "hit_2x": bool(best >= 2 * ask + fm), "best_gain_pct": round((best / ask - 1) * 100),
                    "exit_pct": round((tgt / ask - 1) * 100) if hit else round((fin / ask - 1) * 100),
                    "close_pct": round((fin / ask - 1) * 100)}

        data = {"after_high": round(float(hi.max()), 2), "after_low": round(float(lo.min()), 2),
                "close_1m": round(close, 2), "level_at_snapshot_gspc": round(float(p.Open.iloc[0]) / 10, 2)}
        for key, side in (("under1_call", True), ("under1_put", False)):
            o = r.get(key) or {}
            data[key + "_result"] = score(o.get("strike"), o.get("ask"), side, o.get("target"))
        data["atm_call_result"] = score(r.get("strike"), r.get("call_ask"), True)
        data["atm_put_result"] = score(r.get("strike"), r.get("put_ask"), False)
        gm = r.get("gamma") or {}
        if gm.get("magnet_strike"):
            data["gamma_result"] = {"magnet_strike": gm["magnet_strike"], "reached": bool(hi.max() >= gm["magnet_strike"]),
                                    "positive_gamma": gm.get("positive_gamma")}
        out.append({"doc_id": r.get("id") or Path(f).stem, "data": data})
    dest = BASE / "output" / "fill_updates.json"
    dest.write_text(json.dumps(out, indent=1))
    for u in out:
        d = u["data"]
        parts = [f"{k.replace('_result','')}: {'HIT target' if v.get('hit_target', v['hit_2x']) else 'no'} (best {v['best_gain_pct']:+d}%, exit {v['exit_pct']:+d}%)"
                 for k, v in d.items() if k.endswith("_result") and v]
        print(f"{u['doc_id']}: XSP high {d['after_high']}, low {d['after_low']}, close {d['close_1m']} | " + "; ".join(parts))
    print(f"{len(out)} rows -> {dest}")


def score_chain(csv_path, hhmm):
    """Score a chain typed from the user's screenshot: CSV with strike,bid_c,ask_c,bid_p,ask_p.
    Uses live VIX1D and XSP open from Yahoo, today's bucket, and the user's rule
    (ask $0.50-$1.00, sell at the target gain). Prints every candidate ranked by edge and by
    chance of doubling, plus the ATM read."""
    now = datetime.now(ET)
    ch = pd.read_csv(csv_path)
    t = pd.Timestamp(f"{now.date()} {hhmm}", tz=ET)
    close_hr = CFG.get("early_close_hour", {}).get(str(now.date()), 16)
    h = (pd.Timestamp(now.date()).tz_localize(ET) + pd.Timedelta(hours=close_hr) - t).total_seconds() / 3600
    x = _dl("^XSP", period="1d", interval="1m"); x = x[x.index.date == now.date()]
    v = _dl("^VIX1D", period="1d", interval="1m"); v = v[v.index.date == now.date()]
    d = _dl("^VIX", period="10d"); d.index = pd.to_datetime(d.index).date
    vix_prev = float(d.Close[d.index < now.date()].iloc[-1])
    S = forward_from_chain(ch, float(x.Close.iloc[-1]) if len(x) else float(ch.strike.median()))
    op = float(x.Open.iloc[0]) if len(x) else S
    if len(v):
        iv = float(v.Close.iloc[-1])
    else:  # before the open: yesterday's VIX1D close, never the 30-day VIX
        v1 = _dl("^VIX1D", period="10d"); v1.index = pd.to_datetime(v1.index).date
        iv = 0.8 * float(v1.Close[v1.index < now.date()].iloc[-1])  # 9:30 bar is a median 0.79x the prior close
        print("No live VIX1D yet: using 0.8 x yesterday's close (typical drop by the open).")
    K0 = round(S)
    near = ch[(ch.strike >= K0 - 1) & (ch.strike <= K0 + 1)]
    sts = [implied_st((r.bid_c + r.ask_c) / 2, S, r.strike, h, True) for r in near.itertuples()]
    st = float(np.mean([z for z in sts if z]))
    sig = iv / 100 * math.sqrt(h / HPY)
    b, label = bucket(history(), vix_prev, S >= op)
    best, allc = scan_under(b, S, K0, sig, st, h, ch, None)
    regime = regime_scan(b, S, K0, sig, st, h, ch, None, vix_prev, now.date())
    fc, fp, _ = fair(b.z.values, S, K0, sig); fc1, fp1, _ = fair(b.z.values, S + 1, K0, sig)
    r = near[near.strike == K0].iloc[0]
    print(f"XSP {S:.2f} from the options at {hhmm} (open {op:.2f}), {h:.1f} h left, VIX1D {iv:.2f}, VIX prev {vix_prev:.2f}")
    print(f"Option-implied move to close {S*st:.2f} pts (IV {st/math.sqrt(h/8760)*100:.1f}%); bucket {label}, {len(b)} days, up {float((b.z>0).mean()*100):.0f}%")
    cands = [dict(o, side=s) for s, lst in allc.items() for o in lst]
    print(f"\nUnder $1, sell at +{CFG['target_gain_pct']:.0f}% (ranked by edge after fees):")
    for o in sorted(cands, key=lambda o: -o["edge_pct"]):
        print(f"  {o['side']:4s} {o['strike']} ask {o['ask']:.2f} -> sell {o['target']:.2f}: reaches it {o['p_double']:.0f}%, avg exit {o['exit_value']:.2f}, edge {o['edge_pct']:+.0f}%  {o['verdict']}")
    if cands:
        pb = max(cands, key=lambda o: o["p_double"]); eb = max(cands, key=lambda o: o["edge_pct"])
        print(f"Most likely to reach the target: {pb['side']} {pb['strike']} ({pb['p_double']:.0f}%). Best edge: {eb['side']} {eb['strike']} ({eb['edge_pct']:+.0f}%).")
    for ln in shadow_lines(best, regime):
        print(ln)
    print(f"\nATM {K0}: call ask {r.ask_c:.2f} fair {fc:.2f} ({(fc/r.ask_c-1)*100:+.0f}%, {fc1-fc:+.2f}/pt); put ask {r.ask_p:.2f} fair {fp:.2f} ({(fp/r.ask_p-1)*100:+.0f}%, {fp1-fp:+.2f}/pt)")


SOURCE = sys.argv[sys.argv.index("--source") + 1] if "--source" in sys.argv else "scheduled alert"


def main():
    if "--fill" in sys.argv:  # score logged snapshots minute by minute: --fill <dir of log JSON files>
        return fill_results(sys.argv[sys.argv.index("--fill") + 1])
    if "--chain" in sys.argv:  # score a chain typed from a screenshot: --chain file.csv HH:MM
        i = sys.argv.index("--chain")
        return score_chain(sys.argv[i + 1], sys.argv[i + 2])
    if "--close" in sys.argv:  # XSP official close for a date, for the quote log
        day = sys.argv[sys.argv.index("--close") + 1]
        d = _dl("^XSP", start=day, end=str((pd.Timestamp(day) + pd.Timedelta(days=1)).date()))
        print(json.dumps({"date": day, "xsp_close": round(float(d.Close.iloc[0]), 2) if len(d) else None}))
        return
    if "--backtest" in sys.argv:
        for hrs in (HPY, VHPY, CAL_HPY):
            backtest(hrs)
        return
    a = live()
    txt = message(a)
    out = BASE / "output"
    out.mkdir(exist_ok=True)
    (out / "atm_alert.txt").write_text(txt + "\n")
    (out / "quote_log_row.json").write_text(json.dumps(log_row(a), default=str))
    (out / "atm_alert.json").write_text(json.dumps({"atm_now": [a], "generated": datetime.now(timezone.utc).isoformat()}, indent=1, default=str))
    print(txt)


if __name__ == "__main__":
    main()
