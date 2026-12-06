"""Score how well day-ahead forecasts predicted each city's Polymarket winning bracket."""
import csv, json, statistics as st, sys

def in_bracket(v, lo, hi):
    r = round(v)
    return (lo is None or r >= lo) and (hi is None or r <= hi)

def bracket_mid(lo, hi, width):
    if lo is None: return hi - width / 2
    if hi is None: return lo + width / 2
    return (lo + hi) / 2

def bracket_dist(v, lo, hi):
    """Degrees outside the winning bracket (0 if inside)."""
    r = round(v)
    if lo is not None and r < lo: return lo - r
    if hi is not None and r > hi: return r - hi
    return 0

def main(pm="data/polymarket_resolved.json", wx="data/weather.json", out="data/scores"):
    rows = json.load(open(pm))["rows"]; W = json.load(open(wx))
    by = {}
    for r in rows: by.setdefault(r["city"], []).append(r)
    cities, detail = [], []
    for city, rs in by.items():
        w = W.get(city)
        if not w: continue
        fc = w["forecast_daily_max"]
        day1 = {k.replace("temperature_2m_previous_day1_", ""): v for k, v in fc.items()
                if k.startswith("temperature_2m_previous_day1")}
        recs = []
        for r in rs:
            d, win = r["date"], r["winner"]
            vals = [v[d] for v in day1.values() if d in v]
            if not vals: continue
            ens = st.mean(vals)
            obs = w["observed_high"].get(d)
            per_model = {m: v[d] for m, v in day1.items() if d in v}
            recs.append({"city": city, "date": d, "winner": win["label"], "lo": win["lo"], "hi": win["hi"],
                         "ensemble": round(ens, 2), "spread": round(max(vals) - min(vals), 2),
                         "models": per_model, "observed": None if obs is None else round(obs, 1)})
        if not recs: continue
        width = 2 if w["unit"] == "F" else 1
        # bias against bracket midpoint (or observed when present)
        def truth(x): return x["observed"] if x["observed"] is not None else bracket_mid(x["lo"], x["hi"], width)
        errs = [x["ensemble"] - truth(x) for x in recs]
        hits = [in_bracket(x["ensemble"], x["lo"], x["hi"]) for x in recs]
        # leave-one-out bias correction: the per-city correction the video only did for NYC
        corr_hits = []
        for i, x in enumerate(recs):
            others = [e for j, e in enumerate(errs) if j != i]
            b = st.mean(others) if others else 0
            corr_hits.append(in_bracket(x["ensemble"] - b, x["lo"], x["hi"]))
            x["hit"] = hits[i]; x["hit_bias_corrected"] = corr_hits[-1]
            x["miss_deg"] = bracket_dist(x["ensemble"], x["lo"], x["hi"])
        near = [x["miss_deg"] <= width for x in recs]
        obs_ok = [in_bracket(x["observed"], x["lo"], x["hi"]) for x in recs if x["observed"] is not None]
        # best single model
        models = {}
        for x in recs:
            for m, v in x["models"].items():
                models.setdefault(m, []).append(in_bracket(v, x["lo"], x["hi"]))
        best_m = max(models.items(), key=lambda kv: (sum(kv[1]) / len(kv[1]), len(kv[1])))
        cities.append({
            "city": city, "station": w["station"], "station_name": w["station_name"], "unit": w["unit"],
            "days": len(recs),
            "accuracy_pct": round(100 * sum(hits) / len(recs)),
            "bias_corrected_pct": round(100 * sum(corr_hits) / len(recs)),
            "within_one_bracket_pct": round(100 * sum(near) / len(recs)),
            "mae_deg": round(st.mean(abs(e) for e in errs), 2),
            "bias_deg": round(st.mean(errs), 2),
            "avg_model_spread": round(st.mean(x["spread"] for x in recs), 2),
            "best_model": best_m[0], "best_model_pct": round(100 * sum(best_m[1]) / len(best_m[1])),
            "obs_matches_polymarket_pct": round(100 * sum(obs_ok) / len(obs_ok)) if obs_ok else None})
        detail += recs
    if not cities:
        sys.exit("no city could be scored: check data/polymarket_resolved.json and data/weather.json")
    cities.sort(key=lambda c: (-c["accuracy_pct"], -c["bias_corrected_pct"], c["mae_deg"]))
    for i, c in enumerate(cities, 1): c["rank"] = i
    json.dump({"cities": cities, "detail": detail}, open(out + ".json", "w"), indent=1)
    with open(out + ".csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["rank"] + [k for k in cities[0] if k != "rank"])
        wr.writeheader(); wr.writerows(cities)
    for c in cities:
        print(f'{c["rank"]:>2}. {c["city"]:<16} {c["accuracy_pct"]:>3}%  corr {c["bias_corrected_pct"]:>3}%  '
              f'MAE {c["mae_deg"]}°{c["unit"]} bias {c["bias_deg"]:+}  best {c["best_model"]}')

if __name__ == "__main__":
    main()
