# Paper trading scoreboard

Updated 2026-12-26 14:25 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 180 | 84.4% | $96.59 | 5.37% | [-0.05, 10.92] | $53.41 | 23 |
| 2 | YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.06, 6.29] | $0.00 | 1 |
| 3 | YES-maker | 103 | 52.4% | $-15.26 | -1.48% | [-15.55, 13.32] | $130.27 | 24 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 138 | 81.2% | $19.93 | 1.44% | [-4.89, 7.28] | $59.68 | 0 |
| YES-fav | 13 | 100.0% | $7.53 | 5.79% | [5.11, 6.3] | $0.00 | 0 |
| YES-maker | 95 | 51.6% | $-31.05 | -3.27% | [-18.78, 12.56] | $122.49 | 0 |
