# Paper trading scoreboard

Updated 2026-12-31 22:07 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 314 | 82.2% | $80.47 | 2.56% | [-2.37, 7.74] | $83.78 | 22 |
| 2 | YES-fav | 15 | 100.0% | $9.27 | 6.18% | [5.48, 6.79] | $0.00 | 1 |
| 3 | YES-maker | 190 | 51.6% | $-59.34 | -3.12% | [-13.14, 8.48] | $217.40 | 13 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 248 | 79.4% | $-18.03 | -0.73% | [-6.33, 4.4] | $105.32 | 0 |
| YES-fav | 15 | 100.0% | $9.27 | 6.18% | [5.53, 6.81] | $0.00 | 0 |
| YES-maker | 165 | 50.9% | $-81.04 | -4.91% | [-17.15, 7.81] | $211.34 | 0 |
