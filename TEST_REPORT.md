# Test Report

Date: 2026-12-03  
Environment: isolated Windows CPU environment documented in `docs/REPRODUCIBILITY.md`.

## Complete suites

### Synthetic

Command, from `synthetic/`:

```bash
python -m pytest -q -p no:cacheprovider
```

Initial outcome: `33 passed, 1 error, 2 warnings`. The error was a pytest collection/setup defect in `tests/test_demand_integration.py`: a manually invoked helper was named `test_scenario(scenario)`, causing pytest to request a nonexistent `scenario` fixture.

Correction: parameterized the existing helper over the same three scenarios and removed its import-time manual loop. No environment or scientific logic changed.

Final outcome: `36 passed, 2 warnings in 43.70s`.

Warnings: Gymnasium reports infinite minimum and maximum bounds for the declared observation `Box`. Actual observations passed containment and finiteness tests. The original observation-space declaration was preserved.

### Historical/M5

Command, from `historical/`:

```bash
python -m pytest -q -p no:cacheprovider
```

Outcome: `46 passed in 59.61s`.

This includes three new prospective empirical final-protection tests. No final seed was evaluated.

## Coverage of requested behaviors

| Requested verification | Evidence |
|---|---|
| Environment API correctness | Gymnasium environment checker and environment tests passed |
| Inventory transitions/rewards | transition, configuration, fast-simulator, and evaluation-pipeline tests passed |
| Lead time | transition tests cover pending orders and terminal blocking |
| Episode termination | integration/environment tests cover day 90 termination and post-terminal behavior |
| Observation dimensions/bounds | shape 12 and `observation_space.contains` assertions passed; infinite-bound warnings disclosed |
| Demand determinism | synthetic and empirical fixed-seed tests passed |
| Baseline action correctness | base-stock, time-aware, RF-V1/RF-V2, policy, and DP tests passed |
| RL model loading | all 40 selected checkpoints loaded with their VecNormalize states |
| Deterministic inference | two passes per scenario on seed 9000 produced identical CSV SHA-256 values |
| Final-test protection | synthetic existing guard tests and three empirical guard tests passed |

## Model-load and inference verification

All five PPO and five DQN selected runs were evaluated for each of the three synthetic scenarios and the empirical scenario. Each command was executed twice on non-reserved seed 9000.

| Scenario | CSV SHA-256 (both passes) |
|---|---|
| Synthetic stationary | `7e7a3e14c34a04e89a993fb777072e6890bdf47c9e41a523a9a49506b6b54f3b` |
| Synthetic overdispersed | `e58ba1110d258d0e386a2d484ff1a7966a0d7dc3055e4b430877ccf7010da9a4` |
| Synthetic seasonal shock | `3263c79e317602e45a96af2fd092576aa8693585916ca1bd90b30181f540f807` |
| Historical empirical | `46773d8369883853021c9898a2ffc171c55e0abc93bae2ff2f0189ceecc6e6b8` |

Verification outputs are intentionally ignored and are not published results.

## Final-protection behavior

- non-final empirical use of seeds 24000–24199 raises an error before demand generation;
- empirical final mode requires an approved clean tag;
- an existing empirical final output cannot be overwritten, including with the legacy override flag;
- the wrapper passes `--final` only when `STAGE=final`;
- tests use temporary files and do not execute reserved final seeds.

## Failures and caveats

No final test remains failing. The initial synthetic collection error and two persistent Gymnasium warnings are documented above. No scientific code was modified merely to suppress a failure or warning.

## Static repository checks

- all 23 shell scripts passed `bash -n` syntax validation;
- all repository-relative links in Markdown documentation resolved (`0` broken links);
- a first Git Bash invocation inside the restricted sandbox failed while creating an MSYS synchronization object; rerunning the same read-only syntax check with the required host permission succeeded. This was an execution-environment limitation, not a script failure.

