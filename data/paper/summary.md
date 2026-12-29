# Paper trading scoreboard

Updated 2026-12-29 09:56 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 249 | 82.7% | $80.85 | 3.25% | [-1.06, 7.68] | $71.94 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.48, 6.89] | $0.00 | 0 |
| 3 | YES-maker | 152 | 51.3% | $-48.14 | -3.17% | [-15.16, 10.49] | $207.40 | 14 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 193 | 79.8% | $-7.02 | -0.36% | [-4.96, 4.08] | $78.50 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.52, 6.89] | $0.00 | 0 |
| YES-maker | 134 | 50.7% | $-65.25 | -4.87% | [-17.64, 9.62] | $201.34 | 0 |
