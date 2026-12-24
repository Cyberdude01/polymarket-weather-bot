# Paper trading scoreboard

Updated 2026-12-24 00:46 UTC. Stake $10 per order, no real money. Ranked by net profit after fees.

| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NO-maker | 119 | 88.2% | $119.90 | 10.08% | [5.88, 13.79] | $21.14 | 24 |
| 2 | YES-maker | 70 | 60.0% | $88.53 | 12.65% | [0.53, 21.92] | $40.40 | 15 |
| 3 | YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.8, 6.38] | $0.00 | 0 |

## Strict fills

The same trades, counting a maker order only if the mid price went more than 2c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.

| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NO-maker | 90 | 84.4% | $48.65 | 5.41% | [-0.09, 9.95] | $23.26 | 0 |
| YES-maker | 65 | 58.5% | $64.96 | 9.99% | [-5.3, 21.93] | $55.10 | 0 |
| YES-fav | 8 | 100.0% | $4.48 | 5.6% | [4.79, 6.37] | $0.00 | 0 |
