# Paper trading scoreboard

Updated 2026-12-26 19:03 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 184 | 84.2% | $94.29 | 5.12% | [-0.22, 10.39] | $53.41 | 25 |
| 2 | YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.09, 6.3] | $0.00 | 1 |
| 3 | YES-maker | 110 | 52.7% | $-9.22 | -0.84% | [-13.9, 12.72] | $150.27 | 20 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 141 | 81.6% | $27.63 | 1.96% | [-4.46, 7.81] | $59.68 | 0 |
| YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.13, 6.3] | $0.00 | 0 |
| YES-maker | 101 | 51.5% | $-36.53 | -3.62% | [-18.54, 11.32] | $152.49 | 0 |
