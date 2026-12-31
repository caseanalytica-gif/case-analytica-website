"""XSP same-day paper trading bot. Paper only: it never sends an order anywhere.

Rules come from the XSP model (portfolio-model/CLAUDE.md): buy one single XSP
option whose model verdict is UPSIDE and whose ask is $0.50-1.00 (calls only
since 2026-12-29, config "sides"; shadow trades still take either side), the
call when both sides qualify, sell at +200% (a resting limit at 3x the fill) or hold to
expiry. Monthly stops: -$400, or after +$300 stop once the month falls to half
its peak. 1 contract, 2 once the paper account has netted $1,500.

  python3 paper_bot.py tick ROW.json [--ledger L]   decide/open from a scored
        snapshot (xsp-atm-model/output/quote_log_row.json) and mark open trades
        add --chain /tmp/webull_chain.csv to mark open trades at any strike
  python3 paper_bot.py hits BARS.json [...]          close open trades (and shadow)
        whose 1-minute high reached the target + $0.02 after entry, at the target
  python3 paper_bot.py settle DATE XSP_CLOSE         expire open trades at intrinsic
  python3 paper_bot.py replay QUOTES_FILE ARCHIVE_DIR [--any-verdict]
        replay the bot on logged snapshots, exits from real 1-minute bars
  python3 paper_bot.py latefade DATE HH:MM XSP XSP_1030 VIX1D --chain CSV
        3:30 PM late-fade shadow (log only, never counts toward the paper
        account): if |XSP - XSP_1030| is at least config latefade
        min_move_sigma 30-minute VIX1D sigmas, buy the ATM option against
        the move at the ask, sell at 3x or hold to expiry
  python3 paper_bot.py report [--ledger L]
  python3 paper_bot.py dbrows [--ledger L]   writes output/db_rows.json: one
        {path, data} per trade and skip for the Quote Log page's Paper bot tab
        (collection paper_trades); write them with db_write "set"
"""
import argparse, glob, gzip, json, math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))


def load_ledger(p):
    return json.load(open(p)) if os.path.exists(p) else {"trades": []}


def save_ledger(p, L):
    json.dump(L, open(p, "w"), indent=1)


def pnl(t):
    if t.get("exit") is None:
        return None
    # No closing trade (so no closing fee) when the option expires worthless.
    sides = 1 if (t["exit"] == 0 and str(t.get("how") or "").startswith("expired")) else 2
    fee = sides * CFG["fee_per_contract_side"] * t["qty"]
    return round((t["exit"] - t["entry"]) * 100 * t["qty"] - fee, 2)


def month_state(L, month):
    """Closed P&L this month, its peak, and whether trading is stopped."""
    run, peak = 0.0, 0.0
    for t in sorted(L["trades"], key=lambda t: t["opened"]):
        if t["opened"][:7] != month or pnl(t) is None:
            continue
        run += pnl(t); peak = max(peak, run)
    stopped = run <= CFG["month_stop_loss"] or (
        peak >= CFG["month_trail_start"] and run <= peak * CFG["month_trail_keep"])
    return round(run, 2), round(peak, 2), stopped


def net_total(L):
    return sum(pnl(t) or 0 for t in L["trades"])


def pick(row, any_verdict=False, sides=("call", "put")):
    """The option the rules buy from one scored snapshot, or (None, reason)."""
    ok = []
    for side in sides:
        u = row.get(f"under1_{side}") or {}
        ask = u.get("ask")
        if not ask:
            continue
        if not (CFG["min_ask"] <= ask <= CFG["max_ask"]):
            continue
        if not any_verdict and u.get("verdict") != "UPSIDE":
            continue
        ok.append((side, u))
    if not ok:
        what = "option" if len(sides) == 2 else sides[0]
        return None, f"no {'qualifying' if any_verdict else 'UPSIDE'} {what} with ask $0.50-1.00"
    if len(ok) == 2 and CFG["prefer_call_on_tie"]:
        ok = [o for o in ok if o[0] == "call"]
    side, u = ok[0]
    return {"side": side, "strike": u["strike"], "ask": u["ask"]}, "ok"


def symbol(date, side, strike):
    return f"XSP{date.replace('-', '')[2:]}{'C' if side == 'call' else 'P'}{int(round(strike * 1000)):08d}"


def try_open(L, row, any_verdict=False, shadow=False):
    date, t = row["date"], row.get("price_time", "")
    lo, hi = CFG["entry_window_et"]
    if not (lo <= t <= hi):
        return f"outside entry window {lo}-{hi}"
    if CFG["one_trade_per_day"] and any(x["opened"][:10] == date for x in L["trades"]):
        return "already traded today"
    if not shadow:
        run, peak, stopped = month_state(L, date[:7])
        if stopped:
            return f"month stopped (P&L {run}, peak {peak})"
    p, why = pick(row, any_verdict, ("call", "put") if shadow else tuple(CFG.get("sides", ["call", "put"])))
    if not p:
        return why
    qty = 1 if shadow else CFG["contracts_scaled"] if net_total(L) >= CFG["scale_after_net"] else CFG["contracts_base"]
    tr = {"opened": f"{date} {t}", "symbol": symbol(date, p["side"], p["strike"]),
          "side": p["side"], "strike": p["strike"], "qty": qty, "entry": p["ask"],
          "target": round(p["ask"] * CFG["target_mult"], 2), "exit": None, "how": None,
          "snapshot": row.get("id")}
    L["trades"].append(tr)
    return f"PAPER BUY {qty} {tr['symbol']} at {tr['entry']:.2f}, sell limit {tr['target']:.2f}, else hold to expiry"


def atm_iv(row):
    """Annualized vol implied by the ATM straddle mid in a scored snapshot."""
    try:
        S, h = float(row["xsp_forward"]), float(row["hours_left"])
        strad = (row["call_bid"] + row["call_ask"] + row["put_bid"] + row["put_ask"]) / 2
        return round(strad / (0.8 * S * math.sqrt(h / 1638)) * 100, 2) if h > 0 else None
    except (KeyError, TypeError, ValueError):
        return None


def vol_warning(L, row):
    """Warn when live ATM vol jumps between checks: the 15-minute-late VIX1D
    may be stale. Context only; never changes a decision."""
    iv = atm_iv(row)
    if iv is None:
        return None
    prev = L.get("vol_last")
    L["vol_last"] = {"date": row["date"], "time": row.get("price_time"), "iv": iv}
    if not prev or prev["date"] != row["date"] or not prev.get("iv"):
        return None
    ch = iv / prev["iv"] - 1
    if ch >= CFG["vol_warn_rise"] or ch <= -CFG["vol_warn_fall"]:
        msg = (f"Volatility moving fast: live ATM vol {prev['iv']:.1f} at {prev['time']} -> {iv:.1f} "
               f"({ch * 100:+.0f}%). VIX1D may be stale; a TradingView VIX1D screenshot helps. "
               f"Decision unchanged.")
        L.setdefault("warnings", []).append({"date": row["date"], "time": row.get("price_time"), "reason": msg})
        return msg
    return None


def load_chain(path):
    """Full chain CSV (strike,bid_c,ask_c,bid_p,ask_p,...) as chain_near-style rows."""
    import csv
    out = {}
    for r in csv.DictReader(open(path)):
        k = float(r["strike"])
        out[k] = {"strike": k, "call_bid": float(r["bid_c"]), "call_ask": float(r["ask_c"]),
                  "put_bid": float(r["bid_p"]), "put_ask": float(r["ask_p"])}
    return out


def mark(L, row, key="trades", chain=None):
    out = []
    near = {c["strike"]: c for c in row.get("chain_near") or []}
    near.update(chain or {})
    for t in L.get(key, []):
        if t["exit"] is not None or t["opened"][:10] != row["date"]:
            continue
        c = near.get(float(t["strike"]))
        if not c:
            continue
        bid = c[f"{t['side']}_bid"]
        if bid >= t["target"]:
            t["exit"], t["how"] = t["target"], f"target hit {row.get('price_time')}"
            out.append(f"PAPER SOLD {t['symbol']} at {t['target']:.2f}: {pnl(t):+.2f}")
        else:
            t["last_bid"], t["last_mark"] = bid, f"{row['date']} {row.get('price_time')}"
            out.append(f"open {t['symbol']} bid {bid:.2f} vs entry {t['entry']:.2f}")
    return out


def hits(L, files, slip=0.02):
    """Close open trades whose 1-minute bar high reached target + slip (fill rule)
    after entry, at the target, timed at the first such bar. Bars: Webull
    get_option_bars M1 output (list of {symbol, result:[{time, high}]})."""
    bars = defaultdict(list)
    for f in files:
        for s in json.load(open(f)):
            bars[s["symbol"]] += s.get("result") or []
    out = []
    for key in ("trades", "shadow", "latefade"):
        for t in L.get(key, []):
            if t["exit"] is not None or t["symbol"] not in bars:
                continue
            got = sorted((et_hhmm(b["time"]), b) for b in bars[t["symbol"]]
                         if et_date(b["time"]) == t["opened"][:10] and et_hhmm(b["time"]) > t["opened"][11:16]
                         and float(b["high"]) >= t["target"] + slip)
            if got:
                hhmm, b = got[0]
                t["exit"], t["how"] = t["target"], f"target hit {hhmm} (1-min high {float(b['high']):.2f})"
                out.append(f"{'' if key == 'trades' else key + ': '}SOLD {t['symbol']} at {t['target']:.2f} {hhmm}: {pnl(t):+.2f}")
    return out


def settle(L, date, close, key="trades"):
    out = []
    for t in L.get(key, []):
        if t["exit"] is None and t["opened"][:10] == date:
            k = float(t["strike"])
            t["exit"] = round(max(0.0, close - k) if t["side"] == "call" else max(0.0, k - close), 2)
            t["how"] = f"expired, XSP {close}"
            out.append(f"{t['symbol']} expired at {t['exit']:.2f}: {pnl(t):+.2f}")
    return out


def report(L):
    sh = [t for t in L.get("shadow", []) if pnl(t) is not None]
    tail = (f"\nShadow (any qualifying option, no UPSIDE needed): {len(sh)} closed, "
            f"{sum(pnl(t) > 0 for t in sh)} won, net {sum(pnl(t) for t in sh):+.2f}") if sh else ""
    lf = [t for t in L.get("latefade", []) if pnl(t) is not None]
    if lf:
        tail += (f"\nLate fade (3:30 shadow, log only): {len(lf)} closed, "
                 f"{sum(pnl(t) > 0 for t in lf)} won, net {sum(pnl(t) for t in lf):+.2f}")
    return _report(L) + tail


def restore(L, export_file):
    """Rebuild trades and shadow trades from a db_list export of the Paper bot
    tab (collection paper_trades), the durable record."""
    for line in open(export_file):
        i = line.find("{")
        if i < 0:
            continue
        try:
            d = json.loads(line[i:]).get("data") or {}
        except (ValueError, AttributeError):
            continue
        if d.get("test") or d.get("type") not in ("trade", "shadow", "latefade") or not d.get("opened"):
            continue
        t = {k: d.get(k) for k in ("opened", "symbol", "side", "strike", "qty", "entry", "target", "exit", "how", "last_bid", "last_mark", "move_sigma")}
        L.setdefault({"trade": "trades"}.get(d["type"], d["type"]), []).append(t)
    for k in ("trades", "shadow", "latefade"):
        L.setdefault(k, []).sort(key=lambda t: t["opened"])
    return L


def latefade(L, date, hhmm, xsp, xsp1030, vix1d, chain):
    """3:30 PM late-fade shadow trade. Tested 2026-12-31: the last 30 minutes
    went against the 10:30-3:30 move 59.6% on the biggest 40% of days (p
    0.0017 of 13 tests); ATM fade option at real 3:30 prices +$19 a trade on 2
    years hourly, +$15 on 5-minute bars, but -$16 on 11 real archive days.
    Log only: never in the paper account, month stops or contract size."""
    c = CFG["latefade"]
    hours = json.load(open(os.path.join(HERE, "..", "xsp-atm-model", "config.json")))["vix1d_hours_per_year"]
    sig = xsp * vix1d / 100 * math.sqrt(0.5 / hours)
    move = xsp - xsp1030
    z = abs(move) / sig if sig > 0 else 0.0
    log = L.setdefault("latefade_log", [])
    if any(x["date"] == date for x in log) or any(t["opened"][:10] == date for t in L.get("latefade", [])):
        return "late fade: already logged today"
    side = "put" if move > 0 else "call"
    entry = {"date": date, "time": hhmm, "xsp": xsp, "xsp_1030": xsp1030, "vix1d": vix1d,
             "sigma": round(sig, 3), "move_sigma": round(z, 2), "side": side}
    if not (c["window_et"][0] <= hhmm <= c["window_et"][1]):
        entry["reason"] = f"outside {c['window_et'][0]}-{c['window_et'][1]}"
    elif z < c["min_move_sigma"]:
        entry["reason"] = f"10:30-now move {move:+.2f} is {z:.2f} sigma, under {c['min_move_sigma']}"
    else:
        k = float(round(xsp))
        q = (chain or {}).get(k)
        ask = q and q[f"{side}_ask"]
        if not ask or ask <= 0:
            entry["reason"] = f"no {side} quote at {k:.0f}"
        else:
            L.setdefault("latefade", []).append({
                "opened": f"{date} {hhmm}", "symbol": symbol(date, side, k), "side": side, "strike": k,
                "qty": 1, "entry": ask, "target": round(ask * CFG["target_mult"], 2), "exit": None,
                "how": None, "move_sigma": round(z, 2)})
            entry["reason"] = "traded"
            log.append(entry)
            return (f"late fade: would buy 1 {symbol(date, side, k)} at {ask:.2f} (move {move:+.2f}, "
                    f"{z:.2f} sigma), sell limit {ask * CFG['target_mult']:.2f}, else expiry. Log only.")
    log.append(entry)
    return "late fade: no trade, " + entry["reason"]


def _report(L):
    rows = [t for t in L["trades"] if pnl(t) is not None]
    lines = [f"Paper trades closed: {len(rows)}, open: {len(L['trades']) - len(rows)}"]
    if rows:
        w = [t for t in rows if pnl(t) > 0]
        lines.append(f"Wins {len(w)} of {len(rows)} ({len(w) / len(rows) * 100:.0f}%), net {sum(pnl(t) for t in rows):+.2f}")
        by = defaultdict(float)
        for t in rows:
            by[t["opened"][:7]] += pnl(t)
        lines += [f"  {m}: {v:+.2f}" for m, v in sorted(by.items())]
        for t in rows:
            lines.append(f"  {t['opened']} {t['symbol']} x{t['qty']} {t['entry']:.2f} -> {t['exit']:.2f} ({t['how']}) {pnl(t):+.2f}")
    return "\n".join(lines)


def load_archive(d, date):
    f = os.path.join(d, f"xsp_0dte_{date}.csv.gz")
    if not os.path.exists(f):
        return None
    import csv
    bars = defaultdict(list)
    for r in csv.DictReader(gzip.open(f, "rt")):
        bars[r["symbol"]].append(r)
    return bars


def et_hhmm(ts_utc):
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo
    dt = datetime.fromisoformat(ts_utc.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return dt.strftime("%H:%M")


def et_date(ts_utc):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.fromisoformat(ts_utc.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")


def replay(quotes_file, archive_dir, any_verdict):
    rows = []
    for line in open(quotes_file):
        i = line.find("{")
        if i < 0:
            continue
        try:
            d = json.loads(line[i:])
        except ValueError:
            continue
        r = d.get("data", d)
        if isinstance(r, dict) and r.get("date") and r.get("price_time"):
            rows.append(r)
    rows.sort(key=lambda r: (r["date"], r["price_time"]))
    L = {"trades": []}
    log = []
    for r in rows:
        bars = load_archive(archive_dir, r["date"])
        if bars is None:
            continue
        msg = try_open(L, r, any_verdict)
        if not msg.startswith("PAPER BUY"):
            continue
        t = L["trades"][-1]
        b = [x for x in bars.get(t["symbol"], []) if et_hhmm(x["time_utc"]) > r["price_time"]]
        if not b:
            L["trades"].pop(); continue
        hit = next((x for x in b if float(x["high"]) >= t["target"]), None)
        if hit:
            t["exit"], t["how"] = t["target"], f"target hit {et_hhmm(hit['time_utc'])}"
        else:
            t["exit"], t["how"] = float(b[-1]["close"]), f"held to close {et_hhmm(b[-1]['time_utc'])}"
        log.append(f"{r['date']} {r['price_time']} {msg}")
    days = sorted({r['date'] for r in rows if load_archive(archive_dir, r['date']) is not None})
    return f"Replay over {len(days)} archived days ({days[0] if days else ''} to {days[-1] if days else ''})\n" + "\n".join(log) + "\n" + report(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--ledger", default=os.path.join(HERE, "ledger.json"))
    ap.add_argument("--any-verdict", action="store_true")
    ap.add_argument("--chain", help="full chain CSV, so open trades far from the money are marked too")
    a = ap.parse_args()
    if a.cmd == "replay":
        print(replay(a.args[0], a.args[1], a.any_verdict)); return
    if a.cmd == "restore":
        if os.path.exists(a.ledger):
            print("ledger present, kept as is"); return
        L = restore({"trades": [], "shadow": []}, a.args[0])
        save_ledger(a.ledger, L)
        print(f"ledger rebuilt from the page: {len(L['trades'])} trades, {len(L['shadow'])} shadow"); return
    L = load_ledger(a.ledger)
    if a.cmd == "tick":
        row = json.load(open(a.args[0]))
        if not row:
            print("empty snapshot"); return
        chain = load_chain(a.chain) if a.chain else None
        msg = try_open(L, row)
        out = [msg] + mark(L, row, chain=chain)
        S = {"trades": L.setdefault("shadow", [])}
        smsg = try_open(S, row, any_verdict=True, shadow=True)
        out += [f"shadow: {x}" for x in mark(L, row, "shadow", chain)]
        if smsg.startswith("PAPER BUY"):
            out.append("shadow: " + smsg.replace("PAPER BUY", "would buy"))
        w = vol_warning(L, row)
        if w:
            out.append(w)
        if not msg.startswith("PAPER BUY"):
            L.setdefault("skips", []).append({"date": row["date"], "time": row.get("price_time"), "reason": msg})
        save_ledger(a.ledger, L); print("\n".join(out))
    elif a.cmd == "hits":
        out = hits(L, a.args)
        save_ledger(a.ledger, L); print("\n".join(out) or "no target reached")
    elif a.cmd == "settle":
        out = settle(L, a.args[0], float(a.args[1])) + [
            "shadow: " + x for x in settle(L, a.args[0], float(a.args[1]), "shadow")] + [
            "late fade: " + x for x in settle(L, a.args[0], float(a.args[1]), "latefade")]
        save_ledger(a.ledger, L); print("\n".join(out) or "nothing open")
    elif a.cmd == "latefade":
        date, hhmm, xsp, x1030, v = a.args[0], a.args[1], float(a.args[2]), float(a.args[3]), float(a.args[4])
        msg = latefade(L, date, hhmm, xsp, x1030, v, load_chain(a.chain) if a.chain else None)
        save_ledger(a.ledger, L); print(msg)
    elif a.cmd == "dbrows":
        rows = []
        for t in L["trades"]:
            d = {k: t.get(k) for k in ("opened", "symbol", "side", "strike", "qty", "entry", "target", "exit", "how", "last_bid", "last_mark")}
            d.update(type="trade", test=False, pnl=pnl(t))
            rows.append({"path": "paper_trades/" + t["opened"].replace(" ", "_").replace(":", ""), "data": d})
        for t in L.get("shadow", []):
            d = {k: t.get(k) for k in ("opened", "symbol", "side", "strike", "qty", "entry", "target", "exit", "how", "last_bid", "last_mark")}
            d.update(type="shadow", test=False, pnl=pnl(t))
            rows.append({"path": "paper_trades/shadow_" + t["opened"].replace(" ", "_").replace(":", ""), "data": d})
        for t in L.get("latefade", []):
            d = {k: t.get(k) for k in ("opened", "symbol", "side", "strike", "qty", "entry", "target", "exit", "how", "last_bid", "last_mark", "move_sigma")}
            d.update(type="latefade", test=False, pnl=pnl(t))
            rows.append({"path": "paper_trades/latefade_" + t["opened"].replace(" ", "_").replace(":", ""), "data": d})
        for k in L.get("latefade_log", []):
            if k.get("reason") != "traded":
                rows.append({"path": f"paper_trades/latefadeskip_{k['date']}",
                             "data": {"type": "latefade_skip", "date": k["date"], "time": k["time"],
                                      "move_sigma": k["move_sigma"], "reason": k["reason"]}})
        for k in L.get("skips", []):
            rows.append({"path": f"paper_trades/skip_{k['date']}_{str(k['time']).replace(':', '')}",
                         "data": {"type": "skip", "date": k["date"], "time": k["time"], "reason": k["reason"]}})
        for k in L.get("warnings", []):
            rows.append({"path": f"paper_trades/warn_{k['date']}_{str(k['time']).replace(':', '')}",
                         "data": {"type": "warn", "date": k["date"], "time": k["time"], "reason": k["reason"]}})
        os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
        json.dump(rows, open(os.path.join(HERE, "output", "db_rows.json"), "w"), indent=1)
        print(f"{len(rows)} rows -> output/db_rows.json")
    elif a.cmd == "report":
        print(report(L))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
