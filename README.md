# Weather bot

Research and trading signals for Polymarket's daily "Highest temperature in <city>" markets.

- `weatherbot/polymarket.py`: pulls resolved markets (winning bracket and resolution station) for every city.
- `weatherbot/weather.py`: pulls the station's observed high (METARs via Iowa Environmental Mesonet) and the day-ahead forecast from 7 global models (Open-Meteo previous-runs API).
- `weatherbot/score.py`: scores each city: last-7-day and 30-day walk-forward hit rate of the multi-model forecast against Polymarket's winning bracket, with a per-city bias correction and error size.
- `weatherbot/signals.py`: for open markets, turns the corrected forecast into a probability per bracket and flags YES/NO trades where it beats the live price by 8+ points (paper-trading research, not financial advice).

Run all three with the "Pull data and score cities" workflow. Results land in `data/`.
