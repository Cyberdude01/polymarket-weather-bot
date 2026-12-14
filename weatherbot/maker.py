"""Backtest NO bets placed as resting maker (limit) orders instead of taking the ask.

At the entry time (eve: D-1 18:00 local, morn: D 08:00 local) a NO buy order is posted at
(NO price at entry - OFFSET). It counts as filled only if the NO price later trades strictly BELOW the
order price (i.e. the YES price trades through 1 - order price) before the order is cancelled at
WINDOW_END. Price history is 5-minute steps, so a brief touch between steps may be missed; requiring
a trade-through keeps fills conservative. Makers pay no Polymarket fee. Every filled order stakes $1.

Adverse selection is built in: NO orders fill when the bracket's YES price rises, which is
exactly when the bracket is becoming more likely to win.
Uses data/prices.json.gz and the model probabilities in data/backtest_candidates.csv.gz.
"""
import csv, datetime as dt, gzip, json, sys
from zoneinfo import ZoneInfo
from .backtest import price_at

SPLIT = "2026-11-16"
BANDS = [(0.80, 0.90), (0.85, 0.95), (0.90, 0.95), (0.90, 0.98), (0.95, 0.98)]
OFFSETS = [0.0, 0.01, 0.02, 0.03, 0.05]
WINDOWS = {"D 10:00": (0, 10), "D 14:00": (0, 14), "D 23:59": (0, 23.99)}  # (day offset, local hour)
MODEL_MIN = [None, 0.9, 0.97, 0.99]

def load():
    prices = json.load(gzip.open("data/prices.json.gz", "rt"))["events"]
    wx = json.load(open("data/weather.json"))
    model = {}
    with gzip.open("data/backtest_candidates.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["side"] == "NO": model[(r["city"], r["date"], r["setup"], r["bracket"])] = float(r["model_p"])
    return prices, wx, model

def orders(prices, wx, model):
    """One potential order per (event, bracket, setup): NO price at entry, path after entry, outcome."""
    out = []
    for ev in prices.values():
        w = wx.get(ev["city"])
        if not w: continue
        tz = ZoneInfo(w["tz"]); D = dt.date.fromisoformat(ev["date"])
        for setup, entry, mkey in (("eve", dt.datetime.combine(D - dt.timedelta(days=1), dt.time(18), tz), "eve"),
                                   ("morn", dt.datetime.combine(D, dt.time(8), tz), "fresh")):
            ts = entry.timestamp()
            for m in ev["markets"]:
                if not m["h"]: continue
                p = price_at(m["h"], ts)
                if p is None: continue
                no = 1 - p
                if not 0.80 <= no <= 0.98: continue
                ends = {k: dt.datetime.combine(D + dt.timedelta(days=d), dt.time(int(h), int(h % 1 * 60)), tz).timestamp()
                        for k, (d, h) in WINDOWS.items()}
                # lowest NO price (= highest YES price) seen after entry, per window
                after = [(t, 1 - q) for t, q in m["h"] if t > ts]
                low = {k: min((x for t, x in after if t <= e), default=None) for k, e in ends.items()}
                out.append({"city": ev["city"], "date": ev["date"], "setup": setup, "bracket": m["label"],
                            "no": no, "low": low, "win": not m["won"],
                            "model": model.get((ev["city"], ev["date"], mkey, m["label"]))})
    return out

def run(os_, setup, band, off, win, mmin):
    rows = []
    for o in os_:
        if o["setup"] != setup or not band[0] <= o["no"] < band[1]: continue
        if mmin is not None and (o["model"] is None or o["model"] < mmin): continue
        bid = round(o["no"] - off, 3)
        lo = o["low"][win]
        if lo is None or lo >= bid: continue          # needs a trade strictly through the order
        profit = (1 / bid - 1) if o["win"] else -1.0
        rows.append((o["date"], o["win"], profit, bid))
    return rows

def stats(rows):
    n = len(rows)
    if not n: return {"n": 0, "win_pct": None, "roi_pct": None, "profit": 0.0, "avg_price": None}
    pr = sum(r[2] for r in rows)
    return {"n": n, "win_pct": round(100 * sum(r[1] for r in rows) / n, 1), "roi_pct": round(100 * pr / n, 2),
            "profit": round(pr, 2), "avg_price": round(sum(r[3] for r in rows) / n, 3)}

def main(out="data/maker_rules.csv"):
    prices, wx, model = load()
    os_ = orders(prices, wx, model)
    print(f"{len(os_)} potential orders", file=sys.stderr)
    res = []
    for setup in ("eve", "morn"):
        for band in BANDS:
            for off in OFFSETS:
                for win in WINDOWS:
                    for mmin in MODEL_MIN:
                        rows = run(os_, setup, band, off, win, mmin)
                        posted = sum(1 for o in os_ if o["setup"] == setup and band[0] <= o["no"] < band[1]
                                     and (mmin is None or (o["model"] or 0) >= mmin))
                        a = stats([r for r in rows if r[0] < SPLIT]); b = stats([r for r in rows if r[0] >= SPLIT])
                        res.append({"setup": setup, "band": f"{band[0]:.2f}-{band[1]:.2f}", "offset": off,
                                    "cancel_at": win, "model_min": mmin or "", "posted": posted,
                                    **{f"train_{k}": v for k, v in a.items()}, **{f"test_{k}": v for k, v in b.items()}})
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
    return res

if __name__ == "__main__":
    main()
