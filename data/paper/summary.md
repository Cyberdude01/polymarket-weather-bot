# Paper trading scoreboard

Updated 2026-12-26 07:11 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 176 | 84.1% | $88.01 | 5.0% | [-0.58, 10.82] | $55.39 | 22 |
| 2 | YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.11, 6.3] | $0.00 | 1 |
| 3 | YES-maker | 100 | 53.0% | $-0.76 | -0.08% | [-14.01, 15.11] | $115.78 | 24 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 135 | 80.7% | $13.32 | 0.99% | [-5.31, 6.83] | $59.68 | 0 |
| YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.09, 6.3] | $0.00 | 0 |
| YES-maker | 93 | 51.6% | $-26.56 | -2.86% | [-18.83, 13.83] | $118.00 | 0 |
