"""Score how well day-ahead forecasts predicted each city's Polymarket winning bracket.

The newest TEST_DAYS resolved days per city are the scored test window. Earlier days are the
training window: they set each city's bias correction and its best model, so the test score is
out-of-sample (the video only hand-tuned a bias for NYC).
"""
import csv, json, statistics as st, sys

TEST_DAYS = 7
WF_WINDOW, WF_MIN = 30, 5

def in_bracket(v, lo, hi):
    r = round(v)
    return (lo is None or r >= lo) and (hi is None or r <= hi)

def bracket_mid(lo, hi, width):
    if lo is None: return hi - width / 2
    if hi is None: return lo + width / 2
    return (lo + hi) / 2

def miss(v, lo, hi):
    r = round(v)
    if lo is not None and r < lo: return lo - r
    if hi is not None and r > hi: return r - hi
    return 0

def pct(xs): return round(100 * sum(xs) / len(xs)) if xs else None

def main(pm="data/polymarket_resolved.json", wx="data/weather.json", out="data/scores"):
    rows = json.load(open(pm))["rows"]; W = json.load(open(wx))
    by = {}
    for r in rows: by.setdefault(r["city"], []).append(r)
    cities, detail = [], []
    for city, rs in sorted(by.items()):
        w = W.get(city)
        if not w: continue
        width = 2 if w["unit"] == "F" else 1
        day1 = {k.replace("temperature_2m_previous_day1_", ""): v for k, v in w["forecast_daily_max"].items()
                if k.startswith("temperature_2m_previous_day1")}
        recs = []
        for r in sorted(rs, key=lambda r: r["date"]):
            d, win = r["date"], r["winner"]
            models = {m: v[d] for m, v in day1.items() if d in v}
            if not models: continue
            obs = w["observed_high"].get(d)
            truth = obs if obs is not None and in_bracket(obs, win["lo"], win["hi"]) else bracket_mid(win["lo"], win["hi"], width)
            ens = st.mean(models.values())
            recs.append({"city": city, "date": d, "winner": win["label"], "lo": win["lo"], "hi": win["hi"],
                         "observed": None if obs is None else round(obs, 1), "truth": truth,
                         "ensemble": round(ens, 2), "spread": round(max(models.values()) - min(models.values()), 2),
                         "models": {m: round(v, 2) for m, v in models.items()}})
        if len(recs) < 3: continue
        test, train = recs[-TEST_DAYS:], recs[:-TEST_DAYS]
        # training: per-city bias of the ensemble and of each model
        if train:
            bias = st.mean(x["ensemble"] - x["truth"] for x in train)
            mb = {}
            for x in train:
                for m, v in x["models"].items(): mb.setdefault(m, []).append(v - x["truth"])
            # best model = lowest bias-corrected MAE in training
            mstats = {m: (st.mean(e), st.mean(abs(v - st.mean(e)) for v in e)) for m, e in mb.items() if len(e) >= max(3, len(train) // 2)}
            best = min(mstats, key=lambda m: mstats[m][1]) if mstats else None
        else:
            bias, best, mstats = None, None, {}
        for i, x in enumerate(test):
            b = bias if bias is not None else st.mean(y["ensemble"] - y["truth"] for j, y in enumerate(test) if j != i)
            x["corrected"] = round(x["ensemble"] - b, 2)
            x["hit_raw"] = in_bracket(x["ensemble"], x["lo"], x["hi"])
            x["hit_corrected"] = in_bracket(x["corrected"], x["lo"], x["hi"])
            x["miss_corrected"] = miss(x["corrected"], x["lo"], x["hi"])
            if best and best in x["models"]:
                x["best_model_corrected"] = round(x["models"][best] - mstats[best][0], 2)
                x["hit_best_model"] = in_bracket(x["best_model_corrected"], x["lo"], x["hi"])
            x["window"] = "test"
        for x in train: x["window"] = "train"; x["hit_raw"] = in_bracket(x["ensemble"], x["lo"], x["hi"])
        # walk-forward: each day corrected with the mean error of up to 30 days before it
        wf, resid = [], []
        for i, x in enumerate(recs):
            prior = recs[max(0, i - WF_WINDOW):i]
            if len(prior) < WF_MIN: continue
            b = st.mean(y["ensemble"] - y["truth"] for y in prior)
            c = x["ensemble"] - b
            x["wf_corrected"] = round(c, 2)
            x["wf_hit"] = in_bracket(c, x["lo"], x["hi"])
            wf.append(x["wf_hit"]); resid.append(c - x["truth"])
        wf, resid = wf[-WF_WINDOW:], resid[-WF_WINDOW:]
        obs_ok = [in_bracket(x["observed"], x["lo"], x["hi"]) for x in recs if x["observed"] is not None]
        hb = [x["hit_best_model"] for x in test if "hit_best_model" in x]
        cities.append({
            "city": city, "station": w["station"], "station_name": w["station_name"], "unit": w["unit"],
            "test_days": len(test), "train_days": len(train),
            "accuracy_pct": pct([x["hit_corrected"] for x in test]),
            "raw_accuracy_pct": pct([x["hit_raw"] for x in test]),
            "best_model": best, "best_model_accuracy_pct": pct(hb),
            "within_one_bracket_pct": pct([x["miss_corrected"] <= width for x in test]),
            "mae_deg": round(st.mean(abs(x["corrected"] - x["truth"]) for x in test), 2),
            "bias_deg": None if bias is None else round(bias, 2),
            "avg_model_spread": round(st.mean(x["spread"] for x in test), 2),
            "accuracy_30d_pct": pct(wf), "days_30d": len(wf),
            "sigma_deg": round(st.pstdev(resid), 2) if len(resid) > 2 else None,
            "bias_30d_deg": round(st.mean(x["ensemble"] - x["truth"] for x in recs[-WF_WINDOW:]), 2),
            "train_raw_accuracy_pct": pct([x["hit_raw"] for x in train]),
            "obs_matches_polymarket_pct": pct(obs_ok)})
        detail += recs
    if not cities:
        sys.exit("no city could be scored: check data/polymarket_resolved.json and data/weather.json")
    cities.sort(key=lambda c: (-c["accuracy_pct"], -(c["accuracy_30d_pct"] or 0), c["mae_deg"]))
    for i, c in enumerate(cities, 1): c["rank"] = i
    json.dump({"test_days": TEST_DAYS, "cities": cities, "detail": detail}, open(out + ".json", "w"), indent=1)
    with open(out + ".csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["rank"] + [k for k in cities[0] if k != "rank"])
        wr.writeheader(); wr.writerows(cities)
    for c in cities:
        print(f'{c["rank"]:>2}. {c["city"]:<14} {c["accuracy_pct"]:>3}% (raw {c["raw_accuracy_pct"]}%, '
              f'{c["best_model"]} {c["best_model_accuracy_pct"]}%) 30d {c["accuracy_30d_pct"]}% sigma {c["sigma_deg"]} MAE {c["mae_deg"]}°{c["unit"]}')

if __name__ == "__main__":
    main()
