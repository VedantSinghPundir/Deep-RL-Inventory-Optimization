# Dataset Audit

**Selection principle:** candidates were judged only on data structure and provenance, never on whether RL beats baselines. No policy was evaluated on any real data in this phase.

**Access constraint (blocker):** this session's network allow-list refused huggingface.co, www.pwc.com, zenodo.org, arxiv.org (via curl), kaggle.com, mendeley and UCI (HTTP 403 on CONNECT; same on the user's device shell). I did not circumvent this. Only what could be read via page-fetch (metadata, HF datasets-server first-rows JSON) and what was inside a third-party GitHub repo is used below. **No full dataset was downloaded.**

## Requirements from the brief
product/location IDs; daily (or finer) sales; dates; inventory or availability; replenishments; stockout indicators; raw units so demand is not rescaled; verified provenance and license. Reject M5 / sales-only / synthetic.

## Candidate results

| Candidate | Real? | Sales | Inventory balance | Replenishment | Stockout signal | Units | Verdict |
|---|---|---|---|---|---|---|---|
| **FreshRetailNet-50K** (Dingdong, HF) | Yes: real operational data, published with a paper | daily + hourly, **normalized, non-integer** | No | No | Yes: hourly out-of-stock flags (1 = out of stock, per sample rows; the paper's Eq. 1 reads reversed) | **Unknown, normalized** | Best available real candidate; **fails unit/scale requirement**; balance cannot be reconstructed |
| **Rohlik Sales Forecasting** (Kaggle / HF THULab/rohlik_sales) | Operational e-grocer data, provenance only partly established | sales (units not stated) | No | No | `availability` field, definition not stated | Not stated | Cannot assess; no balances or replenishments |
| **PwC "Inventory Analysis Case Study" (Bibitor)** | **Unverified; a third party describes it as fictional/simulated**; PwC page not verifiable here | sales + purchases | Only year-start/year-end snapshots | Purchases yes | None | Units | Cannot reconstruct daily balances from two snapshots; provenance fails |
| M5 (Walmart) | real | sales only | No | No | No | units | **Rejected by brief** |
| Other sales-only retail sets | - | - | - | - | - | - | Rejected |

## FRN-50K details (the only real, censoring-annotated candidate)
- Third-party repo with a pinned HF revision (08c1fab7...) lists train.parquet 106,436,287 bytes and eval.parquet 8,440,124 bytes with SHA-256 values; I could not re-verify them myself (blocked).
- Upstream code (Dingdong-Inc) uses `hours_stock_status==1` for out-of-stock and `stock_hour6_22_cnt==0` for uncensored days; each series is 90 days (3x30) + eval.
- **Pilot profile on a 200-series, 19,400-row extract** (`analysis/profile_frn_extract.py`, output in `analysis/profile_frn_extract.out.json`; the extract is a deterministic stratified illustration by its own manifest, **not representative**):
  - 97 days per series; mean sales 1.14, median 0.70, max 33.5 (the environment's demand mean is 20).
  - Only 13.0% of values are integers; per-series minimum increments sit on 0.01/0.02/0.1 lattices, i.e. **normalized, not counts**.
  - 40.2% of series-days have at least one stockout hour; 18.6% have 8 or more.
  - Median per-series variance/mean ratio is 0.28: counts from a Poisson or NegBin process would have ratio >= 1, so these values are not raw counts.
  - Mean sales on stockout days (1.09) vs fully-available days (1.18): the censoring signal is mild at day level because stockout hours are partial-day.

## Compatibility conclusion
With the brief's "no rescaling" rule, **FRN-50K is incompatible with the existing environment as it stands**: (1) values are normalized non-integers on an unknown unit scale far from the environment's mean of ~20; (2) there are no inventory balances or replenishments, so inventory cannot be reconstructed or validated; (3) censoring is partial-day (stockout hours), so no day-level "D >= sales" threshold is known exactly. This is a finding, not a failure to try.

## Not yet checked (requires access)
Full FRN-50K files and HF card (does it state sales units?), PwC original page and license, Rohlik availability definition, Kaggle store-level inventory sets, and any retailer dataset with raw unit counts plus stock-on-hand.

## What I need from you
Either (a) allow huggingface.co (+ CDN hosts), www.pwc.com, zenodo.org, kaggle.com in Settings > Capabilities, or (b) download the files and place them in the connected folder.


---
## Update 2026-12-02 (later): two more datasets inspected from files, and the M5 decision

### Mendeley "Retail Transactions and Stocks Data" (files inspected locally: retail_sales_ml_apl.csv, retail_inventory_ml_apl.csv)
Single-author Mendeley entry (J. Smith, 2026-04-27, CC BY 4.0); retailer unnamed, product names look anonymized, **provenance unverified**.
- Sales: 125,751 transaction lines, 2025-06-01 to 2026-04-24 (326 days), 40 stores, 2,326 SKUs; `Qty Sold` all integers; 6.0% are returns (negative quantities).
- Inventory: 284,755 rows as (Start Date, End Date, Qty on hand) intervals; intervals never overlap per store-SKU, 97% contiguous; open intervals end 9999-12-31. 4.9% of rows have zero stock, 0.5% negative stock. No explicit replenishment field.
- **Demand scale is the blocker.** Almost every sales line is 1 unit. Busiest store-SKU: 57 units in 326 days. Pooled across stores the busiest SKU averages 3.7 units/day (only 22 SKUs >= 1/day, none >= 5). Reaching ~20 units/day needs aggregation across SKUs.
- **Aggregation breaks censoring.** In category "Femme Footwear Court Casual" a median of 376 store-SKUs are at zero stock on any day (>= 1 on every day), yet category stock is large. Aggregate stock cannot identify lost demand (a stockout of one SKU is hidden by stock of another), so category-level demand is a lower bound and the aggregate is not a single physical product. **Verdict: not used.**

### M5 (Walmart) - decision
The brief excluded sales-only data. With the professor unreachable and no dataset with raw-unit single-product demand near 20/day plus stock records found, the owner decided to use M5 item-store series and state the limitation. This is a deviation from the brief's rule and is recorded as such.
- Source actually used: the Nixtla GitHub mirror (m5.zip, 50,219,189 bytes, SHA-256 cc704ba15d6802f8262e6ec7d4c6041e4ad6366a94365e8c84f721e450eed774); Kaggle download was not possible for the user. Files used: sales_train_evaluation.csv, calendar.csv. Not compared against the Kaggle originals.
- 30,490 item-store series, integer daily units, 1,941 days (2011-01-29 to 2016-05-22). Median series sells 0.6 units/day; 28,010 series have >= 730 active days; 132 average 15-25 units/day (mostly FOODS).
- **No inventory or stockout data: sales are treated as demand, so fitted demand is a lower bound.** Scale is matched by selecting series, not by rescaling.
- Selection rule (fixed before any policy was run; uses train-window level and zero-share only): `analysis/m5_select_series.py`. 7 candidates met it (train mean in [18,22], train zero-share < 2%, >= 1500 active days). Primary: FOODS_3_555 @ CA_1 (train mean 20.05). Backups: FOODS_3_389 @ CA_3, FOODS_3_714 @ TX_3, FOODS_3_099 @ TX_2.
