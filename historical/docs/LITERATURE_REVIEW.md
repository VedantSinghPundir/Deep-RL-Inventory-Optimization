# Literature Review (extension: empirically calibrated demand)

Status of every entry is stated explicitly. "Read" levels: **full text** / **partial text** / **abstract/metadata only**. Nothing below is cited from memory alone; where I could not verify a detail it is marked **UNVERIFIED** and must be re-checked before it goes into the report.

## 1. Why this matters for the project
Under lost sales the retailer observes sales = min(demand, available stock), so demand is right-censored on stockout days. Any demand model "calibrated on real inventory records" that treats sales as demand is biased low, and the bias grows with the stockout rate. This is the central methodological obstacle for the extension and the reason the brief forbids assuming unmet demand is zero.

## 2. Verified references

| # | Reference | Verified how | What it contributes here |
|---|---|---|---|
| 1 | Nahmias, S. (1994). Demand estimation in lost sales inventory systems. *Naval Research Logistics* 41(6):739-757. | Bibliographic record found (RePEc, vol/issue/pages). Content: abstract/metadata only. | Classic treatment of estimating demand parameters from censored lost-sales data (normal demand). |
| 2 | Agrawal, N. & Smith, S. A. (1996). Estimating negative binomial demand for retail inventory management with unobservable lost sales. *Naval Research Logistics* 43(6):839-861. | Bibliographic record found (RePEc, vol/issue/pages). Abstract/metadata only. | Negative-binomial demand with unobserved lost sales; direct precedent for the NegBin censored MLE used in `analysis/censored_mle.py`. |
| 3 | Lariviere, M. A. & Porteus, E. L. (1999). Stalking information: Bayesian inventory management with unobserved lost sales. *Management Science* 45(3):346-363. | Bibliographic record found (INFORMS, RePEc, Kellogg). Abstract/metadata only. | Bayesian learning when lost sales are unobserved; shows censoring creates an incentive to over-stock ("stalking information"). |
| 4 | Besbes, O. & Muharremoglu, A. (2013). On implications of demand censoring in the newsvendor problem. *Management Science* 59(6). | Metadata and abstract paraphrase only; full-text PDF redirected to a library search page, so **body unread**. | Censoring has a real cost when demand is discrete / has gaps; supports treating censoring as first-order. |
| 5 | Lugosi, G., Markakis, M. G., Neu, G. On the hardness of inventory management with censored demand data. arXiv:1710.05739. | arXiv PDF text, partial (intro, model, Lemma 1 verbatim; theorems from model-extracted summary). **arXiv-only as far as I can see.** | Repeated newsvendor, lost sales, sales-only feedback, adversarial demand; shows regret O(sqrt(T log T)) is attainable; zero lead time, perishable stock, no lead-time dynamics, so not directly our MDP. |
| 6 | Temizöz, T., Imdahl, C., Dijkman, R., Lamghari-Idrissi, D., van Jaarsveld, W. Zero-shot generalization in inventory management: train, then estimate and decide. arXiv:2411.00515 (v3, Jan 2026). | PDF: first half verbatim, second half summary. **arXiv-only as far as I can see.** | Lost-sales DRL with cyclic demand and uncertain/estimated parameters; uses Kaplan-Meier to handle censoring; evaluation entirely simulated (no real data found). Closest methodological neighbour; note the "estimate then decide" structure. |
| 7 | Pedregal, D. J., Trapero, J. R., Holgado, E. Tobit exponential smoothing, towards an enhanced demand planning in the presence of censored data. arXiv:2407.17920 (v1, Jul 2024). | PDF text (full, 42k chars). **Preprint; publication not confirmed.** | Tobit (censored Gaussian) state-space smoothing; evaluated on simulated data, airline series and one M5 series, with **artificially imposed** censoring. Authors' results only. Not an empirical-inventory validation. |
| 8 | "Deep Inventory Management" arXiv:2210.03137. | Flagged as **preprint**; results table needs a recheck. | DRL inventory management survey/benchmarks; cite only as preprint after re-reading. |
| 9 | "Demand forecasting under lost sales stock policies", *International Journal of Forecasting*. | Title confirmed as a seed reference; **authors, year, volume, pages UNVERIFIED in this session.** | Forecast accuracy under policies that cause censoring. Do not cite details until verified. |
| 10 | Sachs, A.-L. & Minner, S. (2014), data-driven newsvendor with censored demand observations. | Seed reference; **volume/pages UNVERIFIED in this session.** | Data-driven newsvendor under censored observations. |

## 3. References I tried and could NOT verify
- Conrad (1976) on Poisson demand estimation under stockouts: the search returned nothing confirming it. **Not cited.**
- Garbled DOI strings for Agrawal & Smith and Nahmias in my notes: DOIs omitted; use the vol/issue/page record above only.

## 4. What the literature implies for the design
1. Naive "sales = demand" calibration is biased; censored likelihood (Poisson/NegBin/Tobit) or Kaplan-Meier-type estimators are the standard remedy. Needs a per-day censoring indicator, i.e. at least stockout status.
2. Estimated demand parameters are uncertain; a policy tuned to the fitted model is optimal only under that model (the "estimate-then-decide" caveat in ref. 6). Model-uncertainty assessment in the plan follows from this.
3. No paper found in this review evaluates DRL against classical policies on **real** historical inventory records with demand-censoring correction. Ref. 6 is simulated; ref. 7 censors artificially. I make no claim that the gap is unfilled beyond "I did not find one" (the search was not exhaustive).

## 5. Reading depth limitations
Refs 1-4 were verified at abstract/metadata level only; refs 5-6 partly from model-extracted summaries; ref 8-10 need recheck. Before the final report: read the full text of 1, 2, 4 and verify 9, 10.
