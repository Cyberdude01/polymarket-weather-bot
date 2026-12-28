# Paper trading scoreboard

Updated 2026-12-28 00:55 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 213 | 83.6% | $94.43 | 4.43% | [-0.42, 9.66] | $61.68 | 26 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.31, 6.58] | $0.00 | 0 |
| 3 | YES-maker | 131 | 50.4% | $-69.51 | -5.31% | [-16.61, 8.02] | $196.32 | 16 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 166 | 80.7% | $15.83 | 0.95% | [-4.44, 5.79] | $62.20 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.34, 6.65] | $0.00 | 0 |
| YES-maker | 115 | 49.6% | $-86.43 | -7.52% | [-21.07, 6.82] | $191.96 | 0 |
