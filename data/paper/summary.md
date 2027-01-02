# Paper trading scoreboard

Updated 2027-01-02 01:10 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 341 | 82.7% | $106.55 | 3.12% | [-1.54, 8.23] | $83.78 | 21 |
| 2 | YES-fav | 18 | 100.0% | $11.09 | 6.16% | [5.57, 6.69] | $0.00 | 0 |
| 3 | YES-maker | 205 | 52.2% | $-47.53 | -2.32% | [-12.54, 8.75] | $217.40 | 13 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 271 | 80.4% | $11.83 | 0.44% | [-5.05, 5.84] | $105.32 | 0 |
| YES-fav | 18 | 100.0% | $11.09 | 6.16% | [5.61, 6.69] | $0.00 | 0 |
| YES-maker | 175 | 52.0% | $-54.01 | -3.09% | [-14.43, 9.34] | $211.34 | 0 |
