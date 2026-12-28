# Paper trading scoreboard

Updated 2026-12-28 07:57 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 220 | 82.7% | $75.35 | 3.42% | [-1.12, 8.52] | $71.94 | 27 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.29, 6.62] | $0.00 | 0 |
| 3 | YES-maker | 138 | 49.3% | $-101.80 | -7.38% | [-19.62, 6.61] | $216.81 | 12 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 171 | 79.5% | $-8.50 | -0.5% | [-5.94, 4.65] | $76.22 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.36, 6.63] | $0.00 | 0 |
| YES-maker | 121 | 48.8% | $-108.71 | -8.98% | [-22.39, 5.89] | $201.34 | 0 |
