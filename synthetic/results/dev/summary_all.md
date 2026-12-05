# Evaluation summary

Sources: results/dev/overdispersed_all.csv, results/dev/seasonal_shock_all.csv, results/dev/seasonal_shock_shock24.csv, results/dev/seasonal_shock_shock6.csv, results/dev/seasonal_shock_start8.csv, results/dev/seasonal_shock_start80.csv, results/dev/stationary_all.csv

Final paper scope: Time-aware base-stock, Random Forest (legacy data id `rf_v2`), Dynamic Programming, PPO, and DQN. Frozen source CSVs remain unfiltered.

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 16871.7 | [16723.4, 17020.0] | over 100 demand seeds |  | 17032.7 | 0.982 | 4.7 | 22.4 | 0.00% |
| Time-aware base-stock | 16817.6 | [16670.8, 16964.4] | over 100 demand seeds |  | 16986.7 | 0.982 | 5.0 | 22.0 | 0.32% |
| Random Forest (RF) | 16740.9 | [16592.5, 16889.3] | over 100 demand seeds |  | 16918.3 | 0.981 | 5.3 | 21.1 | 0.78% |
| PPO | 16675.2 | [16640.3, 16710.0] | over 5 training seeds | 16626 to 16695 | 16871.9 | 0.978 | 5.6 | 22.9 | 1.17% |
| DQN | 16712.3 | [16688.2, 16736.3] | over 5 training seeds | 16691 to 16738 | 16873.4 | 0.982 | 4.6 | 25.1 | 0.95% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -76.7 | [-102.0, -51.5] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +54.1 | [31.8, 76.3] |  | better (demand seeds) |
| PPO | -142.5 | [-164.3, -120.7] | [-177.4, -107.6] | worse (training seeds) |
| DQN | -105.3 | [-128.3, -82.4] | [-129.4, -81.3] | worse (training seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (shock-ignoring) | 17582.2 | [17510.5, 17653.8] | over 100 demand seeds |  | 17855.7 | 0.971 | 8.3 | 12.0 |  |
| Time-aware base-stock | 17661.4 | [17582.9, 17739.8] | over 100 demand seeds |  | 17833.2 | 0.982 | 5.4 | 16.7 |  |
| Random Forest (RF) | 17657.4 | [17582.2, 17732.6] | over 100 demand seeds |  | 17834.3 | 0.981 | 5.3 | 14.4 |  |
| PPO | 17660.3 | [17654.9, 17665.8] | over 5 training seeds | 17656 to 17668 | 17831.4 | 0.982 | 5.4 | 16.7 |  |
| DQN | 17626.8 | [17597.6, 17656.0] | over 5 training seeds | 17595 to 17656 | 17799.0 | 0.982 | 5.3 | 17.5 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -4.0 | [-34.6, 26.6] |  | no significant difference (demand seeds) |
| Dynamic Programming (shock-ignoring) | -79.2 | [-100.7, -57.7] |  | worse (demand seeds) |
| PPO | -1.0 | [-26.1, 24.0] | [-6.5, 4.4] | no significant difference (training seeds) |
| DQN | -34.6 | [-58.9, -10.2] | [-63.8, -5.3] | worse (training seeds) |

## seasonal_shock (shock_size=12,start=8)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Time-aware base-stock | 17667.0 | [17589.3, 17744.8] | over 100 demand seeds |  | 17836.3 | 0.982 | 5.2 | 16.7 |  |
| Random Forest (RF) | 17561.5 | [17484.8, 17638.1] | over 100 demand seeds |  | 17770.7 | 0.978 | 5.8 | 14.4 |  |
| PPO | 17582.1 | [17556.5, 17607.7] | over 5 training seeds | 17560 to 17605 | 17779.9 | 0.979 | 5.7 | 16.6 |  |
| DQN | 17559.4 | [17459.8, 17658.9] | over 5 training seeds | 17447 to 17656 | 17755.1 | 0.979 | 5.7 | 17.4 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -105.6 | [-131.5, -79.7] |  | worse (demand seeds) |
| PPO | -85.0 | [-104.9, -65.0] | [-110.5, -59.4] | worse (training seeds) |
| DQN | -107.7 | [-127.2, -88.2] | [-207.3, -8.1] | worse (training seeds) |

## seasonal_shock (shock_size=12,start=80)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Time-aware base-stock | 17365.2 | [17280.1, 17450.3] | over 100 demand seeds |  | 17628.5 | 0.972 | 6.6 | 17.3 |  |
| Random Forest (RF) | 17579.9 | [17500.4, 17659.5] | over 100 demand seeds |  | 17788.3 | 0.978 | 6.1 | 14.4 |  |
| PPO | 17458.7 | [17392.6, 17524.8] | over 5 training seeds | 17379 to 17518 | 17672.7 | 0.977 | 5.9 | 17.1 |  |
| DQN | 17389.6 | [17266.8, 17512.4] | over 5 training seeds | 17234 to 17497 | 17637.1 | 0.973 | 6.7 | 17.6 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | +214.7 | [188.6, 240.9] |  | better (demand seeds) |
| PPO | +93.5 | [68.6, 118.4] | [27.4, 159.6] | better (training seeds) |
| DQN | +24.4 | [5.3, 43.5] | [-98.4, 147.2] | no significant difference (training seeds) |

## seasonal_shock (shock_size=24)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Time-aware base-stock | 17408.4 | [17328.9, 17487.9] | over 100 demand seeds |  | 17866.5 | 0.952 | 7.2 | 16.6 |  |
| Random Forest (RF) | 17583.1 | [17508.7, 17657.4] | over 100 demand seeds |  | 17990.6 | 0.958 | 7.3 | 14.1 |  |
| PPO | 17584.5 | [17563.1, 17605.8] | over 5 training seeds | 17568 to 17610 | 17984.4 | 0.958 | 7.3 | 16.5 |  |
| DQN | 17453.0 | [17402.8, 17503.3] | over 5 training seeds | 17417 to 17521 | 17895.4 | 0.954 | 8.0 | 16.7 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | +174.7 | [143.5, 205.8] |  | better (demand seeds) |
| PPO | +176.1 | [146.1, 206.0] | [154.7, 197.4] | better (training seeds) |
| DQN | +44.6 | [17.6, 71.7] | [-5.6, 94.9] | no significant difference (training seeds) |

## seasonal_shock (shock_size=6)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Time-aware base-stock | 17661.9 | [17583.9, 17739.8] | over 100 demand seeds |  | 17734.6 | 0.992 | 3.4 | 17.0 |  |
| Random Forest (RF) | 17622.7 | [17548.7, 17696.6] | over 100 demand seeds |  | 17715.9 | 0.990 | 4.2 | 14.5 |  |
| PPO | 17586.5 | [17574.8, 17598.1] | over 5 training seeds | 17571 to 17594 | 17684.2 | 0.989 | 4.0 | 16.9 |  |
| DQN | 17555.7 | [17518.3, 17593.2] | over 5 training seeds | 17513 to 17585 | 17653.4 | 0.989 | 4.1 | 17.8 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -39.2 | [-64.3, -14.1] |  | worse (demand seeds) |
| PPO | -75.4 | [-92.8, -58.1] | [-87.1, -63.8] | worse (training seeds) |
| DQN | -106.1 | [-123.7, -88.6] | [-143.6, -68.7] | worse (training seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 17533.8 | [17453.8, 17613.7] | over 100 demand seeds |  | 17608.2 | 0.992 | 4.0 | 12.9 | 0.11% |
| Time-aware base-stock | 17499.5 | [17419.0, 17579.9] | over 100 demand seeds |  | 17570.0 | 0.992 | 3.7 | 13.1 | 0.31% |
| Random Forest (RF) | 17455.6 | [17372.9, 17538.3] | over 100 demand seeds |  | 17526.5 | 0.992 | 3.7 | 12.8 | 0.56% |
| PPO | 17401.8 | [17387.4, 17416.3] | over 5 training seeds | 17382 to 17411 | 17511.6 | 0.988 | 5.5 | 12.7 | 0.86% |
| DQN | 17366.8 | [17337.0, 17396.7] | over 5 training seeds | 17343 to 17406 | 17467.9 | 0.989 | 4.9 | 14.5 | 1.06% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -43.9 | [-55.5, -32.3] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +34.3 | [22.3, 46.3] |  | better (demand seeds) |
| PPO | -97.6 | [-110.4, -84.9] | [-112.1, -83.2] | worse (training seeds) |
| DQN | -132.7 | [-148.9, -116.4] | [-162.5, -102.8] | worse (training seeds) |
