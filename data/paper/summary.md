# Paper trading scoreboard

Updated 2027-01-02 08:24 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 347 | 82.7% | $110.01 | 3.17% | [-1.67, 8.2] | $83.78 | 21 |
| 2 | YES-fav | 18 | 100.0% | $11.09 | 6.16% | [5.6, 6.66] | $0.00 | 0 |
| 3 | YES-maker | 208 | 51.9% | $-57.32 | -2.76% | [-12.07, 7.32] | $217.40 | 14 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 274 | 80.3% | $6.99 | 0.26% | [-5.49, 5.32] | $105.32 | 0 |
| YES-fav | 18 | 100.0% | $11.09 | 6.16% | [5.61, 6.69] | $0.00 | 0 |
| YES-maker | 177 | 52.0% | $-53.81 | -3.04% | [-14.32, 9.46] | $211.34 | 0 |
