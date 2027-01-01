# Paper trading scoreboard

Updated 2027-01-01 19:44 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 334 | 82.3% | $92.43 | 2.77% | [-1.84, 7.93] | $83.78 | 26 |
| 2 | YES-fav | 17 | 100.0% | $10.63 | 6.25% | [5.68, 6.77] | $0.00 | 1 |
| 3 | YES-maker | 199 | 51.8% | $-54.15 | -2.72% | [-12.71, 8.61] | $217.40 | 17 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 265 | 80.0% | $-0.31 | -0.01% | [-5.68, 5.2] | $105.32 | 0 |
| YES-fav | 17 | 100.0% | $10.63 | 6.25% | [5.68, 6.78] | $0.00 | 0 |
| YES-maker | 172 | 51.2% | $-73.24 | -4.26% | [-16.05, 7.84] | $211.34 | 0 |
