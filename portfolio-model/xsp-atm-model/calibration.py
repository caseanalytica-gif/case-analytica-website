"""Nightly calibration report for the XSP ATM model and the daily direction forecasts.

Usage: ../venv/bin/python calibration.py <quotes dir> <forecasts dir>
Both dirs hold JSON documents exported from the quote log artifact
(ArtifactData list with out_dir). Writes output/forecast_updates.json
(results for forecasts that have a close now) and prints the report.
It judges the model on real logged quotes, not on backtests.
"""
import glob, json, math, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yfinance as yf

BASE = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")


def load(d):
    rows = []
    for f in sorted(glob.glob(str(Path(d) / "**" / "*.json"), recursive=True)):
        try:
            r = json.loads(Path(f).read_text())
        except Exception:
            continue
        r = r.get("data", r)
        r.setdefault("id", Path(f).stem)
        rows.append(r)
    return rows


def xsp_close(day):
    d = yf.download("^XSP", start=day, end=str((pd.Timestamp(day) + pd.Timedelta(days=1)).date()), progress=False)
    if len(d):
        c = d["Close"]
        return round(float(c.iloc[0, 0] if hasattr(c, "columns") else c.iloc[0]), 2)
    return None


def quotes_section(rows):
    lines = []
    scored = [r for r in rows if r.get("after_high") is not None]
    lines.append(f"Quote log: {len(rows)} snapshots, {len(scored)} scored to the close "
                 f"({sum(1 for r in rows if r.get('source') == 'scheduled log')} from fixed-time logging).")
    for side, key in (("Under-$1 calls", "under1_call"), ("Under-$1 puts", "under1_put")):
        pr = [(r[key], r[key + "_result"]) for r in scored if r.get(key) and r.get(key + "_result")]
        if not pr:
            lines.append(f"- {side}: no scored snapshots yet.")
            continue
        pred = np.mean([o.get("p_double", np.nan) for o, _ in pr])
        hit = np.mean([res.get("hit_target", res["hit_2x"]) for _, res in pr]) * 100
        ex = np.mean([res["exit_pct"] for _, res in pr])
        edge = np.mean([o.get("edge_pct", np.nan) for o, _ in pr])
        up = [res["exit_pct"] for o, res in pr if o.get("verdict") == "UPSIDE"]
        lines.append(f"- {side}: {len(pr)} scored. Model said doubles {pred:.0f}%, real {hit:.0f}%. "
                     f"Model edge {edge:+.0f}%, real result at +100% exit {ex:+.0f}% before fees. "
                     f"UPSIDE-flagged: {len(up)}" + (f", real {np.mean(up):+.0f}%." if up else "."))
    for side, ask, fair, key in (("ATM calls", "call_ask", "call_fair", "atm_call_result"),
                                 ("ATM puts", "put_ask", "put_fair", "atm_put_result")):
        pr = [r for r in scored if r.get(key) and r.get(ask) and r.get(fair)]
        if pr:
            gap = np.mean([(r[fair] / r[ask] - 1) * 100 for r in pr])
            real = np.mean([r[key]["exit_pct"] for r in pr])
            lines.append(f"- {side}: {len(pr)} scored. Fair vs ask {gap:+.0f}%, real result at +100% exit {real:+.0f}%.")
    est = [(r["call_ask"] + r["put_ask"]) / (r["vix1d_est_call"] + r["vix1d_est_put"])
           for r in rows if r.get("call_ask") and r.get("put_ask") and r.get("vix1d_est_call") and r.get("vix1d_est_put")]
    if est:
        lines.append(f"- Real ATM straddle vs the VIX1D estimate: {np.mean(est):.2f}x on average over {len(est)} snapshots "
                     "(1.00 means the estimate is right; recalibrate vix1d_hours_per_year if it drifts).")
    if len(scored) < 20:
        lines.append(f"- Too few scored snapshots to judge ({len(scored)}); treat these as early readings.")
    return lines


def forecasts_section(rows):
    lines, updates = [], []
    now = datetime.now(ET)
    for r in rows:
        if r.get("result_close") is None and r.get("date"):
            day = r["date"]
            if pd.Timestamp(day).date() < now.date() or (pd.Timestamp(day).date() == now.date() and now.hour * 60 + now.minute >= 16 * 60 + 5):
                c = xsp_close(day)
                if c is not None and r.get("xsp_level") is not None:
                    up = c > r["xsp_level"]
                    p = r.get("prob_up", 0.5)
                    call = r.get("call", "")
                    correct = None if "NO CALL" in call else (up == (p > 0.5))
                    data = {"result_close": c, "closed_up": bool(up), "brier": round((p - (1 if up else 0)) ** 2, 4),
                            "brier_base": round((r.get("base_rate_up", 0.5) - (1 if up else 0)) ** 2, 4), "correct": correct}
                    r.update(data)
                    updates.append({"doc_id": r["id"], "data": data})
    done = [r for r in rows if r.get("result_close") is not None]
    lines.append(f"Direction forecasts: {len(rows)} made, {len(done)} scored.")
    if done:
        b = np.mean([r["brier"] for r in done]); bb = np.mean([r["brier_base"] for r in done])
        calls = [r for r in done if r.get("correct") is not None]
        lines.append(f"- Brier score {b:.3f} vs {bb:.3f} for the base rate alone (lower is better; the model adds value only if it is lower).")
        lines.append(f"- Directional calls: {len(calls)}, right {sum(r['correct'] for r in calls)}; NO CALL days: {len(done) - len(calls)}.")
        df = pd.DataFrame({"p": [r["prob_up"] for r in done], "up": [r["closed_up"] for r in done]})
        df["bin"] = pd.cut(df.p, [0, .4, .45, .55, .6, 1])
        for k, g in df.groupby("bin", observed=True):
            lines.append(f"  said {k}: {len(g)} days, closed up {g.up.mean() * 100:.0f}%")
    for r in done[-5:]:
        lines.append(f"- {r['date']} {r.get('time', '')}: {r.get('call')} (p up {r.get('prob_up')}), level {r.get('xsp_level')}, close {r['result_close']}"
                     + ("" if r.get("correct") is None else (", right" if r["correct"] else ", wrong")))
    return lines, updates


def fit_shadow(rows):
    """Fix B: real exit value / model exit value for the logged under-$1 call and put.
    Written to output/log_calibration.json; the alert shows it as a shadow edge only."""
    out, lines = {}, []
    for side, key in (("call", "under1_call"), ("put", "under1_put")):
        pr = []
        for r in rows:
            o, res = r.get(key), r.get(key + "_result")
            mv = (o or {}).get("exit_value", (o or {}).get("avg_exit"))
            if o and res and mv and o.get("ask"):
                pr.append((str(r.get("id", ""))[:10], o["ask"] * (1 + res["exit_pct"] / 100), mv))
        if not pr:
            continue
        real, model = np.array([x[1] for x in pr]), np.array([x[2] for x in pr])
        h = len(pr) // 2
        m1 = real[:h].sum() / model[:h].sum() if h else float("nan")
        m2 = real[h:].sum() / model[h:].sum()
        out[side] = {"mult": round(float(real.sum() / model.sum()), 3), "n": len(pr), "days": len({x[0] for x in pr}),
                     "halves": [round(float(m1), 3), round(float(m2), 3)]}
        lines.append(f"- Shadow fit, under-$1 {side}s: real exit {out[side]['mult']:.2f}x the model's ({len(pr)} snapshots, "
                     f"{out[side]['days']} days, halves {m1:.2f}/{m2:.2f}). Shadow only.")
    return out, lines


def main():
    qdir, fdir = sys.argv[1], sys.argv[2]
    q, f = load(qdir), load(fdir)
    flines, updates = forecasts_section(f)
    (BASE / "output").mkdir(exist_ok=True)
    (BASE / "output" / "forecast_updates.json").write_text(json.dumps(updates, indent=1))
    now = datetime.now(ET)
    print(f"XSP calibration report {now:%Y-%m-%d %H:%M} ET")
    cal, clines = fit_shadow(q)
    (BASE / "output" / "log_calibration.json").write_text(json.dumps(cal, indent=1))
    for ln in quotes_section(q) + clines + [""] + flines:
        print(ln)
    print("Judged on real logged quotes and closes. Statistical pattern, not investment advice.")


if __name__ == "__main__":
    main()
