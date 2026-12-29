# Paper trading scoreboard

Updated 2026-12-29 02:19 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 243 | 82.7% | $78.51 | 3.23% | [-1.17, 7.95] | $71.94 | 26 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.54, 6.93] | $0.00 | 0 |
| 3 | YES-maker | 144 | 50.7% | $-66.78 | -4.64% | [-16.01, 9.66] | $207.40 | 18 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 189 | 79.4% | $-17.24 | -0.91% | [-5.67, 3.92] | $83.62 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.54, 6.85] | $0.00 | 0 |
| YES-maker | 126 | 50.0% | $-83.89 | -6.66% | [-19.25, 7.55] | $201.34 | 0 |
