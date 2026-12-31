# Paper trading scoreboard

Updated 2026-12-31 16:18 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 303 | 81.5% | $52.16 | 1.72% | [-3.65, 7.02] | $89.93 | 28 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.54, 6.89] | $0.00 | 2 |
| 3 | YES-maker | 185 | 51.4% | $-67.35 | -3.64% | [-14.23, 7.86] | $217.40 | 13 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 238 | 78.6% | $-44.50 | -1.87% | [-7.98, 3.79] | $111.46 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.52, 6.87] | $0.00 | 0 |
| YES-maker | 162 | 51.2% | $-71.24 | -4.4% | [-16.09, 8.35] | $211.34 | 0 |
