# Weather bot

Research and trading signals for Polymarket's daily "Highest temperature in <city>" markets.

- `weatherbot/polymarket.py`: pulls resolved markets (winning bracket and resolution station) for every city.
- `weatherbot/weather.py`: pulls the station's observed high (METARs via Iowa Environmental Mesonet) and the day-ahead forecast from 7 global models (Open-Meteo previous-runs API).
- `weatherbot/score.py`: scores each city: how often the multi-model day-ahead forecast landed in Polymarket's winning bracket, raw and with a per-city bias correction.

Run all three with the "Pull data and score cities" workflow. Results land in `data/`.
