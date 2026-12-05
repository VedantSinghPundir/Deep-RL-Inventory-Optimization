# Evaluation summary

Sources: results/final/overdispersed.csv, results/final/seasonal_shock.csv, results/final/stationary.csv

Final paper scope: Time-aware base-stock, Random Forest (legacy data id `rf_v2`), Dynamic Programming, PPO, and DQN. Frozen source CSVs remain unfiltered.

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 16754.7 | [16660.0, 16849.5] | over 200 demand seeds |  | 16895.5 | 0.984 | 4.1 | 22.9 | 0.70% |
| Time-aware base-stock | 16708.5 | [16614.2, 16802.7] | over 200 demand seeds |  | 16856.3 | 0.984 | 4.4 | 22.4 | 0.97% |
| Random Forest (RF) | 16627.9 | [16531.5, 16724.2] | over 200 demand seeds |  | 16784.1 | 0.983 | 4.6 | 21.5 | 1.45% |
| PPO | 16553.4 | [16522.4, 16584.4] | over 5 training seeds | 16510 to 16570 | 16729.3 | 0.981 | 5.0 | 23.4 | 1.89% |
| DQN | 16585.5 | [16560.3, 16610.7] | over 5 training seeds | 16562 to 16617 | 16729.8 | 0.984 | 4.1 | 25.7 | 1.70% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -80.6 | [-95.5, -65.7] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +46.2 | [30.6, 61.9] |  | better (demand seeds) |
| PPO | -155.1 | [-169.9, -140.3] | [-186.1, -124.1] | worse (training seeds) |
| DQN | -123.0 | [-137.7, -108.4] | [-148.2, -97.8] | worse (training seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (shock-ignoring) | 17578.9 | [17524.5, 17633.2] | over 200 demand seeds |  | 17842.2 | 0.972 | 7.8 | 12.0 |  |
| Time-aware base-stock | 17631.5 | [17572.9, 17690.2] | over 200 demand seeds |  | 17801.0 | 0.982 | 5.3 | 16.8 |  |
| Random Forest (RF) | 17632.5 | [17572.8, 17692.1] | over 200 demand seeds |  | 17804.6 | 0.982 | 5.1 | 14.5 |  |
| PPO | 17588.2 | [17578.5, 17597.9] | over 5 training seeds | 17579 to 17598 | 17771.9 | 0.980 | 5.5 | 16.8 |  |
| DQN | 17585.5 | [17560.0, 17611.0] | over 5 training seeds | 17558 to 17602 | 17757.4 | 0.982 | 5.1 | 17.7 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | +1.0 | [-17.1, 19.0] |  | no significant difference (demand seeds) |
| Dynamic Programming (shock-ignoring) | -52.7 | [-68.0, -37.3] |  | worse (demand seeds) |
| PPO | -43.3 | [-58.2, -28.4] | [-53.0, -33.6] | worse (training seeds) |
| DQN | -46.0 | [-60.9, -31.2] | [-71.5, -20.5] | worse (training seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 17481.7 | [17422.5, 17540.9] | over 200 demand seeds |  | 17556.3 | 0.992 | 3.9 | 13.1 | 0.41% |
| Time-aware base-stock | 17448.4 | [17388.8, 17508.1] | over 200 demand seeds |  | 17519.2 | 0.992 | 3.7 | 13.3 | 0.60% |
| Random Forest (RF) | 17397.3 | [17336.4, 17458.2] | over 200 demand seeds |  | 17470.0 | 0.992 | 3.8 | 13.0 | 0.89% |
| PPO | 17344.9 | [17334.1, 17355.7] | over 5 training seeds | 17334 to 17355 | 17455.5 | 0.988 | 5.4 | 12.9 | 1.19% |
| DQN | 17302.9 | [17273.5, 17332.4] | over 5 training seeds | 17271 to 17334 | 17406.9 | 0.988 | 5.0 | 14.7 | 1.43% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -51.1 | [-58.6, -43.6] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +33.3 | [24.8, 41.7] |  | better (demand seeds) |
| PPO | -103.5 | [-112.4, -94.6] | [-114.3, -92.7] | worse (training seeds) |
| DQN | -145.5 | [-157.0, -134.0] | [-175.0, -116.0] | worse (training seeds) |
