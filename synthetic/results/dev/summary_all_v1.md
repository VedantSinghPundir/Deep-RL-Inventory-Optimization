# Evaluation summary

Sources: results/dev/overdispersed_all.csv, results/dev/seasonal_shock_all.csv, results/dev/seasonal_shock_all.csv, results/dev/seasonal_shock_baselines.csv, results/dev/seasonal_shock_shock24.csv, results/dev/seasonal_shock_shock6.csv, results/dev/seasonal_shock_start8.csv, results/dev/seasonal_shock_start8.csv, results/dev/seasonal_shock_start80.csv, results/dev/seasonal_shock_start80.csv, results/dev/stationary_all.csv, results/dev/summary_all.csv

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 16871.7 | [16724.9, 17018.5] | over 100 demand seeds |  | 17032.7 | 0.982 | 4.7 | 22.4 | 0.00% |
| time_aware_base_stock | 16817.6 | [16672.3, 16962.9] | over 100 demand seeds |  | 16986.7 | 0.982 | 5.0 | 22.0 | 0.32% |
| static_base_stock | 16745.7 | [16596.1, 16895.3] | over 100 demand seeds |  | 16910.0 | 0.982 | 5.0 | 21.7 | 0.75% |
| rf_v2 | 16740.9 | [16594.0, 16887.8] | over 100 demand seeds |  | 16918.3 | 0.981 | 5.3 | 21.1 | 0.78% |
| rf_v1 | 16464.2 | [16342.8, 16585.7] | over 100 demand seeds |  | 16840.6 | 0.959 | 10.7 | 15.2 | 2.42% |
| ppo | 16675.2 | [16640.3, 16710.0] | over 5 training seeds | 16626 to 16695 | 16871.9 | 0.978 | 5.6 | 22.9 | 1.17% |
| dqn | 16712.3 | [16688.2, 16736.3] | over 5 training seeds | 16691 to 16738 | 16873.4 | 0.982 | 4.6 | 25.1 | 0.95% |
| always_order_20 | 15497.2 | [15193.6, 15800.8] | over 100 demand seeds |  | 15785.0 | 0.969 | 8.4 | 34.3 | 8.15% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +71.9 | [46.3, 97.6] |  | better (demand seeds) |
| rf_v1 | -281.5 | [-330.7, -232.2] |  | worse (demand seeds) |
| rf_v2 | -4.8 | [-10.2, 0.6] |  | no significant difference (demand seeds) |
| dp_optimal | +126.0 | [88.3, 163.7] |  | better (demand seeds) |
| always_order_20 | -1248.5 | [-1447.7, -1049.3] |  | worse (demand seeds) |
| ppo | -70.5 | [-99.4, -41.7] | [-105.4, -35.7] | worse (training seeds) |
| dqn | -33.4 | [-69.3, 2.5] | [-57.5, -9.4] | worse (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -71.9 | [-97.6, -46.3] |  | worse (demand seeds) |
| rf_v1 | -353.4 | [-402.8, -303.9] |  | worse (demand seeds) |
| rf_v2 | -76.7 | [-101.7, -51.8] |  | worse (demand seeds) |
| dp_optimal | +54.1 | [32.0, 76.1] |  | better (demand seeds) |
| always_order_20 | -1320.4 | [-1520.6, -1120.2] |  | worse (demand seeds) |
| ppo | -142.5 | [-164.0, -120.9] | [-177.4, -107.6] | worse (training seeds) |
| dqn | -105.3 | [-128.0, -82.6] | [-129.4, -81.3] | worse (training seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| dp_seasonal_ignoring_shock | 17582.2 | [17541.4, 17622.9] | over 100 demand seeds |  | 17855.7 | 0.971 | 8.3 | 12.0 |  |
| time_aware_base_stock | 17661.4 | [17616.8, 17706.0] | over 100 demand seeds |  | 17833.2 | 0.982 | 5.4 | 16.7 |  |
| static_base_stock | 17065.9 | [17011.8, 17119.9] | over 100 demand seeds |  | 17238.8 | 0.981 | 5.2 | 23.8 |  |
| rf_v2 | 17657.4 | [17614.6, 17700.2] | over 100 demand seeds |  | 17834.3 | 0.981 | 5.3 | 14.4 |  |
| rf_v1 | 16611.6 | [16564.1, 16659.1] | over 100 demand seeds |  | 17115.7 | 0.946 | 15.5 | 14.3 |  |
| ppo | 17660.3 | [17654.9, 17665.8] | over 5 training seeds | 17656 to 17668 | 17831.4 | 0.982 | 5.4 | 16.7 |  |
| dqn | 17626.8 | [17597.6, 17656.0] | over 5 training seeds | 17595 to 17656 | 17799.0 | 0.982 | 5.3 | 17.5 |  |
| always_order_20 | 15256.9 | [15193.6, 15320.2] | over 100 demand seeds |  | 15886.3 | 0.933 | 19.7 | 25.5 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +595.5 | [533.4, 657.6] |  | better (demand seeds) |
| rf_v1 | -454.3 | [-500.9, -407.6] |  | worse (demand seeds) |
| rf_v2 | +591.5 | [536.6, 646.5] |  | better (demand seeds) |
| dp_seasonal_ignoring_shock | +516.3 | [450.7, 581.9] |  | better (demand seeds) |
| always_order_20 | -1809.0 | [-1898.4, -1719.6] |  | worse (demand seeds) |
| ppo | +594.5 | [534.3, 654.6] | [589.0, 599.9] | better (training seeds) |
| dqn | +561.0 | [501.3, 620.6] | [531.7, 590.2] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -595.5 | [-657.6, -533.4] |  | worse (demand seeds) |
| rf_v1 | -1049.8 | [-1130.9, -968.7] |  | worse (demand seeds) |
| rf_v2 | -4.0 | [-34.3, 26.3] |  | no significant difference (demand seeds) |
| dp_seasonal_ignoring_shock | -79.2 | [-100.5, -57.9] |  | worse (demand seeds) |
| always_order_20 | -2404.5 | [-2505.6, -2303.4] |  | worse (demand seeds) |
| ppo | -1.0 | [-25.9, 23.8] | [-6.5, 4.4] | no significant difference (training seeds) |
| dqn | -34.6 | [-58.7, -10.5] | [-63.8, -5.3] | worse (training seeds) |

## seasonal_shock (shock_size=12,start=8)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17667.0 | [17612.8, 17721.3] | over 100 demand seeds |  | 17836.4 | 0.982 | 5.2 | 16.7 |  |
| static_base_stock | 16762.1 | [16707.4, 16816.8] | over 100 demand seeds |  | 17027.0 | 0.972 | 6.7 | 24.4 |  |
| rf_v2 | 17561.5 | [17508.0, 17614.9] | over 100 demand seeds |  | 17770.7 | 0.978 | 5.8 | 14.4 |  |
| ppo | 17582.1 | [17556.5, 17607.7] | over 5 training seeds | 17560 to 17605 | 17779.9 | 0.979 | 5.7 | 16.6 |  |
| dqn | 17559.4 | [17459.8, 17658.9] | over 5 training seeds | 17447 to 17656 | 17755.1 | 0.979 | 5.7 | 17.4 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +904.9 | [866.6, 943.2] |  | better (demand seeds) |
| rf_v2 | +799.4 | [776.9, 821.8] |  | better (demand seeds) |
| ppo | +820.0 | [781.8, 858.1] | [794.4, 845.6] | better (training seeds) |
| dqn | +797.2 | [758.5, 835.9] | [697.7, 896.8] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -904.9 | [-943.2, -866.6] |  | worse (demand seeds) |
| rf_v2 | -105.6 | [-131.2, -79.9] |  | worse (demand seeds) |
| ppo | -85.0 | [-104.7, -65.2] | [-110.5, -59.4] | worse (training seeds) |
| dqn | -107.7 | [-127.0, -88.4] | [-207.3, -8.1] | worse (training seeds) |

## seasonal_shock (shock_size=12,start=80)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17365.2 | [17305.9, 17424.5] | over 100 demand seeds |  | 17628.5 | 0.972 | 6.6 | 17.3 |  |
| static_base_stock | 17360.0 | [17304.5, 17415.4] | over 100 demand seeds |  | 17445.3 | 0.991 | 3.6 | 23.2 |  |
| rf_v2 | 17579.9 | [17524.4, 17635.4] | over 100 demand seeds |  | 17788.3 | 0.978 | 6.1 | 14.4 |  |
| ppo | 17458.7 | [17392.6, 17524.8] | over 5 training seeds | 17379 to 17518 | 17672.7 | 0.977 | 5.9 | 17.1 |  |
| dqn | 17389.6 | [17266.8, 17512.4] | over 5 training seeds | 17234 to 17497 | 17637.1 | 0.973 | 6.7 | 17.6 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +5.2 | [-45.8, 56.3] |  | no significant difference (demand seeds) |
| rf_v2 | +220.0 | [184.7, 255.3] |  | better (demand seeds) |
| ppo | +98.7 | [61.0, 136.5] | [32.7, 164.8] | better (training seeds) |
| dqn | +29.6 | [-18.6, 77.9] | [-93.2, 152.4] | no significant difference (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -5.2 | [-56.3, 45.8] |  | no significant difference (demand seeds) |
| rf_v2 | +214.7 | [188.9, 240.6] |  | better (demand seeds) |
| ppo | +93.5 | [68.8, 118.2] | [27.4, 159.6] | better (training seeds) |
| dqn | +24.4 | [5.5, 43.3] | [-98.4, 147.2] | no significant difference (training seeds) |

## seasonal_shock (shock_size=24)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17408.4 | [17329.7, 17487.1] | over 100 demand seeds |  | 17866.5 | 0.952 | 7.2 | 16.6 |  |
| static_base_stock | 16926.3 | [16817.7, 17034.8] | over 100 demand seeds |  | 17351.4 | 0.956 | 7.4 | 23.5 |  |
| rf_v2 | 17583.1 | [17509.5, 17656.7] | over 100 demand seeds |  | 17990.6 | 0.958 | 7.3 | 14.1 |  |
| ppo | 17584.5 | [17563.1, 17605.8] | over 5 training seeds | 17568 to 17610 | 17984.4 | 0.958 | 7.3 | 16.5 |  |
| dqn | 17453.0 | [17402.8, 17503.3] | over 5 training seeds | 17417 to 17521 | 17895.4 | 0.954 | 8.0 | 16.7 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +482.2 | [400.9, 563.5] |  | better (demand seeds) |
| rf_v2 | +656.8 | [586.7, 726.9] |  | better (demand seeds) |
| ppo | +658.2 | [587.3, 729.1] | [636.9, 679.6] | better (training seeds) |
| dqn | +526.8 | [448.6, 605.0] | [476.5, 577.0] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -482.2 | [-563.5, -400.9] |  | worse (demand seeds) |
| rf_v2 | +174.7 | [143.9, 205.5] |  | better (demand seeds) |
| ppo | +176.1 | [146.5, 205.7] | [154.7, 197.4] | better (training seeds) |
| dqn | +44.6 | [17.8, 71.4] | [-5.6, 94.9] | no significant difference (training seeds) |

## seasonal_shock (shock_size=6)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| time_aware_base_stock | 17661.9 | [17584.7, 17739.0] | over 100 demand seeds |  | 17734.6 | 0.992 | 3.4 | 17.0 |  |
| static_base_stock | 16974.3 | [16892.5, 17056.1] | over 100 demand seeds |  | 17076.9 | 0.989 | 3.9 | 24.3 |  |
| rf_v2 | 17622.6 | [17549.5, 17695.8] | over 100 demand seeds |  | 17715.9 | 0.990 | 4.1 | 14.5 |  |
| ppo | 17586.5 | [17574.8, 17598.1] | over 5 training seeds | 17571 to 17594 | 17684.2 | 0.989 | 4.0 | 16.9 |  |
| dqn | 17555.7 | [17518.3, 17593.2] | over 5 training seeds | 17513 to 17585 | 17653.4 | 0.989 | 4.1 | 17.8 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +687.6 | [642.6, 732.5] |  | better (demand seeds) |
| rf_v2 | +648.3 | [617.1, 679.6] |  | better (demand seeds) |
| ppo | +612.1 | [571.4, 652.9] | [600.5, 623.8] | better (training seeds) |
| dqn | +581.4 | [540.8, 622.1] | [544.0, 618.8] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -687.6 | [-732.5, -642.6] |  | worse (demand seeds) |
| rf_v2 | -39.2 | [-64.0, -14.4] |  | worse (demand seeds) |
| ppo | -75.4 | [-92.6, -58.2] | [-87.1, -63.8] | worse (training seeds) |
| dqn | -106.1 | [-123.5, -88.8] | [-143.6, -68.7] | worse (training seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 17533.8 | [17453.8, 17613.7] | over 100 demand seeds |  | 17608.2 | 0.992 | 4.0 | 12.9 | 0.11% |
| time_aware_base_stock | 17499.5 | [17419.0, 17579.9] | over 100 demand seeds |  | 17570.0 | 0.992 | 3.7 | 13.1 | 0.31% |
| static_base_stock | 17459.2 | [17378.2, 17540.1] | over 100 demand seeds |  | 17535.6 | 0.992 | 4.1 | 12.5 | 0.54% |
| rf_v2 | 17455.6 | [17372.9, 17538.3] | over 100 demand seeds |  | 17526.5 | 0.992 | 3.7 | 12.8 | 0.56% |
| rf_v1 | 17452.4 | [17370.8, 17534.0] | over 100 demand seeds |  | 17522.1 | 0.992 | 3.7 | 13.0 | 0.58% |
| ppo | 17401.8 | [17387.4, 17416.3] | over 5 training seeds | 17382 to 17411 | 17511.6 | 0.988 | 5.5 | 12.7 | 0.86% |
| dqn | 17366.8 | [17337.0, 17396.7] | over 5 training seeds | 17343 to 17406 | 17467.9 | 0.989 | 4.9 | 14.5 | 1.06% |
| always_order_20 | 16721.4 | [16554.3, 16888.5] | over 100 demand seeds |  | 16867.1 | 0.984 | 7.8 | 20.3 | 4.74% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +40.3 | [29.3, 51.3] |  | better (demand seeds) |
| rf_v1 | -6.8 | [-12.1, -1.4] |  | worse (demand seeds) |
| rf_v2 | -3.6 | [-7.6, 0.4] |  | no significant difference (demand seeds) |
| dp_optimal | +74.6 | [57.3, 91.9] |  | better (demand seeds) |
| always_order_20 | -737.8 | [-856.2, -619.4] |  | worse (demand seeds) |
| ppo | -57.3 | [-72.3, -42.4] | [-71.8, -42.9] | worse (training seeds) |
| dqn | -92.4 | [-112.5, -72.2] | [-122.2, -62.5] | worse (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -40.3 | [-51.3, -29.3] |  | worse (demand seeds) |
| rf_v1 | -47.1 | [-58.3, -35.8] |  | worse (demand seeds) |
| rf_v2 | -43.9 | [-55.5, -32.3] |  | worse (demand seeds) |
| dp_optimal | +34.3 | [22.3, 46.3] |  | better (demand seeds) |
| always_order_20 | -778.1 | [-897.7, -658.4] |  | worse (demand seeds) |
| ppo | -97.6 | [-110.4, -84.9] | [-112.1, -83.2] | worse (training seeds) |
| dqn | -132.7 | [-148.9, -116.4] | [-162.5, -102.8] | worse (training seeds) |
