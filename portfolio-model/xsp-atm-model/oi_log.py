"""All-expiry XSP open interest log (forward test only, started 2026-12-30).

Webull gives only today's open interest, so there is no history to backtest.
Each morning this logs the next expiries' open interest; judge it once enough
days build up, the same way as the direction score.

  python3 oi_log.py plan DATE XSP
      Prints call and put symbols, 10 strikes either side of XSP, for the
      next 5 trading-day expiries from DATE plus the next monthly (third-Friday)
      expiry if it is later, in batches of 20. Fetch each batch with
      mcp__Webull__get_option_snapshot (category US_OPTION) and save it.

  python3 oi_log.py build DATE XSP RESULT_FILE [RESULT_FILE ...]
      Reads the saved snapshot results and writes ../oi-log/oi_DATE.json:
      per expiry and combined, call and put OI, calls/puts ratio, call wall
      (biggest call OI strike), put wall (biggest put OI strike) and max
      pain (inside the logged strikes only). Prints a one-line summary.
"""
import json
import os
import sys
from datetime import date, timedelta

HOLIDAYS = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26",
            "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
OUT = os.environ.get('OI_LOG_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'oi-log')


def expiries(d0):
    d, out = date.fromisoformat(d0), []
    while len(out) < 5:
        if d.weekday() < 5 and d.isoformat() not in HOLIDAYS:
            out.append(d)
        d += timedelta(days=1)
    y, m = int(d0[:4]), int(d0[5:7])
    while True:
        f = date(y, m, 15)
        while f.weekday() != 4:
            f += timedelta(days=1)
        if f.isoformat() in HOLIDAYS:
            f -= timedelta(days=1)
        if f >= out[0]:
            break
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    if f > out[-1]:
        out.append(f)
    return out


def plan(d0, level):
    k0 = round(float(level))
    s = [f"XSP{e.strftime('%y%m%d')}{cp}{k * 1000:08d}"
         for e in expiries(d0) for k in range(k0 - 10, k0 + 11) for cp in "CP"]
    for i in range(0, len(s), 20):
        print(",".join(s[i:i + 20]))
    print(f"# {len(s)} symbols, {(len(s) + 19) // 20} calls", file=sys.stderr)


def stats(rows, level):
    ks = sorted(rows)
    c = sum(r.get("C", 0) for r in rows.values())
    p = sum(r.get("P", 0) for r in rows.values())
    if not ks:
        return {}
    cw = max(ks, key=lambda k: rows[k].get("C", 0))
    pw = max(ks, key=lambda k: rows[k].get("P", 0))
    pain = {s: sum(rows[k].get("C", 0) * max(0, s - k) + rows[k].get("P", 0) * max(0, k - s) for k in ks) for s in ks}
    mp = min(ks, key=lambda s: pain[s])
    return {"call_oi": c, "put_oi": p, "call_put_ratio": round(c / p, 2) if p else None,
            "call_wall": cw, "put_wall": pw, "max_pain": mp,
            "max_pain_vs_xsp": round(mp - level, 2), "strikes": len(ks)}


def build(d0, level, files):
    level = float(level)
    by = {}
    for f in files:
        txt = open(f).read()
        for o in json.loads(txt[txt.index("["):txt.rindex("]") + 1]):
            sym = o["symbol"]
            e, cp, k = sym[3:9], sym[9], int(sym[10:]) / 1000
            by.setdefault(e, {}).setdefault(k, {})[cp] = int(float(o.get("open_interest") or 0))
    allr = {}
    for e in by.values():
        for k, r in e.items():
            a = allr.setdefault(k, {})
            for cp, v in r.items():
                a[cp] = a.get(cp, 0) + v
    row = {"date": d0, "xsp": level,
           "expiries": {f"20{e[:2]}-{e[2:4]}-{e[4:]}": stats(r, level) for e, r in sorted(by.items())},
           "combined": stats(allr, level)}
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"oi_{d0}.json")
    json.dump(row, open(path, "w"), indent=1)
    c = row["combined"]
    print(f"{len(by)} expiries -> {os.path.normpath(path)}: calls/puts {c.get('call_put_ratio')}, "
          f"call wall {c.get('call_wall')}, put wall {c.get('put_wall')}, max pain {c.get('max_pain')} "
          f"({c.get('max_pain_vs_xsp'):+.2f} vs XSP {level})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "plan":
        plan(a[1], a[2])
    elif len(a) >= 4 and a[0] == "build":
        build(a[1], a[2], a[3:])
    else:
        print(__doc__)
        sys.exit(2)
