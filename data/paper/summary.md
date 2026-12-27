# Paper trading scoreboard

Updated 2026-12-27 09:21 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 198 | 83.3% | $83.01 | 4.19% | [-1.01, 9.76] | $61.68 | 22 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.32, 6.62] | $0.00 | 0 |
| 3 | YES-maker | 122 | 50.8% | $-47.31 | -3.88% | [-16.82, 9.88] | $175.57 | 17 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 153 | 80.4% | $9.69 | 0.63% | [-4.88, 6.18] | $59.68 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.31, 6.6] | $0.00 | 0 |
| YES-maker | 109 | 49.5% | $-76.52 | -7.02% | [-22.5, 7.67] | $179.71 | 0 |
