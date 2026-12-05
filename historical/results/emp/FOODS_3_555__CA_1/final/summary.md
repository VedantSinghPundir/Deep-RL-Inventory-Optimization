# Evaluation summary

Sources: results/emp/FOODS_3_555__CA_1/final/nominal.csv, results/emp/FOODS_3_555__CA_1/final/replay.csv, results/emp/FOODS_3_555__CA_1/final/world_scale_1.1.csv, results/emp/FOODS_3_555__CA_1/final/world_scale_1.2.csv, results/emp/FOODS_3_555__CA_1/final/param_uncertainty.csv

Final paper scope: Time-aware base-stock, Random Forest (legacy data id `rf_v2`), Dynamic Programming, PPO, and DQN. Frozen source CSVs remain unfiltered.

## empirical (historical_replay_test_windows)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 15188.2 | [14778.8, 15597.6] | over 43 demand seeds |  | 15231.3 | 0.995 | 2.5 | 25.7 |  |
| Time-aware base-stock | 15205.6 | [14797.9, 15613.3] | over 43 demand seeds |  | 15237.0 | 0.996 | 1.1 | 25.4 |  |
| Random Forest (RF) | 15123.5 | [14708.7, 15538.3] | over 43 demand seeds |  | 15147.8 | 0.997 | 0.7 | 24.8 |  |
| PPO | 15079.7 | [15038.4, 15121.0] | over 5 training seeds | 15038 to 15113 | 15134.8 | 0.993 | 2.4 | 25.4 |  |
| DQN | 14932.8 | [14730.5, 15135.1] | over 5 training seeds | 14778 to 15166 | 14982.1 | 0.994 | 1.9 | 29.8 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -82.1 | [-112.0, -52.2] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | -17.4 | [-35.4, 0.6] |  | no significant difference (demand seeds) |
| PPO | -125.9 | [-164.9, -86.8] | [-167.2, -84.6] | worse (training seeds) |
| DQN | -272.8 | [-304.1, -241.5] | [-475.1, -70.5] | worse (training seeds) |

## empirical (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 17147.5 | [17058.0, 17237.0] | over 200 demand seeds |  | 17253.0 | 0.988 | 4.0 | 19.3 |  |
| Time-aware base-stock | 17091.4 | [17003.2, 17179.6] | over 200 demand seeds |  | 17198.7 | 0.988 | 4.0 | 19.8 |  |
| Random Forest (RF) | 17001.3 | [16911.3, 17091.3] | over 200 demand seeds |  | 17105.8 | 0.989 | 3.8 | 19.4 |  |
| PPO | 16925.5 | [16915.9, 16935.1] | over 5 training seeds | 16919 to 16935 | 17077.2 | 0.983 | 5.2 | 19.5 |  |
| DQN | 16896.7 | [16821.8, 16971.5] | over 5 training seeds | 16810 to 16968 | 17025.9 | 0.986 | 4.2 | 22.5 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -90.1 | [-106.3, -73.8] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +56.1 | [44.0, 68.2] |  | better (demand seeds) |
| PPO | -165.9 | [-183.6, -148.2] | [-175.5, -156.3] | worse (training seeds) |
| DQN | -194.7 | [-209.3, -180.2] | [-269.6, -119.9] | worse (training seeds) |

## empirical (param_uncertainty)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 17167.0 | [17075.9, 17258.1] | over 200 demand seeds |  | 17280.3 | 0.988 | 4.1 | 19.2 |  |
| Time-aware base-stock | 17108.5 | [17017.2, 17199.7] | over 200 demand seeds |  | 17223.5 | 0.987 | 4.1 | 19.7 |  |
| Random Forest (RF) | 17035.6 | [16944.0, 17127.2] | over 200 demand seeds |  | 17144.7 | 0.988 | 3.8 | 19.3 |  |
| PPO | 16944.0 | [16921.7, 16966.3] | over 5 training seeds | 16923 to 16972 | 17104.4 | 0.982 | 5.2 | 19.4 |  |
| DQN | 16910.3 | [16835.1, 16985.6] | over 5 training seeds | 16837 to 16977 | 17050.2 | 0.985 | 4.4 | 22.4 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -72.8 | [-91.4, -54.3] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +58.5 | [44.8, 72.2] |  | better (demand seeds) |
| PPO | -164.5 | [-183.8, -145.2] | [-186.8, -142.2] | worse (training seeds) |
| DQN | -198.2 | [-214.0, -182.3] | [-273.4, -122.9] | worse (training seeds) |

## empirical (world_scale=1.1)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 18663.2 | [18590.7, 18735.7] | over 200 demand seeds |  | 18958.8 | 0.971 | 10.0 | 13.8 |  |
| Time-aware base-stock | 18622.0 | [18546.0, 18698.0] | over 200 demand seeds |  | 18903.8 | 0.972 | 9.0 | 14.9 |  |
| Random Forest (RF) | 18561.4 | [18483.7, 18639.1] | over 200 demand seeds |  | 18836.5 | 0.973 | 8.9 | 14.7 |  |
| PPO | 18341.4 | [18284.0, 18398.8] | over 5 training seeds | 18294 to 18408 | 18709.6 | 0.963 | 11.0 | 14.7 |  |
| DQN | 18374.0 | [18211.1, 18536.8] | over 5 training seeds | 18204 to 18502 | 18714.9 | 0.966 | 9.9 | 16.6 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -60.6 | [-80.8, -40.4] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +41.2 | [22.0, 60.5] |  | better (demand seeds) |
| PPO | -280.6 | [-304.6, -256.6] | [-338.0, -223.2] | worse (training seeds) |
| DQN | -248.0 | [-269.6, -226.5] | [-410.9, -85.2] | worse (training seeds) |

## empirical (world_scale=1.2)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 19585.3 | [19525.9, 19644.7] | over 200 demand seeds |  | 20236.1 | 0.940 | 19.1 | 9.5 |  |
| Time-aware base-stock | 19632.4 | [19568.8, 19696.0] | over 200 demand seeds |  | 20235.7 | 0.945 | 16.6 | 11.1 |  |
| Random Forest (RF) | 19604.2 | [19536.3, 19672.2] | over 200 demand seeds |  | 20193.1 | 0.946 | 16.3 | 11.1 |  |
| PPO | 19185.9 | [19044.7, 19327.0] | over 5 training seeds | 19073 to 19341 | 19930.2 | 0.932 | 19.0 | 11.1 |  |
| DQN | 19257.3 | [18913.4, 19601.2] | over 5 training seeds | 18900 to 19526 | 19972.8 | 0.934 | 17.9 | 12.1 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -28.2 | [-51.2, -5.2] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | -47.1 | [-68.5, -25.7] |  | worse (demand seeds) |
| PPO | -446.6 | [-473.7, -419.4] | [-587.7, -305.4] | worse (training seeds) |
| DQN | -375.2 | [-400.9, -349.5] | [-719.1, -31.2] | worse (training seeds) |
