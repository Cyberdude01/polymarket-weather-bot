# Paper trading scoreboard

Updated 2026-12-25 20:49 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 162 | 85.2% | $104.94 | 6.48% | [0.37, 12.2] | $41.43 | 26 |
| 2 | YES-maker | 94 | 54.3% | $25.02 | 2.66% | [-11.41, 16.48] | $90.00 | 19 |
| 3 | YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.06, 6.28] | $0.00 | 0 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 124 | 81.5% | $24.72 | 1.99% | [-4.94, 8.29] | $48.79 | 0 |
| YES-maker | 87 | 52.9% | $-0.78 | -0.09% | [-17.79, 14.54] | $92.22 | 0 |
| YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.13, 6.3] | $0.00 | 0 |
