# Paper trading scoreboard

Updated 2026-12-24 15:03 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 127 | 88.2% | $127.68 | 10.05% | [6.2, 13.68] | $21.14 | 32 |
| 2 | YES-maker | 76 | 60.5% | $107.24 | 14.11% | [3.14, 23.97] | $40.40 | 19 |
| 3 | YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.77, 6.41] | $0.00 | 1 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 98 | 84.7% | $56.43 | 5.76% | [0.53, 9.95] | $23.26 | 0 |
| YES-maker | 70 | 58.6% | $71.44 | 10.21% | [-4.48, 20.99] | $55.10 | 0 |
| YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.8, 6.44] | $0.00 | 0 |
