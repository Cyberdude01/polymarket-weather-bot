# Paper trading scoreboard

Updated 2026-12-23 14:50 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 105 | 87.6% | $98.99 | 9.43% | [4.72, 13.67] | $21.14 | 27 |
| 2 | YES-maker | 63 | 60.3% | $80.13 | 12.72% | [-0.63, 23.28] | $40.40 | 17 |
| 3 | YES-fav | 7 | 100.0% | $3.96 | 5.65% | [4.65, 6.65] | $0.00 | 1 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 81 | 84.0% | $39.05 | 4.82% | [-0.94, 9.92] | $23.26 | 0 |
| YES-maker | 59 | 57.6% | $46.56 | 7.89% | [-7.85, 20.84] | $55.10 | 0 |
| YES-fav | 7 | 100.0% | $3.96 | 5.65% | [4.65, 6.64] | $0.00 | 0 |
