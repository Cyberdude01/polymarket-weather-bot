"""Daily bet signals: bias-corrected multi-model forecast -> probability per bracket -> edge vs live price.

For each city's open market (today and the next two days, station local time):
  1. Average the latest run of 7 global models for that day's high at the resolution station.
  2. Subtract the city's 30-day bias and spread the estimate by its 30-day error (sigma).
  3. For today, nothing below the high already reported by the station is possible.
  4. Compare each bracket's probability with the order book: YES costs the best ask, NO costs 1 - best bid.
Paper-trading research output, not financial advice.
"""
import datetime as dt, json, math, sys, time
from zoneinfo import ZoneInfo
from .polymarket import GAMMA, get as pm_get, fetch_event, parse_bracket
from .weather import MODELS, OVERRIDES, airports, get, observed_high

MIN_EDGE = 0.08        # minimum edge (probability points) to flag a trade
NO_MAX_PROB = 0.12     # NO only on brackets the model gives at most this chance
YES_MIN_PROB = 0.35    # YES only on brackets the model gives at least this chance
MIN_LIQUIDITY = 200    # USD of liquidity on the bracket
RELIABLE_30D = 40      # walk-forward 30-day hit rate (%) for a city to get YES signals
MAX_SPREAD_BRACKETS = 3  # skip when models disagree by more than this many bracket widths
SIGMA_FLOOR = {"F": 1.2, "C": 0.6}
TODAY_CUTOFF_HOUR = 12  # after local noon the market sees the day's readings: no same-day signals
DECIDED_PRICE = 0.90    # a bracket priced this high means the market is all but settled
MIN_PRICE = 0.03        # ignore brackets priced near zero or near one (no real order book)

def ncdf(x, mu, s): return 0.5 * (1 + math.erf((x - mu) / (s * math.sqrt(2))))

def bracket_probs(brackets, mu, sigma, floor=None):
    """P(rounded high in bracket), optionally truncated below the high already observed today."""
    lo_cut = -math.inf if floor is None else round(floor) - 0.5
    def mass(a, b):
        a = max(a, lo_cut)
        return max(0.0, (ncdf(b, mu, sigma) if b != math.inf else 1) - (ncdf(a, mu, sigma) if a != -math.inf else 0))
    raw = [mass(-math.inf if b["lo"] is None else b["lo"] - 0.5, math.inf if b["hi"] is None else b["hi"] + 0.5) for b in brackets]
    tot = sum(raw) or 1
    return [r / tot for r in raw]

def model_highs(lat, lon, unit):
    j = get("https://api.open-meteo.com/v1/forecast", {
        "latitude": lat, "longitude": lon, "hourly": "temperature_2m", "models": ",".join(MODELS),
        "timezone": "auto", "forecast_days": 4, "temperature_unit": "fahrenheit" if unit == "F" else "celsius"})
    h, out = j["hourly"], {}
    for k, vals in h.items():
        if k == "time": continue
        for t, v in zip(h["time"], vals):
            if v is not None: out.setdefault(t[:10], {}).setdefault(k, []).append(v)
    return {d: {k.replace("temperature_2m_", ""): max(v) for k, v in m.items() if len(v) >= 20} for d, m in out.items()}, j["timezone"]

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def main(scores="data/scores.json", out="data/signals"):
    S = {c["city"]: c for c in json.load(open(scores))["cities"]}
    pm = json.load(open("data/polymarket_resolved.json"))["rows"]
    station = {r["city"]: r["station"] for r in pm}
    ap = airports()
    now = dt.datetime.now(dt.timezone.utc)
    cities_out, signals = [], []
    for city, sc in sorted(S.items()):
        st_ = station.get(city); unit = sc["unit"]; width = 2 if unit == "F" else 1
        loc = OVERRIDES.get(city) if st_ is None else ap.get(st_)
        if not loc: continue
        try:
            highs, tz = model_highs(loc[0], loc[1], unit)
        except Exception as e:
            print(f"!! {city}: forecast {e}", file=sys.stderr); continue
        today = now.astimezone(ZoneInfo(tz)).date()
        bias = sc.get("bias_30d_deg") or 0
        sigma = max(sc.get("sigma_deg") or 0, SIGMA_FLOOR[unit])
        reliable = (sc.get("accuracy_30d_pct") or 0) >= RELIABLE_30D
        for k in range(3):
            day = today + dt.timedelta(days=k)
            ev = fetch_event(city, day)
            if not ev or ev.get("closed"): continue
            models = highs.get(day.isoformat())
            if not models: continue
            vals = list(models.values()); ens = sum(vals) / len(vals); spread = max(vals) - min(vals)
            mu = ens - bias
            s_eff = max(sigma, spread / 3)
            floor = None
            if k == 0 and st_:
                try: floor = observed_high(st_, day.isoformat(), day.isoformat(), tz, unit).get(day.isoformat())
                except Exception: floor = None
            brackets = []
            for mk in ev.get("markets", []):
                b = parse_bracket(mk.get("groupItemTitle") or "")
                if not b or mk.get("closed"): continue
                brackets.append({"label": mk.get("groupItemTitle"), "lo": b[0], "hi": b[1],
                                 "bid": num(mk.get("bestBid")), "ask": num(mk.get("bestAsk")),
                                 "last": num(mk.get("lastTradePrice")), "liq": num(mk.get("liquidityNum")) or 0})
            if not brackets: continue
            probs = bracket_probs(brackets, mu, s_eff, floor)
            fav = max(brackets, key=lambda b: b["last"] or 0)
            top = brackets[max(range(len(probs)), key=probs.__getitem__)]
            skip = None
            local_hour = now.astimezone(ZoneInfo(tz)).hour
            if spread > MAX_SPREAD_BRACKETS * width: skip = f"models disagree by {spread:.1f}°{unit}"
            elif k == 0 and local_hour >= TODAY_CUTOFF_HOUR: skip = "past local noon: market already sees today's readings"
            elif (fav["last"] or 0) >= DECIDED_PRICE: skip = "market all but settled"
            n_sig = 0
            for b, p in zip(brackets, probs):
                b["model_prob"] = round(p, 3)
                if skip or b["liq"] < MIN_LIQUIDITY: continue
                centre = mu if floor is None else max(mu, floor)
                gap = min(abs(centre - x) for x in (b["lo"], b["hi"]) if x is not None)
                # NO: far from the forecast, model says unlikely, market still pays for it
                if b["bid"] is not None and MIN_PRICE <= b["bid"] <= 1 - MIN_PRICE and p <= NO_MAX_PROB and b["bid"] - p >= MIN_EDGE and gap >= width:
                    edge, cost = b["bid"] - p, 1 - b["bid"]
                    signals.append(sig(city, day, b, "NO", 1 - p, cost, edge, mu, s_eff, reliable, gap)); n_sig += 1
                # YES: only in cities whose forecasts have held up over 30 days
                if reliable and b["ask"] is not None and MIN_PRICE <= b["ask"] <= 1 - MIN_PRICE and p >= YES_MIN_PROB and p - b["ask"] >= MIN_EDGE:
                    signals.append(sig(city, day, b, "YES", p, b["ask"], p - b["ask"], mu, s_eff, reliable, gap)); n_sig += 1
            cities_out.append({"city": city, "date": day.isoformat(), "unit": unit, "ensemble": round(ens, 1),
                               "forecast": round(mu, 1), "sigma": round(s_eff, 2), "model_spread": round(spread, 1),
                               "observed_so_far": None if floor is None else round(floor, 1),
                               "model_top_bracket": top["label"], "model_top_prob": round(max(probs), 2),
                               "market_favourite": fav["label"], "market_fav_price": fav["last"],
                               "accuracy_30d_pct": sc.get("accuracy_30d_pct"), "reliable": reliable,
                               "signals": n_sig, "note": skip or ("" if n_sig else "no edge at current prices"),
                               "brackets": brackets})
            time.sleep(0.3)
        print(f"ok {city}", file=sys.stderr)
    signals.sort(key=lambda s: -s["edge"])
    json.dump({"generated": now.isoformat(), "settings": {"min_edge": MIN_EDGE, "no_max_prob": NO_MAX_PROB,
               "yes_min_prob": YES_MIN_PROB, "min_liquidity": MIN_LIQUIDITY, "reliable_30d": RELIABLE_30D},
               "signals": signals, "markets": cities_out}, open(out + ".json", "w"), indent=1)
    import csv
    if signals:
        with open(out + ".csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(signals[0])); w.writeheader(); w.writerows(signals)
    for s in signals[:40]:
        print(f'{s["city"]:<14} {s["date"]} {s["side"]:<3} {s["bracket"]:<16} model {s["model_prob"]:.0%} '
              f'cost {s["cost"]:.2f} edge {s["edge"]:+.0%} stake {s["stake_pct"]}%')

def sig(city, day, b, side, p_win, cost, edge, mu, sigma, reliable, gap):
    # quarter-Kelly, capped at 5% of bankroll
    kelly = (p_win - cost) / (1 - cost) if cost < 1 else 0
    return {"city": city, "date": day.isoformat(), "side": side, "bracket": b["label"],
            "model_prob": round(p_win, 3), "cost": round(cost, 3), "edge": round(edge, 3),
            "return_if_win_pct": round(100 * (1 - cost) / cost) if cost > 0 else None,
            "stake_pct": round(min(5, max(0, 25 * kelly)), 1), "forecast": round(mu, 1), "sigma": round(sigma, 2),
            "gap_deg": round(gap, 1), "liquidity": round(b["liq"]), "city_reliable": reliable}

if __name__ == "__main__":
    main()
