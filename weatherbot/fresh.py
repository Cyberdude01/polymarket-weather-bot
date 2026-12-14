"""Point-in-time 'fresh' forecasts for the morning entry of each resolved city-day.

For day D the entry is 08:00 station local time. The model run used is the latest 00/06/12/18 UTC cycle
at least LAG hours before the entry (time for the run to be published), fetched from Open-Meteo's
Single Runs API, so the backtest only sees what a trader could have seen at entry.
Writes data/fresh_forecasts.json: {city: {date: {"run": ..., "models": {model: daily max}}}}.
"""
import datetime as dt, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
from .weather import MODELS, get

URL = "https://single-runs-api.open-meteo.com/v1/forecast"
LAG = 7           # hours between run time and assuming it is public
ENTRY_HOUR = 8

def run_for(day, tz):
    entry = dt.datetime.combine(day, dt.time(ENTRY_HOUR), ZoneInfo(tz)).astimezone(dt.timezone.utc)
    t = entry - dt.timedelta(hours=LAG)
    return t.replace(hour=t.hour - t.hour % 6, minute=0, second=0, microsecond=0), entry

def daily_max(j, day, tz):
    """Hourly UTC series -> max over the station's local calendar day."""
    z = ZoneInfo(tz)
    h, out = j["hourly"], {}
    local = [dt.datetime.fromisoformat(t).replace(tzinfo=dt.timezone.utc).astimezone(z).date().isoformat() for t in h["time"]]
    for k, vals in h.items():
        if k == "time": continue
        v = [x for d, x in zip(local, vals) if d == day and x is not None]
        if len(v) >= 20: out[k.replace("temperature_2m_", "").replace("temperature_2m", MODELS[0])] = max(v)
    return out

def one(task):
    city, lat, lon, tz, unit, day = task
    run, entry = run_for(dt.date.fromisoformat(day), tz)
    base = {"latitude": lat, "longitude": lon, "hourly": "temperature_2m", "run": run.strftime("%Y-%m-%dT%H:%M"),
            "temperature_unit": "fahrenheit" if unit == "F" else "celsius"}
    models = {}
    try:
        models = daily_max(get(URL, {**base, "models": ",".join(MODELS)}), day, tz)
    except Exception as e:
        print(f"multi-model failed {city} {day}: {str(e)[:200]}", file=sys.stderr)
    if len(models) < 3:  # fall back to one call per model
        for m in MODELS:
            if m in models: continue
            try:
                d = daily_max(get(URL, {**base, "models": m}), day, tz)
                if d: models[m] = list(d.values())[0]
            except Exception:
                pass
    return city, day, {"run": run.isoformat(), "entry": entry.isoformat(), "models": models}

def main(wx="data/weather.json", pm="data/polymarket_resolved.json", out="data/fresh_forecasts.json"):
    W = json.load(open(wx)); rows = json.load(open(pm))["rows"]
    tasks = [(r["city"], W[r["city"]]["lat"], W[r["city"]]["lon"], W[r["city"]]["tz"], W[r["city"]]["unit"], r["date"])
             for r in rows if r["city"] in W]
    # probe one task first so a bad parameter fails fast
    c, d, v = one(tasks[-1]); print("probe", c, d, v, file=sys.stderr)
    if not v["models"]: sys.exit("probe returned no models")
    res = {}
    with ThreadPoolExecutor(3) as ex:
        for i, (c, d, v) in enumerate(ex.map(one, tasks)):
            res.setdefault(c, {})[d] = v
            if i % 200 == 0: print(f"{i}/{len(tasks)} {c} {d} {len(v['models'])} models", file=sys.stderr)
    json.dump(res, open(out, "w"), indent=0)
    got = sum(1 for c in res.values() for v in c.values() if len(v["models"]) >= 3)
    print(f"{got}/{len(tasks)} city-days with >=3 models", file=sys.stderr)

if __name__ == "__main__":
    main()
