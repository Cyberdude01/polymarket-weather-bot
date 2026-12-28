# Paper trading scoreboard

Updated 2026-12-28 18:53 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 233 | 82.4% | $67.71 | 2.91% | [-1.7, 7.89] | $76.16 | 24 |
| 2 | YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.47, 6.85] | $0.00 | 0 |
| 3 | YES-maker | 141 | 50.4% | $-71.56 | -5.08% | [-16.57, 8.58] | $207.40 | 16 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 182 | 79.1% | $-21.16 | -1.16% | [-6.16, 3.87] | $89.90 | 0 |
| YES-fav | 14 | 100.0% | $8.75 | 6.25% | [5.49, 6.88] | $0.00 | 0 |
| YES-maker | 123 | 49.6% | $-88.68 | -7.21% | [-19.99, 7.32] | $201.34 | 0 |
