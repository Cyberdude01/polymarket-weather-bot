# Paper trading scoreboard

Updated 2026-12-30 03:42 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 270 | 83.3% | $108.02 | 4.0% | [-0.14, 8.06] | $71.94 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.55, 6.89] | $0.00 | 0 |
| 3 | YES-maker | 160 | 50.6% | $-74.80 | -4.67% | [-15.84, 8.41] | $207.40 | 20 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 212 | 80.7% | $15.19 | 0.72% | [-3.85, 5.36] | $78.50 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.57, 6.91] | $0.00 | 0 |
| YES-maker | 140 | 50.7% | $-71.92 | -5.14% | [-18.15, 8.43] | $201.34 | 0 |
