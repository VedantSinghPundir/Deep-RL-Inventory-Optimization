# Demand Model Analysis (M5 item-store series)

## 1. Estimator
`analysis/censored_mle.py`: Poisson / NB2 by (censored) maximum likelihood, log link, Hessian covariance. Recovery test on a synthetic fixture (not a finding about real data): true mean 20, size 8, 38% censored days -> naive 16.8, censored MLE 19.9.
**For M5 there are no stock data, so no day can be flagged censored; sales are used as demand and every fitted mean is a lower bound.** The only censoring-related sensitivity available is (a) dropping zero-sales days, and (b) the world-scale uplifts of the evaluation.

## 2. Protocol (`analysis/m5_fit_demand.py`)
Chronological split of each series' active period: 60% train / 20% validation / 20% test. Family chosen on the validation block by held-out log score: A = constant mean NB2, B = weekday means NB2. Final parameters refit on train+validation. Test block is used only for diagnostics and as historical replay windows. Episode day 0 is a Monday.

## 3. Results (all four pre-selected series)
| Series | Active days | Block means train/val/test | Model chosen | Weekday means (Mon..Sun) | NB size | Test mean actual vs fitted | Residual lag-1 autocorr |
|---|---|---|---|---|---|---|---|
| FOODS_3_555 @ CA_1 (primary) | 1941 | 20.1 / 20.6 / 18.3 | weekday | 18.2, 15.7, 16.1, 16.7, 20.4, 25.8, 28.4 | 18.3 | 18.3 vs 20.2 | 0.25 |
| FOODS_3_389 @ CA_3 | 1941 | 19.9 / 16.6 / 15.1 | weekday | 18.1, 17.0, 16.5, 16.7, 18.7, 22.4, 23.8 | 17.1 | 15.1 vs 19.1 | 0.33 |
| FOODS_3_714 @ TX_3 | 1941 | 21.1 / 24.4 / 18.7 | weekday | 19.8, 18.1, 18.9, 19.7, 23.1, 27.4, 26.4 | 6.4 | 18.7 vs 21.9 | 0.60 |
| FOODS_3_099 @ TX_2 | 1932 | 21.8 / 20.1 / 13.7 | constant | 21.4 (all days) | 9.1 | 13.7 vs 21.4 | 0.39 |

## 4. What the diagnostics say (limitations to put in the paper)
1. **Weekday effect is strong** (primary: Sunday 28.4 vs Tuesday 15.7); weekday model beats constant on validation in 3 of 4 series (primary: log score -1260 vs -1342).
2. **Level drift.** The test block mean is below the fitted mean in all four series (primary 18.3 vs 20.2; backup 3: 13.7 vs 21.4, with 27% zero-sales days in the test block, probably the item leaving the assortment or stock problems; this series was selected on training data only). A stationary fit is therefore optimistic about the level on the most recent data; the historical-replay evaluation measures exactly this.
3. **Serial correlation.** Residual lag-1 autocorrelation is 0.25-0.60, but the simulated model draws days independently given the weekday. Real demand is smoother than the simulation; this is a stated misspecification (it also makes the DP optimal only under the fitted i.i.d. model).
4. **Calibration.** Primary: PIT histogram over train+val is flat (143-176 per bin); on the test block it is skewed toward low quantiles (51..11), i.e. actual demand fell below the fitted distribution.
5. **Zero days** are rare in train+val for the primary (0.3%; dropping them changes the fitted overall mean 20.18 -> 20.25), so a zero-day filter barely matters for it. This does not show that stockouts did not occur; M5 cannot show it.
6. **Lower bound.** Because lost sales are invisible, true demand is >= the fitted demand.

## 5. Observed vs estimated vs simulated vs assumed
Observed: M5 daily sales. Estimated: weekday means and NB size (train+val). Simulated: all evaluation paths in the "nominal" and sensitivity runs. Assumed: i.i.d. NB given weekday, sales = demand, stationarity over the 90-day episode.
