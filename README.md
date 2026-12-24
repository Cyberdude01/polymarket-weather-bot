# Weather bot

Research and trading signals for Polymarket's daily "Highest temperature in <city>" markets.

- `weatherbot/polymarket.py`: pulls resolved markets (winning bracket and resolution station) for every city.
- `weatherbot/weather.py`: pulls the station's observed high (METARs via Iowa Environmental Mesonet) and the day-ahead forecast from 7 global models (Open-Meteo previous-runs API).
- `weatherbot/score.py`: scores each city: last-7-day and 30-day walk-forward hit rate of the multi-model forecast against Polymarket's winning bracket, with a per-city bias correction and error size.
- `weatherbot/signals.py`: for open markets, turns the corrected forecast into a probability per bracket and flags YES/NO trades where it beats the live price by 8+ points (paper-trading research, not financial advice).

Run all three with the "Pull data and score cities" workflow. Results land in `data/`.
- `weatherbot/prices.py`: historical YES-price history (5-minute steps) for every resolved bracket, from Polymarket's data-api v2 (`data/prices.json.gz`). Workflow "Pull historical Polymarket prices".
- `weatherbot/fresh.py`: the latest model run published before 08:00 local on each resolved day (Open-Meteo Single Runs API, `data/fresh_forecasts.json`). Workflow "Pull point-in-time morning forecasts".
- `weatherbot/backtest.py`: replays YES/NO rules against those prices with point-in-time forecasts, a 1c spread and the 5% weather taker fee; rules tuned on the first half of the days, scored on the second (`data/backtest_*`). Run locally: `python -m weatherbot.backtest`.
- `weatherbot/maker.py`: NO bets as resting limit orders (filled only when the price later trades through the order, no fee), grid of price bands, offsets and cancel times (`data/maker_rules.csv`). Run: `python -m weatherbot.maker`.
- `weatherbot/papertrade.py`: paper trading (no real money) every 30 min of NO-maker, YES-maker and YES-fav rules; scoreboard in `data/paper/summary.md`, ranked by net profit after fees, with a second table that only counts maker orders the price clearly passed (strict fills). Workflow "Paper trading".
- `weatherbot/trades.py`: every fill by every wallet on the last 42 days of resolved markets (too big for git, kept as a build artifact). Workflow "Pull weather trades".
- `weatherbot/traders.py`: ranks those wallets by profit and win rate, per city too, and simulates copying them. Leaders are picked on one three-week window and judged on the other (`data/traders/`). Workflow "Trader analysis", which uses the newest trade pull.
- `weatherbot/copytrade.py`: paper copy trader (no real money, no keys) that follows `data/traders/leaders.json`; scoreboard in `data/copy/summary.md`. Workflow "Paper copy trading".
