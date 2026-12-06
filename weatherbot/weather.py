"""For each resolved Polymarket city-day: station observed high + day-ahead forecasts from several models."""
import csv, datetime as dt, io, json, sys, time
import requests

S = requests.Session()
S.headers["User-Agent"] = "weatherbot-research/0.1"
MODELS = ["ecmwf_ifs025", "gfs_seamless", "icon_seamless", "gem_seamless",
          "jma_seamless", "meteofrance_seamless", "ukmo_seamless"]

def get(url, params, as_json=True):
    for i in range(4):
        r = S.get(url, params=params, timeout=60)
        if r.status_code in (429, 502, 503):
            time.sleep(3 * (i + 1)); continue
        r.raise_for_status()
        return r.json() if as_json else r.text
    r.raise_for_status()

def airports():
    txt = S.get("https://davidmegginson.github.io/ourairports-data/airports.csv", timeout=60).text
    return {r["ident"]: (float(r["latitude_deg"]), float(r["longitude_deg"]), r["name"])
            for r in csv.DictReader(io.StringIO(txt))}

def forecasts(lat, lon, start, end, unit):
    """Hourly 'previous_day1' runs (issued ~24h before) -> daily max per model, in station local time."""
    j = get("https://previous-runs-api.open-meteo.com/v1/forecast", {
        "latitude": lat, "longitude": lon, "start_date": start, "end_date": end, "timezone": "auto",
        "hourly": "temperature_2m,temperature_2m_previous_day1,temperature_2m_previous_day2",
        "models": ",".join(MODELS),
        "temperature_unit": "fahrenheit" if unit == "F" else "celsius"})
    h, out = j["hourly"], {}
    for key, vals in h.items():
        if key == "time": continue
        for t, v in zip(h["time"], vals):
            if v is None: continue
            d = t[:10]
            out.setdefault(key, {}).setdefault(d, []).append(v)
    daily = {k: {d: max(v) for d, v in dd.items() if len(v) >= 20} for k, dd in out.items()}
    return daily, j.get("timezone")

def observed_high(station, start, end, tz, unit):
    """Max METAR temperature per local day from Iowa Environmental Mesonet (same METARs Wunderground shows)."""
    txt = get("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py", {
        "station": station, "data": "tmpf", "tz": tz, "format": "onlycomma", "latlon": "no",
        "missing": "empty", "trace": "empty", "report_type": "3,4",
        "sts": f"{start}T00:00", "ets": f"{end}T23:59"}, as_json=False)
    hi = {}
    for r in csv.DictReader(io.StringIO(txt)):
        if not r.get("tmpf"): continue
        f = float(r["tmpf"]); v = f if unit == "F" else (f - 32) * 5 / 9
        d = r["valid"][:10]
        hi[d] = max(hi.get(d, -999), v)
    return hi

def main(pm="data/polymarket_resolved.json", out="data/weather.json"):
    rows = json.load(open(pm))["rows"]
    ap = airports()
    by_city = {}
    for r in rows: by_city.setdefault(r["city"], []).append(r)
    result = {}
    for city, rs in by_city.items():
        st = rs[-1]["station"]; unit = rs[-1]["unit"]
        if st not in ap:
            print(f"!! {city}: station {st} not found", file=sys.stderr); continue
        lat, lon, name = ap[st]
        start, end = rs[0]["date"], rs[-1]["date"]
        try:
            fc, tz = forecasts(lat, lon, start, end, unit)
        except Exception as e:
            print(f"!! {city}: forecast error {e}", file=sys.stderr); fc, tz = {}, "UTC"
        try:
            obs = observed_high(st, start, end, tz, unit)
        except Exception as e:
            print(f"!! {city}: obs error {e}", file=sys.stderr); obs = {}
        result[city] = {"station": st, "station_name": name, "lat": lat, "lon": lon, "tz": tz,
                        "unit": unit, "observed_high": obs, "forecast_daily_max": fc}
        print(f"ok {city} ({st})", file=sys.stderr)
        time.sleep(0.5)
    json.dump(result, open(out, "w"), indent=1)

if __name__ == "__main__":
    main()
