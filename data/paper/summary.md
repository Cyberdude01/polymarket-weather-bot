# Paper trading scoreboard

Updated 2026-12-30 11:45 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 276 | 83.3% | $112.30 | 4.07% | [-0.43, 8.51] | $71.94 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.54, 6.89] | $0.00 | 0 |
| 3 | YES-maker | 166 | 51.8% | $-36.70 | -2.21% | [-13.6, 9.9] | $207.40 | 19 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 217 | 80.6% | $16.57 | 0.76% | [-4.0, 5.22] | $78.50 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.51, 6.91] | $0.00 | 0 |
| YES-maker | 144 | 52.1% | $-31.36 | -2.18% | [-15.71, 11.8] | $201.34 | 0 |
