# Evaluation summary

Sources: results/final/overdispersed.csv, results/final/seasonal_shock.csv, results/final/stationary.csv

## overdispersed (nominal)

Exact DP optimum (expected reward over the true demand law): 16872.3. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 16754.7 | [16660.0, 16849.5] | over 200 demand seeds |  | 16895.5 | 0.984 | 4.1 | 22.9 | 0.70% |
| time_aware_base_stock | 16708.5 | [16614.2, 16802.7] | over 200 demand seeds |  | 16856.3 | 0.984 | 4.4 | 22.4 | 0.97% |
| static_base_stock | 16627.5 | [16530.1, 16724.8] | over 200 demand seeds |  | 16772.2 | 0.984 | 4.2 | 22.1 | 1.45% |
| rf_v2 | 16627.9 | [16531.5, 16724.2] | over 200 demand seeds |  | 16784.1 | 0.983 | 4.6 | 21.5 | 1.45% |
| rf_v1 | 16401.6 | [16321.9, 16481.4] | over 200 demand seeds |  | 16742.1 | 0.962 | 9.7 | 15.5 | 2.79% |
| ppo | 16553.4 | [16522.4, 16584.4] | over 5 training seeds | 16510 to 16570 | 16729.3 | 0.981 | 5.0 | 23.4 | 1.89% |
| dqn | 16585.5 | [16560.3, 16610.7] | over 5 training seeds | 16562 to 16617 | 16729.8 | 0.984 | 4.1 | 25.7 | 1.70% |
| always_order_20 | 15373.0 | [15144.6, 15601.4] | over 200 demand seeds |  | 15599.0 | 0.975 | 6.7 | 36.5 | 8.89% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +81.0 | [65.9, 96.1] |  | better (demand seeds) |
| rf_v1 | -225.8 | [-260.0, -191.6] |  | worse (demand seeds) |
| rf_v2 | +0.4 | [-3.3, 4.0] |  | no significant difference (demand seeds) |
| dp_optimal | +127.3 | [104.2, 150.3] |  | better (demand seeds) |
| always_order_20 | -1254.5 | [-1409.8, -1099.2] |  | worse (demand seeds) |
| ppo | -74.1 | [-91.7, -56.5] | [-105.1, -43.1] | worse (training seeds) |
| dqn | -42.0 | [-62.5, -21.5] | [-67.2, -16.8] | worse (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -81.0 | [-96.1, -65.9] |  | worse (demand seeds) |
| rf_v1 | -306.9 | [-340.2, -273.5] |  | worse (demand seeds) |
| rf_v2 | -80.6 | [-95.5, -65.7] |  | worse (demand seeds) |
| dp_optimal | +46.2 | [30.6, 61.9] |  | better (demand seeds) |
| always_order_20 | -1335.5 | [-1492.6, -1178.4] |  | worse (demand seeds) |
| ppo | -155.1 | [-169.9, -140.3] | [-186.1, -124.1] | worse (training seeds) |
| dqn | -123.0 | [-137.7, -108.4] | [-148.2, -97.8] | worse (training seeds) |

## seasonal_shock (nominal)

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP |
|---|---|---|---|---|---|---|---|---|---|
| dp_seasonal_ignoring_shock | 17578.9 | [17524.5, 17633.2] | over 200 demand seeds |  | 17842.2 | 0.972 | 7.8 | 12.0 |  |
| time_aware_base_stock | 17631.5 | [17572.9, 17690.2] | over 200 demand seeds |  | 17801.0 | 0.982 | 5.3 | 16.8 |  |
| static_base_stock | 17044.8 | [16974.1, 17115.5] | over 200 demand seeds |  | 17211.6 | 0.982 | 5.2 | 23.8 |  |
| rf_v2 | 17632.5 | [17572.8, 17692.1] | over 200 demand seeds |  | 17804.6 | 0.982 | 5.1 | 14.5 |  |
| rf_v1 | 16607.0 | [16542.9, 16671.2] | over 200 demand seeds |  | 17100.4 | 0.947 | 15.1 | 14.3 |  |
| ppo | 17588.2 | [17578.5, 17597.9] | over 5 training seeds | 17579 to 17598 | 17771.9 | 0.980 | 5.5 | 16.8 |  |
| dqn | 17585.5 | [17560.0, 17611.0] | over 5 training seeds | 17558 to 17602 | 17757.4 | 0.982 | 5.1 | 17.7 |  |
| always_order_20 | 15322.5 | [15236.8, 15408.3] | over 200 demand seeds |  | 15922.9 | 0.936 | 19.2 | 25.9 |  |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +586.7 | [547.0, 626.4] |  | better (demand seeds) |
| rf_v1 | -437.8 | [-470.4, -405.1] |  | worse (demand seeds) |
| rf_v2 | +587.7 | [548.7, 626.6] |  | better (demand seeds) |
| dp_seasonal_ignoring_shock | +534.0 | [488.3, 579.8] |  | better (demand seeds) |
| always_order_20 | -1722.3 | [-1795.0, -1649.5] |  | worse (demand seeds) |
| ppo | +543.4 | [502.7, 584.1] | [533.7, 553.1] | better (training seeds) |
| dqn | +540.7 | [499.9, 581.5] | [515.2, 566.2] | better (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -586.7 | [-626.4, -547.0] |  | worse (demand seeds) |
| rf_v1 | -1024.5 | [-1077.5, -971.4] |  | worse (demand seeds) |
| rf_v2 | +1.0 | [-17.1, 19.0] |  | no significant difference (demand seeds) |
| dp_seasonal_ignoring_shock | -52.7 | [-68.0, -37.3] |  | worse (demand seeds) |
| always_order_20 | -2309.0 | [-2385.4, -2232.6] |  | worse (demand seeds) |
| ppo | -43.3 | [-58.2, -28.4] | [-53.0, -33.6] | worse (training seeds) |
| dqn | -46.0 | [-60.9, -31.2] | [-71.5, -20.5] | worse (training seeds) |

## stationary (nominal)

Exact DP optimum (expected reward over the true demand law): 17553.6. Sample means differ from it by sampling noise.

| policy | mean reward | 95% CI | CI basis | range across train seeds | profit | fill rate | stockout days | avg inventory | gap to DP optimum |
|---|---|---|---|---|---|---|---|---|---|
| dp_optimal | 17481.7 | [17422.5, 17540.9] | over 200 demand seeds |  | 17556.3 | 0.992 | 3.9 | 13.1 | 0.41% |
| time_aware_base_stock | 17448.4 | [17388.8, 17508.1] | over 200 demand seeds |  | 17519.2 | 0.992 | 3.7 | 13.3 | 0.60% |
| static_base_stock | 17403.3 | [17343.0, 17463.7] | over 200 demand seeds |  | 17481.4 | 0.991 | 4.1 | 12.7 | 0.86% |
| rf_v2 | 17397.3 | [17336.4, 17458.2] | over 200 demand seeds |  | 17470.0 | 0.992 | 3.8 | 13.0 | 0.89% |
| rf_v1 | 17392.1 | [17331.2, 17452.9] | over 200 demand seeds |  | 17464.4 | 0.992 | 3.8 | 13.2 | 0.92% |
| ppo | 17344.9 | [17334.1, 17355.7] | over 5 training seeds | 17334 to 17355 | 17455.5 | 0.988 | 5.4 | 12.9 | 1.19% |
| dqn | 17302.9 | [17273.5, 17332.4] | over 5 training seeds | 17271 to 17334 | 17406.9 | 0.988 | 5.0 | 14.7 | 1.43% |
| always_order_20 | 16638.7 | [16501.8, 16775.6] | over 200 demand seeds |  | 16776.3 | 0.985 | 7.4 | 21.0 | 5.21% |

### Paired difference against static_base_stock

| policy | mean reward minus static_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| time_aware_base_stock | +45.1 | [38.0, 52.2] |  | better (demand seeds) |
| rf_v1 | -11.3 | [-14.8, -7.7] |  | worse (demand seeds) |
| rf_v2 | -6.0 | [-8.6, -3.5] |  | worse (demand seeds) |
| dp_optimal | +78.3 | [65.9, 90.8] |  | better (demand seeds) |
| always_order_20 | -764.6 | [-858.8, -670.5] |  | worse (demand seeds) |
| ppo | -58.4 | [-69.0, -47.9] | [-69.2, -47.6] | worse (training seeds) |
| dqn | -100.4 | [-114.7, -86.1] | [-129.9, -70.9] | worse (training seeds) |

### Paired difference against time_aware_base_stock

| policy | mean reward minus time_aware_base_stock | CI (demand seeds) | CI (training seeds) | conclusion |
|---|---|---|---|---|
| static_base_stock | -45.1 | [-52.2, -38.0] |  | worse (demand seeds) |
| rf_v1 | -56.4 | [-64.1, -48.6] |  | worse (demand seeds) |
| rf_v2 | -51.1 | [-58.6, -43.6] |  | worse (demand seeds) |
| dp_optimal | +33.3 | [24.8, 41.7] |  | better (demand seeds) |
| always_order_20 | -809.7 | [-903.9, -715.6] |  | worse (demand seeds) |
| ppo | -103.5 | [-112.4, -94.6] | [-114.3, -92.7] | worse (training seeds) |
| dqn | -145.5 | [-157.0, -134.0] | [-175.0, -116.0] | worse (training seeds) |
