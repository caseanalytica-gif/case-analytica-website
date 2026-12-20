"""Real-time XSP chain from the Webull connector, for atm_model.py --quotes.

  python3 webull_chain.py plan 2026-12-21 730
      Prints today's call and put symbols from 10 below to 10 above the given
      XSP level, in batches of 20 (get_option_snapshot's limit). Fetch each
      batch with get_option_snapshot, category US_OPTION.

  python3 webull_chain.py build OUT.csv RESULT_FILE [RESULT_FILE ...]
      Reads the saved get_option_snapshot results (JSON lists) and writes
      strike,bid_c,ask_c,bid_p,ask_p,oi_c,oi_p. Then run
      atm_model.py --quotes OUT.csv (add --source as usual).
"""
import csv
import json
import sys


def plan(date, level):
    d = date.replace("-", "")[2:]
    k0 = round(float(level))
    s = [f"XSP{d}{cp}{k * 1000:08d}" for k in range(k0 - 10, k0 + 11) for cp in "CP"]
    for i in range(0, len(s), 20):
        print(",".join(s[i:i + 20]))


def build(out, files):
    rows = {}
    for f in files:
        txt = open(f).read()
        data = json.loads(txt[txt.index("["):txt.rindex("]") + 1])
        for o in data:
            sym = o["symbol"]
            k, cp = int(sym[10:]) / 1000, sym[9]
            r = rows.setdefault(k, {})
            r["bid_" + cp.lower()] = float(o.get("bid") or 0)
            r["ask_" + cp.lower()] = float(o.get("ask") or 0)
            r["oi_" + cp.lower()] = int(float(o.get("open_interest") or 0))
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["strike", "bid_c", "ask_c", "bid_p", "ask_p", "oi_c", "oi_p"])
        n = 0
        for k in sorted(rows):
            r = rows[k]
            if all(c in r for c in ("ask_c", "ask_p")):
                w.writerow([k, r["bid_c"], r["ask_c"], r["bid_p"], r["ask_p"], r["oi_c"], r["oi_p"]])
                n += 1
    print(f"{n} strikes with both sides -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "plan":
        plan(a[1], a[2])
    elif len(a) >= 3 and a[0] == "build":
        build(a[1], a[2:])
    else:
        print(__doc__)
        sys.exit(2)
