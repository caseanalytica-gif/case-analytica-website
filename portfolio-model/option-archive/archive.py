"""XSP same-day option archive: real 1-minute prices from Webull.

Webull keeps expired option contracts queryable for about one week, so each
day's chain has to be saved before it drops off. The Webull connector is an
MCP tool (get_option_bars), so a Claude session fetches the bars and this
script plans the request and turns the saved results into one file per day.

  python3 archive.py plan 2026-12-21 LOW HIGH
      Prints the option symbols to fetch, in batches of 20 (the tool's
      limit): every whole strike from LOW-3 to HIGH+3, calls and puts.
      Fetch each batch with get_option_bars: category US_OPTION,
      timespan M1, count 1200, start_time <date>T13:00:00.000Z,
      end_time <date>T21:15:00.000Z.

  python3 archive.py build 2026-12-21 RESULT_FILE [RESULT_FILE ...]
      Reads the saved get_option_bars results (JSON), keeps that expiry's
      contracts, and writes option-archive/xsp_0dte_<date>.csv.gz
      (time_utc, symbol, side, strike, open, high, low, close, volume).
      Merges with an existing file for the date. Reports contracts, bars
      and any contract whose 9:30 ET bars look cut off.

Bars exist only for minutes with a trade. Times are UTC (9:30 ET is 14:30 UTC
in winter, 13:30 UTC in summer).
"""
import csv
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["time_utc", "symbol", "side", "strike", "open", "high", "low", "close", "volume"]


def symbols(date, low, high):
    d = date.replace("-", "")[2:]
    out = []
    for cp in "CP":
        for k in range(int(low) - 3, int(high) + 4):
            out.append(f"XSP{d}{cp}{k * 1000:08d}")
    return out


def load(path):
    txt = open(path).read()
    try:
        data = json.loads(txt)
    except ValueError:
        data = json.loads(txt[txt.index("["):txt.rindex("]") + 1])
    if isinstance(data, dict):
        data = data.get("result", [data])
    return data


def build(date, files):
    d = date.replace("-", "")[2:]
    path = os.path.join(HERE, f"xsp_0dte_{date}.csv.gz")
    rows = {}
    if os.path.exists(path):
        for r in csv.DictReader(gzip.open(path, "rt")):
            rows[(r["symbol"], r["time_utc"])] = [r[c] for c in COLS]
    for f in files:
        for s in load(f):
            sym = s.get("symbol", "")
            if sym[3:9] != d:
                continue
            for b in s.get("result", []):
                rows[(sym, b["time"])] = [b["time"], sym, sym[9], int(sym[10:]) / 1000,
                                          b["open"], b["high"], b["low"], b["close"], b["volume"]]
    if not rows:
        print(f"{date}: no bars found for this expiry in the files given")
        return 1
    out = sorted(rows.values(), key=lambda r: (r[1], r[0]))
    with gzip.open(path, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(out)
    by = {}
    for r in out:
        if r[0][:10] == date:
            by.setdefault(r[1], []).append(r[0][11:16])
    open_utc = "13:30" if date[5:7] in ("04", "05", "06", "07", "08", "09", "10") else "14:30"
    cut = [s for s, t in by.items() if len(t) >= 1200 and min(t) > open_utc]
    print(f"{date}: {len({r[1] for r in out})} contracts, {len(out)} bars, "
          f"{len(by)} traded on expiry day, {os.path.getsize(path) // 1024} KB -> {os.path.relpath(path)}")
    print(f"cut off before the open: {len(cut)}" + (f" ({', '.join(cut)})" if cut else ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == "plan":
        s = symbols(a[1], float(a[2]), float(a[3]))
        for i in range(0, len(s), 20):
            print(",".join(s[i:i + 20]))
        print(f"{len(s)} symbols, {(len(s) + 19) // 20} calls")
    elif len(a) >= 3 and a[0] == "build":
        sys.exit(build(a[1], a[2:]))
    else:
        print(__doc__)
        sys.exit(2)
