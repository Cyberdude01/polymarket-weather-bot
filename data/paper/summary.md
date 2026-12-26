# Paper trading scoreboard

Updated 2026-12-26 22:44 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 188 | 83.5% | $80.36 | 4.27% | [-1.2, 9.94] | $59.07 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.28, 6.63] | $0.00 | 0 |
| 3 | YES-maker | 113 | 53.1% | $1.39 | 0.12% | [-13.53, 13.35] | $150.27 | 20 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 145 | 80.7% | $13.71 | 0.95% | [-5.36, 6.42] | $59.68 | 0 |
| YES-fav | 14 | 100.0% | $8.42 | 6.01% | [5.3, 6.6] | $0.00 | 0 |
| YES-maker | 102 | 52.0% | $-26.32 | -2.58% | [-17.07, 11.63] | $152.49 | 0 |
