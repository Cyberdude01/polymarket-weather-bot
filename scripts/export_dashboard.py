"""Write the two CSVs the dashboard reads: dashboard/city_scores.csv and dashboard/signals.csv."""
import csv, json, os
os.makedirs("dashboard", exist_ok=True)
NAMES = {"ecmwf_ifs025": "ECMWF", "gfs_seamless": "GFS (US)", "icon_seamless": "ICON (Germany)", "gem_seamless": "GEM (Canada)",
         "jma_seamless": "JMA (Japan)", "meteofrance_seamless": "Météo-France", "ukmo_seamless": "UK Met Office"}
sc = json.load(open("data/scores.json"))
cols = ["rank", "city", "station", "unit", "accuracy_pct", "raw_accuracy_pct", "accuracy_30d_pct", "within_one_bracket_pct",
        "mae_deg", "bias_30d_deg", "sigma_deg", "best_model", "best_model_accuracy_pct"]
test_dates = sorted({x["date"] for x in sc["detail"] if x.get("window") == "test"})
with open("dashboard/city_scores.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols + ["window_start", "window_end"])
    for c in sc["cities"]:
        c = dict(c); c["best_model"] = NAMES.get(c["best_model"], c["best_model"])
        w.writerow([c.get(k) for k in cols] + [test_dates[-7] if len(test_dates) >= 7 else test_dates[0], test_dates[-1]])
sg = json.load(open("data/signals.json"))
scols = ["signal_id", "city", "date", "side", "bracket", "model_prob_pct", "cost", "edge_pct", "return_if_win_pct", "stake_pct",
         "forecast", "unit", "gap_deg", "liquidity", "city_reliable", "generated"]
units = {c["city"]: c["unit"] for c in sc["cities"]}
with open("dashboard/signals.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(scols)
    for s in sg["signals"]:
        w.writerow([f'{s["city"]} {s["date"]} {s["side"]} {s["bracket"]}', s["city"], s["date"], s["side"], s["bracket"], round(100 * s["model_prob"]), s["cost"], round(100 * s["edge"]),
                    s["return_if_win_pct"], s["stake_pct"], s["forecast"], units.get(s["city"]), s["gap_deg"], s["liquidity"],
                    "yes" if s["city_reliable"] else "no", sg["generated"][:16].replace("T", " ") + " UTC"])
print("wrote dashboard/city_scores.csv and dashboard/signals.csv")
