# Paper trading scoreboard

Updated 2026-12-27 20:57 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 207 | 83.1% | $79.41 | 3.84% | [-1.48, 9.05] | $61.68 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.32, 6.63] | $0.00 | 0 |
| 3 | YES-maker | 128 | 50.0% | $-75.56 | -5.9% | [-18.21, 7.59] | $190.57 | 16 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 162 | 80.2% | $6.08 | 0.38% | [-4.84, 5.54] | $62.20 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.4, 6.6] | $0.00 | 0 |
| YES-maker | 113 | 49.6% | $-84.77 | -7.5% | [-22.33, 7.52] | $181.96 | 0 |
