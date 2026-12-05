# PREREG addendum (DRAFT: read it, change what you disagree with, then commit it
# BEFORE running anything new. Items marked [PROFESSOR] depend on his answers.)

> Historical protocol record. The policy list and hypotheses below are retained verbatim
> as pre-result provenance. The approved final report filters comparisons to time-aware
> base-stock, Random Forest, Dynamic Programming, PPO, and DQN; the former RF-V2 name below
> denotes the serialized implementation now displayed as Random Forest.

This extends `PREREG.md`. It writes down decisions that were pending so that results cannot
steer them.

## Question and hypotheses
Can DQN and PPO, trained on the demand type they are tested on, beat tuned classical policies
in a simulated lost-sales inventory system with a 2-day lead time? Tested under stationary,
overdispersed, and seasonal-plus-shock demand, with most effort on seasonal-plus-shock.
Expectation, stated in advance: RL ties on stationary demand; RL beats a static base-stock on
seasonal demand; against the time-aware base-stock a tie is the most likely result. No outcome
will be dropped.

## Fixed before results
* Costs: selling price 20, order cost 10, holding 0.5 per unit-day, shortage 5 per unit.
  A lost sale costs the 10 margin plus the 5 penalty, against 0.5 to hold a unit, so the
  efficient stock level is high (about 97% newsvendor critical ratio by a one-period
  approximation; check this yourself before citing it). Same costs for every policy.
* Discount gamma = 0.99 for RL training; reported metric is the undiscounted 90-day total.
  The time features stay in the observation because the end of the horizon changes the best
  order. Reward scale 0.01 applies to training only.
* Primary metric: 90-day penalized reward (profit minus shortage penalty). Also reported:
  profit, fill rate, stockout days, average inventory. [PROFESSOR: confirm the primary metric]
* Seeds: baseline tuning 7000-7099; RF-V2 training 8000-8499; checkpoint and RL hyperparameter
  selection 5000-5099; RL training seeds 0-4 (tuning seeds 100, 101); final test 4000-4199,
  evaluated once; 6000-6199 reserved for a re-run after a bug. Earlier ranges 1000-3399 are
  exploratory and are not used for any reported comparison.

## Policies
1. Static base-stock, B tuned per scenario.
2. Time-aware base-stock (known seasonal profile, optional end taper), tuned per scenario.
3. RF-V1 (original, unchanged) and RF-V2 (calendar features, 3-day target, one forest per
   scenario, safety stock tuned per scenario).
4. Exact DP optimum where available (stationary, overdispersed, seasonal without shock);
   shock-ignoring DP as a reference on seasonal+shock.
5. DQN and PPO, trained per scenario (Experiment B). The existing stationary-trained
   policies are reported separately as zero-shot transfer (Experiment A).

## Budgets
Both algorithms: 12 hyperparameter configurations (the default plus 11 sampled with a fixed
RNG seed), 2 tuning seeds each, 300k steps. Final runs use the best configuration: PPO 1.5M
steps, DQN 1M steps, 5 training seeds, 8 parallel environments, VecNormalize on observations.
Checkpoint rule: highest mean reward on seeds 5000-5099; ties go to the later checkpoint; the
end-of-training model is a candidate.

## Decision rules
* Gate 1: if the DP optimum is within 0.5% of base-stock on stationary demand, stationary is a
  tie setting and effort goes to seasonal.
* Gate 2: on stationary demand RL should come within 1% of base-stock; if it is more than 2%
  below after the full budget, debug first (for example remove the demand lags).
* RL is "better" or "worse" than a reference only if the 95% CI of the paired difference over
  training seeds excludes zero (at least 3 seeds). Otherwise "no significant difference".
  Both the static and the time-aware reference are reported for every scenario.
* If RL beats every baseline, test unseen shock sizes (6, 24) and timings (start days 8, 80)
  before claiming it.
* Every setting is reported, including those where RL loses.

## Pending [PROFESSOR]
Zero-shot only versus scenario-adapted training as the core result; how strong the forecast
baseline must be; the fairness standard for training samples and tuning budgets; whether an
exact DP reference is welcome; whether an honest "tuned base-stock wins" is acceptable.

## Known limitations to state in the report
Synthetic demand; uncensored demand; a mild single shock; one simulator; the time-aware
baseline uses the exact seasonal profile; hyperparameter search is small and noisy; VecNormalize
statistics drift with DQN's replay buffer.
