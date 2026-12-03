# Evaluation summary

Sources: results/emp/FOODS_3_555__CA_1/dev/nominal.csv, results/emp/FOODS_3_555__CA_1/dev/replay.csv, results/emp/FOODS_3_555__CA_1/dev/world_scale_1.1.csv, results/emp/FOODS_3_555__CA_1/dev/world_scale_1.2.csv, results/emp/FOODS_3_555__CA_1/dev/param_uncertainty.csv

## empirical (historical_replay_test_windows)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 15205.6 | [14797.9, 15613.3] | over 43 demand seeds |  | 15237.0 | 0.996 | 1.1 | 25.4 |  |
| static_base_stock | 14824.6 | [14440.7, 15208.6] | over 43 demand seeds |  | 14847.5 | 0.997 | 1.3 | 31.0 |  |
| rf_v2 | 15123.5 | [14708.7, 15538.3] | over 43 demand seeds |  | 15147.8 | 0.997 | 0.7 | 24.8 |  |
| ppo | 15079.7 | [15038.4, 15121.0] | over 5 training seeds | 15038 to 15113 | 15134.8 | 0.993 | 2.4 | 25.4 |  |
| dqn | 14932.8 | [14730.5, 15135.1] | over 5 training seeds | 14778 to 15166 | 14982.1 | 0.994 | 1.9 | 29.8 |  |
| always_order_20 | 9401.7 | [8151.1, 10652.4] | over 43 demand seeds |  | 9486.5 | 0.990 | 2.7 | 109.0 |  |
| dp_fitted_model | 15188.2 | [14778.8, 15597.6] | over 43 demand seeds |  | 15231.3 | 0.995 | 2.5 | 25.7 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +381.0 | [326.2, 435.7] |  | better (demand seeds) |
| rf_v2 | +298.9 | [254.5, 343.3] |  | better (demand seeds) |
| dp_fitted_model | +363.6 | [309.9, 417.3] |  | better (demand seeds) |
| always_order_20 | -5422.9 | [-6308.4, -4537.4] |  | worse (demand seeds) |
| ppo | +255.1 | [206.7, 303.5] | [213.8, 296.4] | better (training seeds) |
| dqn | +108.2 | [63.7, 152.7] | [-94.1, 310.5] | no significant difference (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -381.0 | [-435.7, -326.2] |  | worse (demand seeds) |
| rf_v2 | -82.1 | [-112.0, -52.2] |  | worse (demand seeds) |
| dp_fitted_model | -17.4 | [-35.4, 0.6] |  | no significant difference (demand seeds) |
| always_order_20 | -5803.9 | [-6670.9, -4936.9] |  | worse (demand seeds) |
| ppo | -125.9 | [-164.9, -86.8] | [-167.2, -84.6] | worse (training seeds) |
| dqn | -272.8 | [-304.1, -241.5] | [-475.1, -70.5] | worse (training seeds) |

## empirical (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17245.0 | [17133.8, 17356.3] | over 100 demand seeds |  | 17367.7 | 0.987 | 4.3 | 19.4 |  |
| static_base_stock | 16723.3 | [16612.5, 16834.1] | over 100 demand seeds |  | 16887.6 | 0.982 | 4.9 | 25.3 |  |
| rf_v2 | 17188.2 | [17073.2, 17303.2] | over 100 demand seeds |  | 17300.8 | 0.988 | 4.2 | 19.0 |  |
| ppo | 17098.6 | [17085.7, 17111.4] | over 5 training seeds | 17082 to 17108 | 17260.6 | 0.982 | 5.6 | 19.1 |  |
| dqn | 17067.2 | [16993.5, 17140.9] | over 5 training seeds | 16985 to 17146 | 17209.1 | 0.985 | 4.6 | 21.9 |  |
| always_order_20 | 16187.5 | [15984.3, 16390.7] | over 100 demand seeds |  | 16444.7 | 0.972 | 7.2 | 27.5 |  |
| dp_fitted_model | 17311.9 | [17198.8, 17425.0] | over 100 demand seeds |  | 17430.8 | 0.987 | 4.3 | 18.8 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +521.7 | [479.9, 563.5] |  | better (demand seeds) |
| rf_v2 | +464.9 | [434.6, 495.1] |  | better (demand seeds) |
| dp_fitted_model | +588.5 | [537.6, 639.5] |  | better (demand seeds) |
| always_order_20 | -535.8 | [-667.8, -403.9] |  | worse (demand seeds) |
| ppo | +375.3 | [337.4, 413.1] | [362.4, 388.1] | better (training seeds) |
| dqn | +343.9 | [303.4, 384.4] | [270.2, 417.6] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -521.7 | [-563.5, -479.9] |  | worse (demand seeds) |
| rf_v2 | -56.8 | [-85.1, -28.6] |  | worse (demand seeds) |
| dp_fitted_model | +66.9 | [47.6, 86.1] |  | better (demand seeds) |
| always_order_20 | -1057.5 | [-1185.8, -929.2] |  | worse (demand seeds) |
| ppo | -146.4 | [-173.7, -119.1] | [-159.3, -133.6] | worse (training seeds) |
| dqn | -177.8 | [-196.6, -159.0] | [-251.5, -104.1] | worse (training seeds) |

## empirical (param_uncertainty)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17373.2 | [17266.3, 17480.2] | over 100 demand seeds |  | 17493.2 | 0.987 | 4.2 | 19.0 |  |
| static_base_stock | 16848.7 | [16738.5, 16958.8] | over 100 demand seeds |  | 17008.6 | 0.983 | 4.5 | 24.9 |  |
| rf_v2 | 17285.8 | [17179.1, 17392.5] | over 100 demand seeds |  | 17403.7 | 0.987 | 4.3 | 18.6 |  |
| ppo | 17198.6 | [17161.1, 17236.2] | over 5 training seeds | 17163 to 17246 | 17366.7 | 0.982 | 5.7 | 18.6 |  |
| dqn | 17184.6 | [17104.4, 17264.8] | over 5 training seeds | 17096 to 17256 | 17327.1 | 0.985 | 4.6 | 21.5 |  |
| always_order_20 | 16319.7 | [16143.9, 16495.5] | over 100 demand seeds |  | 16614.9 | 0.968 | 8.6 | 25.5 |  |
| dp_fitted_model | 17431.8 | [17325.0, 17538.6] | over 100 demand seeds |  | 17550.4 | 0.987 | 4.5 | 18.3 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +524.6 | [477.2, 571.9] |  | better (demand seeds) |
| rf_v2 | +437.1 | [398.7, 475.6] |  | better (demand seeds) |
| dp_fitted_model | +583.2 | [524.9, 641.4] |  | better (demand seeds) |
| always_order_20 | -529.0 | [-640.1, -417.9] |  | worse (demand seeds) |
| ppo | +350.0 | [302.5, 397.5] | [312.4, 387.5] | better (training seeds) |
| dqn | +335.9 | [284.8, 387.1] | [255.8, 416.1] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -524.6 | [-571.9, -477.2] |  | worse (demand seeds) |
| rf_v2 | -87.4 | [-113.7, -61.2] |  | worse (demand seeds) |
| dp_fitted_model | +58.6 | [39.3, 77.9] |  | better (demand seeds) |
| always_order_20 | -1053.6 | [-1163.1, -944.0] |  | worse (demand seeds) |
| ppo | -174.6 | [-199.2, -150.0] | [-212.2, -137.0] | worse (training seeds) |
| dqn | -188.6 | [-208.3, -168.9] | [-268.8, -108.5] | worse (training seeds) |

## empirical (world_scale=1.1)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 18745.0 | [18635.8, 18854.3] | over 100 demand seeds |  | 19064.5 | 0.968 | 10.0 | 14.6 |  |
| static_base_stock | 18202.9 | [18089.8, 18316.1] | over 100 demand seeds |  | 18579.3 | 0.963 | 9.1 | 20.6 |  |
| rf_v2 | 18707.0 | [18596.7, 18817.2] | over 100 demand seeds |  | 19015.9 | 0.969 | 9.8 | 14.3 |  |
| ppo | 18459.3 | [18385.6, 18533.0] | over 5 training seeds | 18408 to 18538 | 18866.6 | 0.960 | 11.7 | 14.3 |  |
| dqn | 18498.1 | [18339.7, 18656.4] | over 5 training seeds | 18327 to 18613 | 18875.6 | 0.963 | 10.6 | 16.2 |  |
| always_order_20 | 16829.5 | [16768.7, 16890.4] | over 100 demand seeds |  | 17860.9 | 0.898 | 24.8 | 9.2 |  |
| dp_fitted_model | 18765.1 | [18658.6, 18871.7] | over 100 demand seeds |  | 19102.7 | 0.967 | 10.9 | 13.4 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +542.1 | [481.1, 603.1] |  | better (demand seeds) |
| rf_v2 | +504.0 | [456.2, 551.8] |  | better (demand seeds) |
| dp_fitted_model | +562.2 | [489.8, 634.6] |  | better (demand seeds) |
| always_order_20 | -1373.4 | [-1508.2, -1238.5] |  | worse (demand seeds) |
| ppo | +256.4 | [200.3, 312.4] | [182.7, 330.0] | better (training seeds) |
| dqn | +295.1 | [235.9, 354.4] | [136.8, 453.4] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -542.1 | [-603.1, -481.1] |  | worse (demand seeds) |
| rf_v2 | -38.1 | [-69.2, -7.0] |  | worse (demand seeds) |
| dp_fitted_model | +20.1 | [-4.7, 44.9] |  | no significant difference (demand seeds) |
| always_order_20 | -1915.5 | [-2057.7, -1773.2] |  | worse (demand seeds) |
| ppo | -285.7 | [-315.2, -256.3] | [-359.4, -212.1] | worse (training seeds) |
| dqn | -247.0 | [-274.6, -219.4] | [-405.3, -88.7] | worse (training seeds) |

## empirical (world_scale=1.2)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 19726.7 | [19639.3, 19814.2] | over 100 demand seeds |  | 20377.6 | 0.941 | 17.5 | 10.8 |  |
| static_base_stock | 19215.0 | [19108.0, 19322.0] | over 100 demand seeds |  | 19920.6 | 0.936 | 14.1 | 16.8 |  |
| rf_v2 | 19711.3 | [19615.5, 19807.1] | over 100 demand seeds |  | 20347.2 | 0.942 | 17.1 | 10.7 |  |
| ppo | 19272.4 | [19124.2, 19420.6] | over 5 training seeds | 19150 to 19396 | 20068.6 | 0.927 | 19.9 | 10.7 |  |
| dqn | 19317.6 | [18963.3, 19671.8] | over 5 training seeds | 18949 to 19609 | 20091.8 | 0.929 | 18.9 | 11.8 |  |
| always_order_20 | 16229.3 | [16164.2, 16294.4] | over 100 demand seeds |  | 18140.5 | 0.826 | 39.4 | 4.6 |  |
| dp_fitted_model | 19640.5 | [19563.3, 19717.7] | over 100 demand seeds |  | 20350.7 | 0.935 | 20.4 | 9.2 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +511.7 | [435.6, 587.8] |  | better (demand seeds) |
| rf_v2 | +496.3 | [426.4, 566.2] |  | better (demand seeds) |
| dp_fitted_model | +425.5 | [338.1, 512.8] |  | better (demand seeds) |
| always_order_20 | -2985.7 | [-3131.3, -2840.2] |  | worse (demand seeds) |
| ppo | +57.4 | [-23.1, 137.9] | [-90.8, 205.6] | no significant difference (training seeds) |
| dqn | +102.6 | [32.0, 173.1] | [-251.7, 456.8] | no significant difference (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -511.7 | [-587.8, -435.6] |  | worse (demand seeds) |
| rf_v2 | -15.4 | [-45.8, 14.9] |  | no significant difference (demand seeds) |
| dp_fitted_model | -86.2 | [-117.3, -55.2] |  | worse (demand seeds) |
| always_order_20 | -3497.4 | [-3628.7, -3366.2] |  | worse (demand seeds) |
| ppo | -454.3 | [-492.3, -416.4] | [-602.5, -306.2] | worse (training seeds) |
| dqn | -409.2 | [-446.1, -372.2] | [-763.4, -54.9] | worse (training seeds) |
