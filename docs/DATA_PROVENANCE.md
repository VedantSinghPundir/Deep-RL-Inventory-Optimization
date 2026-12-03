# Data Provenance

## Controlled synthetic demand

Synthetic paths are generated entirely in code using NumPy random generators and fixed seeds:

- stationary: Poisson mean 20;
- overdispersed: negative binomial with mean 20 and variance 60;
- seasonal shock: Poisson rate `20 + 6 sin(2πt/30)` plus one unannounced +12 shock lasting five days.

No external dataset is needed for the controlled study.

## Walmart M5 source

The historical study uses daily unit sales from the M5 Forecasting Accuracy competition. The canonical competition page is https://www.kaggle.com/competitions/m5-forecasting-accuracy.

The files actually used were obtained from a Nixtla GitHub mirror, not directly from Kaggle:

- archive: `m5.zip`;
- recorded size: 50,219,189 bytes;
- recorded SHA-256: `cc704ba15d6802f8262e6ec7d4c6041e4ad6366a94365e8c84f721e450eed774`;
- used files: `sales_train_evaluation.csv`, `calendar.csv`.

The mirror was not byte-compared with the Kaggle originals. That limitation is retained from the original dataset audit.

## Redistribution decision

Raw M5 data is excluded. Historical Kaggle competition terms limit use of competition data and do not provide sufficiently clear permission for redistribution in this academic source repository. The submission therefore contains only code, selection records, fitted statistical parameters, replay windows already embedded in the experiment parameter file, results, and trained artifacts.

To repeat preprocessing, obtain the data under the applicable terms and place:

```text
historical/data/raw/m5/sales_train_evaluation.csv
historical/data/raw/m5/calendar.csv
```

Then run `historical/scripts/emp_00_prepare.sh` from the `historical/` directory.

## Selection and split

`analysis/m5_select_series.py` applies a rule fixed before policy evaluation:

- at least 1,500 active days;
- training-window mean in [18, 22];
- training-window zero share below 2%;
- choose the qualifying series closest to mean 20.

Primary series: `FOODS_3_555 @ CA_1`. Backups are recorded in `data/empirical/selection.json`.

Each active series uses a chronological 60% train, 20% validation, 20% test split. Constant-mean and weekday-mean NB2 models are compared on validation log likelihood; parameters are refit on train+validation. The test segment is reserved for diagnostics and historical replay.

## Limitations

M5 does not provide stock-on-hand, replenishment, or stockout flags. Observed sales are treated as demand even though lost sales may be censored; fitted demand is therefore a lower bound. The primary test block also has a lower mean than the fitted period, and residuals show serial correlation not represented in the weekday-i.i.d. model.

## Citation

Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). “The M5 competition: Background, organization, and implementation.” *International Journal of Forecasting*, 38(4), 1325–1336. https://doi.org/10.1016/j.ijforecast.2021.07.007

Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). “M5 accuracy competition: Results, findings, and conclusions.” *International Journal of Forecasting*, 38(4), 1346–1364. https://doi.org/10.1016/j.ijforecast.2021.11.013

