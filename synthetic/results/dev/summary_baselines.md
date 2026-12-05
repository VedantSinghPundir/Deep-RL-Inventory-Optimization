# Evaluation summary

Sources: results/dev/overdispersed_baselines.csv, results/dev/seasonal_shock_baselines.csv, results/dev/stationary_baselines.csv

Final paper scope: Time-aware base-stock, Random Forest (legacy data id `rf_v2`), Dynamic Programming, PPO, and DQN. Frozen source CSVs remain unfiltered.

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 16871.7 | [16723.4, 17020.0] | over 100 demand seeds |  | 17032.7 | 0.982 | 4.7 | 22.4 | 0.00% |
| Time-aware base-stock | 16817.6 | [16670.8, 16964.4] | over 100 demand seeds |  | 16986.7 | 0.982 | 5.0 | 22.0 | 0.32% |
| Random Forest (RF) | 16740.9 | [16592.5, 16889.3] | over 100 demand seeds |  | 16918.3 | 0.981 | 5.3 | 21.1 | 0.78% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -76.7 | [-102.0, -51.5] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +54.1 | [31.8, 76.3] |  | better (demand seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (shock-ignoring) | 17582.2 | [17510.5, 17653.8] | over 100 demand seeds |  | 17855.7 | 0.971 | 8.3 | 12.0 |  |
| Time-aware base-stock | 17661.4 | [17582.9, 17739.8] | over 100 demand seeds |  | 17833.2 | 0.982 | 5.4 | 16.7 |  |
| Random Forest (RF) | 17657.4 | [17582.2, 17732.6] | over 100 demand seeds |  | 17834.3 | 0.981 | 5.3 | 14.4 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -4.0 | [-34.6, 26.6] |  | no significant difference (demand seeds) |
| Dynamic Programming (shock-ignoring) | -79.2 | [-100.7, -57.7] |  | worse (demand seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (DP) | 17533.8 | [17453.8, 17613.7] | over 100 demand seeds |  | 17608.2 | 0.992 | 4.0 | 12.9 | 0.11% |
| Time-aware base-stock | 17499.5 | [17419.0, 17579.9] | over 100 demand seeds |  | 17570.0 | 0.992 | 3.7 | 13.1 | 0.31% |
| Random Forest (RF) | 17455.6 | [17372.9, 17538.3] | over 100 demand seeds |  | 17526.5 | 0.992 | 3.7 | 12.8 | 0.56% |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -43.9 | [-55.5, -32.3] |  | worse (demand seeds) |
| Dynamic Programming (DP) | +34.3 | [22.3, 46.3] |  | better (demand seeds) |
