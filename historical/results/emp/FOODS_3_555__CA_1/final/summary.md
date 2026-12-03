# Evaluation summary

Sources: results/emp/FOODS_3_555__CA_1/final/nominal.csv, results/emp/FOODS_3_555__CA_1/final/replay.csv, results/emp/FOODS_3_555__CA_1/final/world_scale_1.1.csv, results/emp/FOODS_3_555__CA_1/final/world_scale_1.2.csv, results/emp/FOODS_3_555__CA_1/final/param_uncertainty.csv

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
| time_aware_base_stock | 17091.4 | [17003.2, 17179.6] | over 200 demand seeds |  | 17198.7 | 0.988 | 4.0 | 19.8 |  |
| static_base_stock | 16552.3 | [16462.6, 16642.1] | over 200 demand seeds |  | 16703.2 | 0.983 | 4.2 | 25.7 |  |
| rf_v2 | 17001.3 | [16911.3, 17091.3] | over 200 demand seeds |  | 17105.8 | 0.989 | 3.8 | 19.4 |  |
| ppo | 16925.5 | [16915.9, 16935.1] | over 5 training seeds | 16919 to 16935 | 17077.2 | 0.983 | 5.2 | 19.5 |  |
| dqn | 16896.7 | [16821.8, 16971.5] | over 5 training seeds | 16810 to 16968 | 17025.9 | 0.986 | 4.2 | 22.5 |  |
| always_order_20 | 15792.7 | [15589.7, 15995.6] | over 200 demand seeds |  | 16018.4 | 0.976 | 6.5 | 32.5 |  |
| dp_fitted_model | 17147.5 | [17058.0, 17237.0] | over 200 demand seeds |  | 17253.0 | 0.988 | 4.0 | 19.3 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +539.1 | [508.6, 569.6] |  | better (demand seeds) |
| rf_v2 | +449.0 | [425.3, 472.6] |  | better (demand seeds) |
| dp_fitted_model | +595.2 | [558.7, 631.6] |  | better (demand seeds) |
| always_order_20 | -759.7 | [-900.4, -618.9] |  | worse (demand seeds) |
| ppo | +373.2 | [343.9, 402.5] | [363.6, 382.8] | better (training seeds) |
| dqn | +344.3 | [313.7, 375.0] | [269.5, 419.2] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -539.1 | [-569.6, -508.6] |  | worse (demand seeds) |
| rf_v2 | -90.1 | [-106.3, -73.8] |  | worse (demand seeds) |
| dp_fitted_model | +56.1 | [44.0, 68.2] |  | better (demand seeds) |
| always_order_20 | -1298.7 | [-1433.7, -1163.8] |  | worse (demand seeds) |
| ppo | -165.9 | [-183.6, -148.2] | [-175.5, -156.3] | worse (training seeds) |
| dqn | -194.7 | [-209.3, -180.2] | [-269.6, -119.9] | worse (training seeds) |

## empirical (param_uncertainty)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17108.5 | [17017.2, 17199.7] | over 200 demand seeds |  | 17223.5 | 0.987 | 4.1 | 19.7 |  |
| static_base_stock | 16601.1 | [16511.5, 16690.8] | over 200 demand seeds |  | 16752.3 | 0.983 | 4.0 | 25.6 |  |
| rf_v2 | 17035.6 | [16944.0, 17127.2] | over 200 demand seeds |  | 17144.7 | 0.988 | 3.8 | 19.3 |  |
| ppo | 16944.0 | [16921.7, 16966.3] | over 5 training seeds | 16923 to 16972 | 17104.4 | 0.982 | 5.2 | 19.4 |  |
| dqn | 16910.3 | [16835.1, 16985.6] | over 5 training seeds | 16837 to 16977 | 17050.2 | 0.985 | 4.4 | 22.4 |  |
| always_order_20 | 15809.3 | [15617.8, 16000.8] | over 200 demand seeds |  | 16049.1 | 0.974 | 6.6 | 32.3 |  |
| dp_fitted_model | 17167.0 | [17075.9, 17258.1] | over 200 demand seeds |  | 17280.3 | 0.988 | 4.1 | 19.2 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +507.3 | [474.3, 540.3] |  | better (demand seeds) |
| rf_v2 | +434.5 | [409.4, 459.6] |  | better (demand seeds) |
| dp_fitted_model | +565.8 | [527.2, 604.5] |  | better (demand seeds) |
| always_order_20 | -791.9 | [-920.0, -663.7] |  | worse (demand seeds) |
| ppo | +342.8 | [313.4, 372.2] | [320.5, 365.1] | better (training seeds) |
| dqn | +309.2 | [278.0, 340.4] | [233.9, 384.5] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -507.3 | [-540.3, -474.3] |  | worse (demand seeds) |
| rf_v2 | -72.8 | [-91.4, -54.3] |  | worse (demand seeds) |
| dp_fitted_model | +58.5 | [44.8, 72.2] |  | better (demand seeds) |
| always_order_20 | -1299.2 | [-1423.2, -1175.2] |  | worse (demand seeds) |
| ppo | -164.5 | [-183.8, -145.2] | [-186.8, -142.2] | worse (training seeds) |
| dqn | -198.2 | [-214.0, -182.3] | [-273.4, -122.9] | worse (training seeds) |

## empirical (world_scale=1.1)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 18622.0 | [18546.0, 18698.0] | over 200 demand seeds |  | 18903.8 | 0.972 | 9.0 | 14.9 |  |
| static_base_stock | 18059.1 | [17977.2, 18141.0] | over 200 demand seeds |  | 18399.9 | 0.966 | 8.3 | 21.0 |  |
| rf_v2 | 18561.4 | [18483.7, 18639.1] | over 200 demand seeds |  | 18836.5 | 0.973 | 8.9 | 14.7 |  |
| ppo | 18341.4 | [18284.0, 18398.8] | over 5 training seeds | 18294 to 18408 | 18709.6 | 0.963 | 11.0 | 14.7 |  |
| dqn | 18374.0 | [18211.1, 18536.8] | over 5 training seeds | 18204 to 18502 | 18714.9 | 0.966 | 9.9 | 16.6 |  |
| always_order_20 | 16851.3 | [16807.8, 16894.9] | over 200 demand seeds |  | 17798.0 | 0.905 | 23.4 | 9.5 |  |
| dp_fitted_model | 18663.2 | [18590.7, 18735.7] | over 200 demand seeds |  | 18958.8 | 0.971 | 10.0 | 13.8 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +562.9 | [523.7, 602.1] |  | better (demand seeds) |
| rf_v2 | +502.3 | [467.7, 537.0] |  | better (demand seeds) |
| dp_fitted_model | +604.1 | [557.0, 651.2] |  | better (demand seeds) |
| always_order_20 | -1207.8 | [-1302.7, -1112.8] |  | worse (demand seeds) |
| ppo | +282.3 | [241.7, 322.9] | [224.9, 339.7] | better (training seeds) |
| dqn | +314.9 | [277.1, 352.6] | [152.0, 477.7] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -562.9 | [-602.1, -523.7] |  | worse (demand seeds) |
| rf_v2 | -60.6 | [-80.8, -40.4] |  | worse (demand seeds) |
| dp_fitted_model | +41.2 | [22.0, 60.5] |  | better (demand seeds) |
| always_order_20 | -1770.7 | [-1867.0, -1674.3] |  | worse (demand seeds) |
| ppo | -280.6 | [-304.6, -256.6] | [-338.0, -223.2] | worse (training seeds) |
| dqn | -248.0 | [-269.6, -226.5] | [-410.9, -85.2] | worse (training seeds) |

## empirical (world_scale=1.2)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 19632.4 | [19568.8, 19696.0] | over 200 demand seeds |  | 20235.7 | 0.945 | 16.6 | 11.1 |  |
| static_base_stock | 19118.5 | [19043.5, 19193.5] | over 200 demand seeds |  | 19773.8 | 0.940 | 13.6 | 17.2 |  |
| rf_v2 | 19604.2 | [19536.3, 19672.2] | over 200 demand seeds |  | 20193.1 | 0.946 | 16.3 | 11.1 |  |
| ppo | 19185.9 | [19044.7, 19327.0] | over 5 training seeds | 19073 to 19341 | 19930.2 | 0.932 | 19.0 | 11.1 |  |
| dqn | 19257.3 | [18913.4, 19601.2] | over 5 training seeds | 18900 to 19526 | 19972.8 | 0.934 | 17.9 | 12.1 |  |
| always_order_20 | 16290.7 | [16243.3, 16338.1] | over 200 demand seeds |  | 18102.5 | 0.833 | 38.1 | 5.0 |  |
| dp_fitted_model | 19585.3 | [19525.9, 19644.7] | over 200 demand seeds |  | 20236.1 | 0.940 | 19.1 | 9.5 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +513.9 | [466.1, 561.7] |  | better (demand seeds) |
| rf_v2 | +485.7 | [443.1, 528.4] |  | better (demand seeds) |
| dp_fitted_model | +466.8 | [408.6, 525.0] |  | better (demand seeds) |
| always_order_20 | -2827.8 | [-2930.1, -2725.5] |  | worse (demand seeds) |
| ppo | +67.4 | [16.5, 118.2] | [-73.8, 208.5] | no significant difference (training seeds) |
| dqn | +138.8 | [89.8, 187.7] | [-205.1, 482.7] | no significant difference (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -513.9 | [-561.7, -466.1] |  | worse (demand seeds) |
| rf_v2 | -28.2 | [-51.2, -5.2] |  | worse (demand seeds) |
| dp_fitted_model | -47.1 | [-68.5, -25.7] |  | worse (demand seeds) |
| always_order_20 | -3341.8 | [-3438.0, -3245.5] |  | worse (demand seeds) |
| ppo | -446.6 | [-473.7, -419.4] | [-587.7, -305.4] | worse (training seeds) |
| dqn | -375.2 | [-400.9, -349.5] | [-719.1, -31.2] | worse (training seeds) |
