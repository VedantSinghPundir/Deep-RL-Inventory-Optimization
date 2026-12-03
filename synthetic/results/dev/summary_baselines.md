# Evaluation summary

Sources: results/dev/overdispersed_baselines.csv, results/dev/seasonal_shock_baselines.csv, results/dev/stationary_baselines.csv

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 16871.7 | [16723.4, 17020.0] | over 100 demand seeds |  | 17032.7 | 0.982 | 4.7 | 22.4 | 0.00% |
| time_aware_base_stock | 16817.6 | [16670.8, 16964.4] | over 100 demand seeds |  | 16986.7 | 0.982 | 5.0 | 22.0 | 0.32% |
| static_base_stock | 16745.7 | [16594.6, 16896.9] | over 100 demand seeds |  | 16910.0 | 0.982 | 5.0 | 21.7 | 0.75% |
| rf_v2 | 16740.9 | [16592.5, 16889.3] | over 100 demand seeds |  | 16918.3 | 0.981 | 5.3 | 21.1 | 0.78% |
| rf_v1 | 16464.2 | [16341.6, 16586.9] | over 100 demand seeds |  | 16840.6 | 0.959 | 10.7 | 15.2 | 2.42% |
| always_order_20 | 15497.2 | [15190.5, 15803.8] | over 100 demand seeds |  | 15785.0 | 0.969 | 8.4 | 34.3 | 8.15% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +71.9 | [46.0, 97.8] |  | better (demand seeds) |
| rf_v1 | -281.5 | [-331.2, -231.7] |  | worse (demand seeds) |
| rf_v2 | -4.8 | [-10.3, 0.6] |  | no significant difference (demand seeds) |
| dp_optimal | +126.0 | [87.9, 164.1] |  | better (demand seeds) |
| always_order_20 | -1248.5 | [-1449.7, -1047.3] |  | worse (demand seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -71.9 | [-97.8, -46.0] |  | worse (demand seeds) |
| rf_v1 | -353.4 | [-403.3, -303.4] |  | worse (demand seeds) |
| rf_v2 | -76.7 | [-102.0, -51.5] |  | worse (demand seeds) |
| dp_optimal | +54.1 | [31.8, 76.3] |  | better (demand seeds) |
| always_order_20 | -1320.4 | [-1522.7, -1118.2] |  | worse (demand seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| dp_seasonal_ignoring_shock | 17582.2 | [17510.5, 17653.8] | over 100 demand seeds |  | 17855.7 | 0.971 | 8.3 | 12.0 |  |
| time_aware_base_stock | 17661.4 | [17582.9, 17739.8] | over 100 demand seeds |  | 17833.2 | 0.982 | 5.4 | 16.7 |  |
| static_base_stock | 17065.9 | [16970.9, 17160.8] | over 100 demand seeds |  | 17238.8 | 0.981 | 5.2 | 23.8 |  |
| rf_v2 | 17657.4 | [17582.2, 17732.6] | over 100 demand seeds |  | 17834.3 | 0.981 | 5.3 | 14.4 |  |
| rf_v1 | 16611.6 | [16528.1, 16695.1] | over 100 demand seeds |  | 17115.7 | 0.946 | 15.5 | 14.3 |  |
| always_order_20 | 15256.9 | [15145.6, 15368.1] | over 100 demand seeds |  | 15886.3 | 0.933 | 19.7 | 25.5 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +595.5 | [532.8, 658.2] |  | better (demand seeds) |
| rf_v1 | -454.3 | [-501.4, -407.1] |  | worse (demand seeds) |
| rf_v2 | +591.5 | [536.0, 647.1] |  | better (demand seeds) |
| dp_seasonal_ignoring_shock | +516.3 | [450.1, 582.5] |  | better (demand seeds) |
| always_order_20 | -1809.0 | [-1899.3, -1718.7] |  | worse (demand seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -595.5 | [-658.2, -532.8] |  | worse (demand seeds) |
| rf_v1 | -1049.8 | [-1131.7, -967.9] |  | worse (demand seeds) |
| rf_v2 | -4.0 | [-34.6, 26.6] |  | no significant difference (demand seeds) |
| dp_seasonal_ignoring_shock | -79.2 | [-100.7, -57.7] |  | worse (demand seeds) |
| always_order_20 | -2404.5 | [-2506.7, -2302.4] |  | worse (demand seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 17533.8 | [17453.8, 17613.7] | over 100 demand seeds |  | 17608.2 | 0.992 | 4.0 | 12.9 | 0.11% |
| time_aware_base_stock | 17499.5 | [17419.0, 17579.9] | over 100 demand seeds |  | 17570.0 | 0.992 | 3.7 | 13.1 | 0.31% |
| static_base_stock | 17459.2 | [17378.2, 17540.1] | over 100 demand seeds |  | 17535.6 | 0.992 | 4.1 | 12.5 | 0.54% |
| rf_v2 | 17455.6 | [17372.9, 17538.3] | over 100 demand seeds |  | 17526.5 | 0.992 | 3.7 | 12.8 | 0.56% |
| rf_v1 | 17452.4 | [17370.8, 17534.0] | over 100 demand seeds |  | 17522.1 | 0.992 | 3.7 | 13.0 | 0.58% |
| always_order_20 | 16721.4 | [16554.3, 16888.5] | over 100 demand seeds |  | 16867.1 | 0.984 | 7.8 | 20.3 | 4.74% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +40.3 | [29.3, 51.3] |  | better (demand seeds) |
| rf_v1 | -6.8 | [-12.1, -1.4] |  | worse (demand seeds) |
| rf_v2 | -3.6 | [-7.6, 0.4] |  | no significant difference (demand seeds) |
| dp_optimal | +74.6 | [57.3, 91.9] |  | better (demand seeds) |
| always_order_20 | -737.8 | [-856.2, -619.4] |  | worse (demand seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -40.3 | [-51.3, -29.3] |  | worse (demand seeds) |
| rf_v1 | -47.1 | [-58.3, -35.8] |  | worse (demand seeds) |
| rf_v2 | -43.9 | [-55.5, -32.3] |  | worse (demand seeds) |
| dp_optimal | +34.3 | [22.3, 46.3] |  | better (demand seeds) |
| always_order_20 | -778.1 | [-897.7, -658.4] |  | worse (demand seeds) |
