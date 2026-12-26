# Paper trading scoreboard

Updated 2026-12-26 01:03 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 170 | 84.7% | $98.98 | 5.82% | [-0.13, 11.15] | $50.80 | 24 |
| 2 | YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.11, 6.31] | $0.00 | 0 |
| 3 | YES-maker | 98 | 53.1% | $3.37 | 0.34% | [-14.37, 15.08] | $111.65 | 19 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 130 | 81.5% | $26.10 | 2.01% | [-4.69, 7.89] | $58.79 | 0 |
| YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.06, 6.3] | $0.00 | 0 |
| YES-maker | 91 | 51.6% | $-22.43 | -2.47% | [-19.65, 12.99] | $113.87 | 0 |
