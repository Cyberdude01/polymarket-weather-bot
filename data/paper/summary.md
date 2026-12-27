# Paper trading scoreboard

Updated 2026-12-27 16:33 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 207 | 83.1% | $79.41 | 3.84% | [-1.13, 8.99] | $61.68 | 22 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.35, 6.6] | $0.00 | 0 |
| 3 | YES-maker | 127 | 50.4% | $-65.56 | -5.16% | [-17.5, 9.04] | $180.57 | 15 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 162 | 80.2% | $6.08 | 0.38% | [-4.75, 5.48] | $62.20 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.3, 6.64] | $0.00 | 0 |
| YES-maker | 113 | 49.6% | $-84.77 | -7.5% | [-21.99, 7.47] | $181.96 | 0 |
