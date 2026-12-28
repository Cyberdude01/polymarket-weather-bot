"""Backtest YES/NO bracket trades against historical Polymarket prices, with no lookahead.

Two entry times per city-day D (station local time):
  eve   : D-1 18:00, using the forecast issued ~2 days ahead (Open-Meteo previous_day2)
  morn  : D   08:00, using the forecast issued ~1 day ahead  (Open-Meteo previous_day1)
  fresh : D   08:00, using the latest model run published by then (data/fresh_forecasts.json)
Bias and error size (sigma) come only from days whose result was known before the entry time
(eve: days <= D-2, morn: days <= D-1), up to 30 of them.

Entry price = last traded/mid price at or before the entry time (at most 6 h old) plus SLIP for the
spread, and the Polymarket taker fee for weather (0.01 x p x (1-p) per share, taker only) is charged on entry.
Every trade stakes $1. Profit = payout - stake - fee.

Rules are tuned on the first half of the days (TRAIN) and scored on the second half (TEST), so the
reported test results are out of sample.
"""
import csv, datetime as dt, gzip, json, math, statistics as stats, sys
from zoneinfo import ZoneInfo
from .signals import bracket_probs, SIGMA_FLOOR

SLIP = 0.01          # assumed half-spread paid on entry
FEE_RATE = 0.01      # Polymarket weather taker fee rate (feeSchedule rate 0.01, taker only; checked 28 Dec 2026)
MAX_STALE_H = 6
WINDOW, MIN_PRIOR = 30, 7
MODELS = ["ecmwf_ifs025", "gfs_seamless", "icon_seamless", "gem_seamless",
          "jma_seamless", "meteofrance_seamless", "ukmo_seamless"]

def in_bracket(v, lo, hi):
    r = round(v)
    return (lo is None or r >= lo) and (hi is None or r <= hi)

def mid(lo, hi, w):
    return hi - w / 2 if lo is None else lo + w / 2 if hi is None else (lo + hi) / 2

def price_at(h, ts):
    best = None
    for t, p in h:
        if t <= ts: best = (t, p)
        else: break
    if best and ts - best[0] <= MAX_STALE_H * 3600: return best[1]
    return None

def build(prices, pm, wx, fresh=None):
    """One candidate row per (city-day, setup, bracket, side)."""
    by_city = {}
    for r in pm: by_city.setdefault(r["city"], []).append(r)
    cands = []
    for city, rs in sorted(by_city.items()):
        w = wx.get(city)
        if not w: continue
        unit, tz = w["unit"], ZoneInfo(w["tz"]); width = 2 if unit == "F" else 1
        fc = w["forecast_daily_max"]
        days = []
        for r in sorted(rs, key=lambda r: r["date"]):
            d = r["date"]; win = r["winner"]; obs = w["observed_high"].get(d)
            truth = obs if obs is not None and in_bracket(obs, win["lo"], win["hi"]) else mid(win["lo"], win["hi"], width)
            ens = {}
            for lead in (1, 2):
                vals = [fc.get(f"temperature_2m_previous_day{lead}_{m}", {}).get(d) for m in MODELS]
                vals = [v for v in vals if v is not None]
                if len(vals) >= 3: ens[lead] = (stats.mean(vals), max(vals) - min(vals))
            fv = list(((fresh or {}).get(city, {}).get(d) or {}).get("models", {}).values())
            if len(fv) >= 3: ens["F"] = (stats.mean(fv), max(fv) - min(fv))
            days.append({"date": d, "truth": truth, "ens": ens, "slug": r["slug"]})
        for i, x in enumerate(days):
            ev = prices.get(x["slug"])
            if not ev: continue
            D = dt.date.fromisoformat(x["date"])
            for setup, lead, entry, known_upto in (
                    ("eve", 2, dt.datetime.combine(D - dt.timedelta(days=1), dt.time(18), tz), D - dt.timedelta(days=2)),
                    ("morn", 1, dt.datetime.combine(D, dt.time(8), tz), D - dt.timedelta(days=1)),
                    ("fresh", "F", dt.datetime.combine(D, dt.time(8), tz), D - dt.timedelta(days=1))):
                if lead not in x["ens"]: continue
                prior = [y for y in days[:i] if dt.date.fromisoformat(y["date"]) <= known_upto and lead in y["ens"]][-WINDOW:]
                if len(prior) < MIN_PRIOR: continue
                errs = [y["ens"][lead][0] - y["truth"] for y in prior]
                bias = stats.mean(errs)
                sd = stats.pstdev(errs)
                ens, spread = x["ens"][lead]
                mu = ens - bias
                sigma = max(sd, SIGMA_FLOOR[unit], spread / 3)
                # city skill so far: share of prior days the corrected forecast was within half a bracket
                skill = stats.mean(abs(e - bias) <= width / 2 for e in errs)
                ts = entry.timestamp()
                mk = [m for m in ev["markets"] if m["h"]]
                if len(mk) < 3: continue
                px = [price_at(m["h"], ts) for m in mk]
                if sum(p is not None for p in px) < len(mk) - 1: continue
                probs = bracket_probs(mk, mu, sigma)
                fav = max(range(len(mk)), key=lambda j: px[j] or 0)
                top = max(range(len(mk)), key=probs.__getitem__)
                for j, (m, p, q) in enumerate(zip(mk, px, probs)):
                    if p is None: continue
                    gap = min(abs(mu - v) for v in (None if m["lo"] is None else m["lo"] - 0.5,
                                                    None if m["hi"] is None else m["hi"] + 0.5) if v is not None)
                    inside = in_bracket(mu, m["lo"], m["hi"])
                    for side, model_p, mkt in (("YES", q, p), ("NO", 1 - q, 1 - p)):
                        cost = min(0.999, mkt + SLIP)
                        fee = FEE_RATE * cost * (1 - cost)
                        win = m["won"] if side == "YES" else not m["won"]
                        shares = 1 / cost
                        profit = shares * ((1 if win else 0) - cost - fee)
                        cands.append({"city": city, "date": x["date"], "setup": setup, "bracket": m["label"],
                                      "side": side, "price": round(mkt, 4), "cost": round(cost, 4),
                                      "model_p": round(model_p, 4), "edge": round(model_p - cost - fee, 4),
                                      "gap_sigma": round(0 if inside else gap / sigma, 2), "inside": inside,
                                      "model_top": j == top, "mkt_fav": j == fav, "skill": round(skill, 2),
                                      "sigma": round(sigma, 2), "unit": unit, "win": win, "profit": round(profit, 4)})
    return cands

def summary(rows):
    n = len(rows)
    if not n: return {"n": 0, "win_pct": None, "profit": 0, "roi_pct": None, "avg_cost": None, "days": 0}
    pr = sum(r["profit"] for r in rows)
    return {"n": n, "win_pct": round(100 * sum(r["win"] for r in rows) / n, 1), "profit": round(pr, 2),
            "roi_pct": round(100 * pr / n, 1), "avg_cost": round(sum(r["cost"] for r in rows) / n, 3),
            "days": len({r["date"] for r in rows})}

def rule_grid():
    """Each rule is a filter on candidates. Kept small and readable on purpose."""
    rules = []
    for setup in ("eve", "morn", "fresh"):
        # NO on brackets the model calls very unlikely, bought below a price cap
        for pmin in (0.85, 0.9, 0.95, 0.97, 0.99):
            for gap in (0, 1, 1.5, 2, 3):
                for edge in (0, 0.02, 0.05):
                    for cap in (0.90, 0.95, 0.97, 0.99):
                        rules.append({"name": f"NO {setup} model>={pmin} gap>={gap}sd edge>={edge} price<={cap}",
                                      "setup": setup, "side": "NO", "pmin": pmin, "gap": gap, "edge": edge, "cap": cap})
        # YES on the model's top bracket when it beats the price
        for pmin in (0.3, 0.4, 0.5, 0.6):
            for edge in (0.05, 0.1, 0.2):
                for skill in (0, 0.4, 0.5):
                    rules.append({"name": f"YES {setup} top model>={pmin} edge>={edge} skill>={skill}",
                                  "setup": setup, "side": "YES", "pmin": pmin, "edge": edge, "skill": skill, "top": True})
    return rules

def apply(rule, rows):
    out = []
    for r in rows:
        if r["setup"] != rule["setup"] or r["side"] != rule["side"]: continue
        if r["model_p"] < rule["pmin"] or r["edge"] < rule["edge"]: continue
        if rule["side"] == "NO" and (r["gap_sigma"] < rule["gap"] or r["cost"] > rule["cap"]): continue
        if rule["side"] == "YES" and (not r["model_top"] or r["skill"] < rule["skill"]): continue
        out.append(r)
    return out

def main(out="data/backtest"):
    prices = json.load(gzip.open("data/prices.json.gz", "rt"))["events"]
    pm = json.load(open("data/polymarket_resolved.json"))["rows"]
    wx = json.load(open("data/weather.json"))
    import os
    fresh = json.load(open("data/fresh_forecasts.json")) if os.path.exists("data/fresh_forecasts.json") else None
    cands = build(prices, pm, wx, fresh)
    dates = sorted({c["date"] for c in cands})
    split = dates[len(dates) // 2]
    train = [c for c in cands if c["date"] < split]; test = [c for c in cands if c["date"] >= split]
    print(f"{len(cands)} candidate trades, {len(dates)} days; train < {split} <= test", file=sys.stderr)
    res = []
    for rule in rule_grid():
        a, b = summary(apply(rule, train)), summary(apply(rule, test))
        res.append({**{k: v for k, v in rule.items()}, **{f"train_{k}": v for k, v in a.items()},
                    **{f"test_{k}": v for k, v in b.items()}})
    with open(out + "_rules.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for r in res for k in r}, key=lambda k: (k not in ("name",), k)))
        w.writeheader(); w.writerows(res)
    # baselines: every NO / every YES at each setup, and NO on everything priced >= cap
    base = {}
    for setup in ("eve", "morn", "fresh"):
        for side in ("NO", "YES"):
            base[f"all {side} {setup}"] = summary([c for c in test if c["setup"] == setup and c["side"] == side])
        for lo in (0.90, 0.95, 0.97):
            base[f"market-only NO {setup} price>={lo}"] = summary([c for c in test if c["setup"] == setup and c["side"] == "NO" and c["cost"] >= lo])
    json.dump({"split": split, "dates": [dates[0], dates[-1]], "slip": SLIP, "fee_rate": FEE_RATE,
               "baselines_test": base, "n_candidates": len(cands)}, open(out + "_summary.json", "w"), indent=1)
    with gzip.open(out + "_candidates.csv.gz", "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cands[0])); w.writeheader(); w.writerows(cands)
    return cands, res, base, split

if __name__ == "__main__":
    main()
