# Paper trading scoreboard

Updated 2026-12-27 02:27 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 195 | 83.6% | $87.36 | 4.48% | [-0.66, 9.82] | $54.42 | 21 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.32, 6.65] | $0.00 | 0 |
| 3 | YES-maker | 114 | 52.6% | $-8.61 | -0.76% | [-14.43, 12.46] | $152.51 | 24 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 151 | 80.8% | $17.37 | 1.15% | [-4.59, 6.35] | $59.68 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.3, 6.62] | $0.00 | 0 |
| YES-maker | 103 | 51.5% | $-36.32 | -3.53% | [-17.97, 10.95] | $156.23 | 0 |
