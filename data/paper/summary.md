# Paper trading scoreboard

Updated 2026-12-24 20:35 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 139 | 87.1% | $123.33 | 8.87% | [4.6, 12.66] | $21.14 | 23 |
| 2 | YES-maker | 83 | 57.8% | $77.97 | 9.39% | [-1.32, 19.24] | $46.27 | 13 |
| 3 | YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.74, 6.44] | $0.00 | 1 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 109 | 84.4% | $62.08 | 5.7% | [1.03, 9.45] | $23.26 | 0 |
| YES-maker | 76 | 56.6% | $52.18 | 6.87% | [-7.73, 18.34] | $55.10 | 0 |
| YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.77, 6.41] | $0.00 | 0 |
