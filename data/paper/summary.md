# Paper trading scoreboard

Updated 2027-01-01 11:45 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 325 | 81.8% | $70.80 | 2.18% | [-2.48, 6.96] | $83.78 | 26 |
| 2 | YES-fav | 16 | 100.0% | $9.99 | 6.25% | [5.62, 6.79] | $0.00 | 2 |
| 3 | YES-maker | 198 | 51.5% | $-63.76 | -3.22% | [-12.62, 7.21] | $217.40 | 11 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 256 | 79.3% | $-21.94 | -0.86% | [-6.56, 4.34] | $105.32 | 0 |
| YES-fav | 16 | 100.0% | $9.99 | 6.25% | [5.66, 6.82] | $0.00 | 0 |
| YES-maker | 171 | 50.9% | $-82.85 | -4.84% | [-16.99, 7.51] | $211.34 | 0 |
