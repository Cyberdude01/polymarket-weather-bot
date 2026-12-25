# Paper trading scoreboard

Updated 2026-12-25 00:42 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 146 | 86.3% | $116.22 | 7.96% | [2.72, 12.39] | $21.80 | 20 |
| 2 | YES-maker | 85 | 57.6% | $75.22 | 8.85% | [-3.39, 18.88] | $56.27 | 14 |
| 3 | YES-fav | 9 | 100.0% | $4.98 | 5.54% | [4.79, 6.27] | $0.00 | 4 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 113 | 83.2% | $48.32 | 4.28% | [-0.42, 8.45] | $23.26 | 0 |
| YES-maker | 78 | 56.4% | $49.42 | 6.34% | [-7.57, 17.6] | $58.49 | 0 |
| YES-fav | 9 | 100.0% | $4.98 | 5.54% | [4.82, 6.28] | $0.00 | 0 |
