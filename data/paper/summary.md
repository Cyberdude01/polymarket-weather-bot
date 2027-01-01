# Paper trading scoreboard

Updated 2027-01-01 03:09 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 320 | 81.9% | $70.94 | 2.22% | [-2.69, 6.98] | $83.78 | 23 |
| 2 | YES-fav | 16 | 100.0% | $9.99 | 6.25% | [5.63, 6.81] | $0.00 | 1 |
| 3 | YES-maker | 193 | 51.8% | $-51.56 | -2.67% | [-12.43, 8.67] | $217.40 | 14 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 251 | 79.3% | $-21.80 | -0.87% | [-6.38, 4.16] | $105.32 | 0 |
| YES-fav | 16 | 100.0% | $9.99 | 6.25% | [5.64, 6.8] | $0.00 | 0 |
| YES-maker | 168 | 51.2% | $-73.26 | -4.36% | [-16.1, 8.44] | $211.34 | 0 |
