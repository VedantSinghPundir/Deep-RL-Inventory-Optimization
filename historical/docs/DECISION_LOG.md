# Decision Log

| # | Date | Decision | Reason |
|---|---|---|---|
| 1 | 2026-12-02 | Work on branch `extension/empirical-demand` in a separate git repo copy; original untouched | Brief: preserve repo, results, models, `v1-frozen` |
| 2 | 2026-12-02 | Ran 30 existing tests on the copy before any change: all pass | Baseline sanity |
| 3 | 2026-12-02 | Rejected M5 and sales-only data | Brief |
| 4 | 2026-12-02 | Did not circumvent network blocks (HF, PwC, Zenodo, Kaggle: 403) | Respect the allow-list; reported to user |
| 5 | 2026-12-02 | Treated PwC/Bibitor as unverified/likely simulated | Cannot verify on PwC page; third party says fictional |
| 6 | 2026-12-02 | Used FRN-50K only as a candidate; profiled a 200-series third-party extract and labelled it non-representative | Only real, censoring-annotated candidate reachable |
| 7 | 2026-12-02 | Read FRN flag as 1 = out of stock | Verified from sample rows and upstream code; paper's Eq. 1 appears reversed |
| 8 | 2026-12-02 | Did not fit count models to FRN sales | Values are normalized non-integers (13% integer, var/mean 0.28); rescaling forbidden |
| 9 | 2026-12-02 | Wrote censored Poisson/NB MLE and tested only on synthetic fixture | Ready for valid data; fixture not reported as a finding |
| 10 | 2026-12-02 | Excluded Conrad (1976); marked other references unverified where applicable | No fabricated citations |
| 11 | 2026-12-02 | Recommended NO-GO / conditional GO and stopped before touching the environment or training | Brief's stop rule |

## Known gaps
Full-text of refs 1, 2, 4 unread; refs 9-10 details unverified; full FRN-50K and HF card unread; no dataset with raw units + balances found.

## Later decisions (2026-12-02)
| # | Decision | Reason |
|---|---|---|
| 12 | Inspected Mendeley retail files locally; not used | Demand per store-SKU far below 20/day; aggregation hides censoring (median 376 store-SKUs at zero stock per day in the checked category) |
| 13 | Switched to M5 item-store series, deviating from the brief's "no sales-only data" | No other dataset gave raw-unit single-product demand near 20/day; owner approved; professor unreachable |
| 14 | Downloaded M5 from the Nixtla GitHub mirror (SHA-256 cc704ba1...) | Kaggle competition download not possible for the owner; not compared with Kaggle originals |
| 15 | Selected series by a fixed rule on training-window level and zero-share only | Never by policy or RL results; 7 candidates, primary FOODS_3_555 @ CA_1 |
| 16 | Treat sales as demand; no censoring correction possible; fitted demand is a lower bound | M5 has no stock data; sensitivity at +10%/+20% world demand instead |
| 17 | Weekday-mean NB2 demand model chosen on validation | Beats constant mean on validation for 3 of 4 series |
| 18 | Cyclic observation features use period 7 for the empirical scenario only | Real weekly pattern; same 12-dim observation; original scenarios unchanged (tests) |
| 19 | Time-aware baseline uses fitted (estimated) rates, not an oracle | Fair comparison; baselines not weakened |
| 20 | Fresh final-test seed range 24000-24199 for the empirical scenario | Disjoint from every existing range |
