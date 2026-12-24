# Paper trading scoreboard

Updated 2026-12-24 07:19 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 125 | 88.0% | $122.57 | 9.81% | [5.98, 13.39] | $21.14 | 23 |
| 2 | YES-maker | 74 | 59.5% | $86.32 | 11.67% | [0.75, 21.21] | $40.40 | 18 |
| 3 | YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.76, 6.41] | $0.00 | 1 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 96 | 84.4% | $51.32 | 5.35% | [0.37, 9.43] | $23.26 | 0 |
| YES-maker | 69 | 58.0% | $62.75 | 9.09% | [-5.0, 19.96] | $55.10 | 0 |
| YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.76, 6.41] | $0.00 | 0 |
