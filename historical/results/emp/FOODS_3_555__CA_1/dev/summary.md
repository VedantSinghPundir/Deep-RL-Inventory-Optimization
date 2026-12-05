# Evaluation summary

Sources: results/emp/FOODS_3_555__CA_1/dev/nominal.csv, results/emp/FOODS_3_555__CA_1/dev/replay.csv, results/emp/FOODS_3_555__CA_1/dev/world_scale_1.1.csv, results/emp/FOODS_3_555__CA_1/dev/world_scale_1.2.csv, results/emp/FOODS_3_555__CA_1/dev/param_uncertainty.csv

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
| Dynamic Programming (fitted model) | 17311.9 | [17198.8, 17425.0] | over 100 demand seeds |  | 17430.8 | 0.987 | 4.3 | 18.8 |  |
| Time-aware base-stock | 17245.0 | [17133.8, 17356.3] | over 100 demand seeds |  | 17367.7 | 0.987 | 4.3 | 19.4 |  |
| Random Forest (RF) | 17188.2 | [17073.2, 17303.2] | over 100 demand seeds |  | 17300.8 | 0.988 | 4.2 | 19.0 |  |
| PPO | 17098.6 | [17085.7, 17111.4] | over 5 training seeds | 17082 to 17108 | 17260.6 | 0.982 | 5.6 | 19.1 |  |
| DQN | 17067.2 | [16993.5, 17140.9] | over 5 training seeds | 16985 to 17146 | 17209.1 | 0.985 | 4.6 | 21.9 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -56.8 | [-85.1, -28.6] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +66.9 | [47.6, 86.1] |  | better (demand seeds) |
| PPO | -146.4 | [-173.7, -119.1] | [-159.3, -133.6] | worse (training seeds) |
| DQN | -177.8 | [-196.6, -159.0] | [-251.5, -104.1] | worse (training seeds) |

## empirical (param_uncertainty)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 17431.8 | [17325.0, 17538.6] | over 100 demand seeds |  | 17550.4 | 0.987 | 4.5 | 18.3 |  |
| Time-aware base-stock | 17373.2 | [17266.3, 17480.2] | over 100 demand seeds |  | 17493.2 | 0.987 | 4.2 | 19.0 |  |
| Random Forest (RF) | 17285.8 | [17179.1, 17392.5] | over 100 demand seeds |  | 17403.7 | 0.987 | 4.3 | 18.6 |  |
| PPO | 17198.6 | [17161.1, 17236.2] | over 5 training seeds | 17163 to 17246 | 17366.7 | 0.982 | 5.7 | 18.6 |  |
| DQN | 17184.6 | [17104.4, 17264.8] | over 5 training seeds | 17096 to 17256 | 17327.1 | 0.985 | 4.6 | 21.5 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -87.4 | [-113.7, -61.2] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +58.6 | [39.3, 77.9] |  | better (demand seeds) |
| PPO | -174.6 | [-199.2, -150.0] | [-212.2, -137.0] | worse (training seeds) |
| DQN | -188.6 | [-208.3, -168.9] | [-268.8, -108.5] | worse (training seeds) |

## empirical (world_scale=1.1)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 18765.1 | [18658.6, 18871.7] | over 100 demand seeds |  | 19102.7 | 0.967 | 10.9 | 13.4 |  |
| Time-aware base-stock | 18745.0 | [18635.8, 18854.3] | over 100 demand seeds |  | 19064.5 | 0.968 | 10.0 | 14.6 |  |
| Random Forest (RF) | 18707.0 | [18596.7, 18817.2] | over 100 demand seeds |  | 19015.9 | 0.969 | 9.8 | 14.3 |  |
| PPO | 18459.3 | [18385.6, 18533.0] | over 5 training seeds | 18408 to 18538 | 18866.6 | 0.960 | 11.7 | 14.3 |  |
| DQN | 18498.1 | [18339.7, 18656.4] | over 5 training seeds | 18327 to 18613 | 18875.6 | 0.963 | 10.6 | 16.2 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -38.1 | [-69.2, -7.0] |  | worse (demand seeds) |
| Dynamic Programming (fitted model) | +20.1 | [-4.7, 44.9] |  | no significant difference (demand seeds) |
| PPO | -285.7 | [-315.2, -256.3] | [-359.4, -212.1] | worse (training seeds) |
| DQN | -247.0 | [-274.6, -219.4] | [-405.3, -88.7] | worse (training seeds) |

## empirical (world_scale=1.2)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| Dynamic Programming (fitted model) | 19640.5 | [19563.3, 19717.7] | over 100 demand seeds |  | 20350.7 | 0.935 | 20.4 | 9.2 |  |
| Time-aware base-stock | 19726.7 | [19639.3, 19814.2] | over 100 demand seeds |  | 20377.6 | 0.941 | 17.5 | 10.8 |  |
| Random Forest (RF) | 19711.3 | [19615.5, 19807.1] | over 100 demand seeds |  | 20347.2 | 0.942 | 17.1 | 10.7 |  |
| PPO | 19272.4 | [19124.2, 19420.6] | over 5 training seeds | 19150 to 19396 | 20068.6 | 0.927 | 19.9 | 10.7 |  |
| DQN | 19317.6 | [18963.3, 19671.8] | over 5 training seeds | 18949 to 19609 | 20091.8 | 0.929 | 18.9 | 11.8 |  |

### Paired difference against Time-aware base-stock

| policy | mean reward minus Time-aware base-stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| Random Forest (RF) | -15.4 | [-45.8, 14.9] |  | no significant difference (demand seeds) |
| Dynamic Programming (fitted model) | -86.2 | [-117.3, -55.2] |  | worse (demand seeds) |
| PPO | -454.3 | [-492.3, -416.4] | [-602.5, -306.2] | worse (training seeds) |
| DQN | -409.2 | [-446.1, -372.2] | [-763.4, -54.9] | worse (training seeds) |
