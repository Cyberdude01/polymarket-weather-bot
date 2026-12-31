# Paper trading scoreboard

Updated 2026-12-31 07:53 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 299 | 81.9% | $67.16 | 2.25% | [-3.07, 7.23] | $72.43 | 25 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.53, 6.89] | $0.00 | 2 |
| 3 | YES-maker | 181 | 51.9% | $-43.61 | -2.41% | [-13.02, 8.9] | $207.40 | 13 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 234 | 79.1% | $-29.50 | -1.26% | [-7.55, 4.37] | $96.62 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.52, 6.89] | $0.00 | 0 |
| YES-maker | 158 | 51.9% | $-47.50 | -3.01% | [-15.49, 9.66] | $201.34 | 0 |
