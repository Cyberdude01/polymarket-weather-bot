# Paper trading scoreboard

Updated 2026-12-31 00:38 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 289 | 83.0% | $106.19 | 3.67% | [-0.69, 8.03] | $71.94 | 29 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.49, 6.88] | $0.00 | 1 |
| 3 | YES-maker | 174 | 52.3% | $-27.17 | -1.56% | [-12.61, 10.24] | $207.40 | 18 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 227 | 80.2% | $3.48 | 0.15% | [-4.81, 5.02] | $78.50 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.53, 6.9] | $0.00 | 0 |
| YES-maker | 151 | 52.3% | $-31.07 | -2.06% | [-15.04, 11.36] | $201.34 | 0 |
