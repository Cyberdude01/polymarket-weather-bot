# Paper trading scoreboard

Updated 2026-12-23 20:35 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 115 | 87.8% | $110.71 | 9.63% | [5.48, 13.49] | $21.14 | 20 |
| 2 | YES-maker | 66 | 60.6% | $90.05 | 13.64% | [0.77, 23.94] | $40.40 | 17 |
| 3 | YES-fav | 7 | 100.0% | $3.96 | 5.65% | [4.64, 6.64] | $0.00 | 1 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 88 | 84.1% | $43.63 | 4.96% | [-0.08, 9.35] | $23.26 | 0 |
| YES-maker | 62 | 58.1% | $56.48 | 9.11% | [-5.9, 21.41] | $55.10 | 0 |
| YES-fav | 7 | 100.0% | $3.96 | 5.65% | [4.65, 6.65] | $0.00 | 0 |
