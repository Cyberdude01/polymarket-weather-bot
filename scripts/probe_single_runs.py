"""Print Open-Meteo Single Runs API answers for a few parameter variants (diagnostics)."""
import requests
U = "https://single-runs-api.open-meteo.com/v1/forecast"
base = {"latitude": 51.47, "longitude": -0.45, "hourly": "temperature_2m", "run": "2026-12-10T00:00"}
variants = [
    {"models": "ecmwf_ifs025"}, {"models": "ecmwf_ifs"}, {"models": "gfs_seamless"}, {"models": "gfs_global"},
    {"models": "icon_global"}, {"models": "icon_seamless"}, {"models": "gem_global"}, {"models": "jma_gsm"},
    {"models": "meteofrance_arpege_world"}, {"models": "ukmo_global_deterministic_10km"},
    {"models": "ecmwf_ifs,gfs_global,icon_global"},
    {"models": "ecmwf_ifs", "start_date": "2026-12-10", "end_date": "2026-12-10", "timezone": "auto"},
    {"models": "ecmwf_ifs", "forecast_days": 2, "timezone": "auto"},
]
for v in variants:
    r = requests.get(U, params={**base, **v}, timeout=60)
    print(v, r.status_code, r.text[:250].replace("\n", " "))
