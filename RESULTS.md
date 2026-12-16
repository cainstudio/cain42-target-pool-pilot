# Results (pilot, 5 fresh seeds 131-135, LogicCircDSL)

Status: AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED.

## What was implemented
Isolated fork of V13 engine (`engine/v13_rsi_engine.py`) with two targeted fixes for V13 H10 root causes:
1. **Target-pool preservation:** do not OE-collapse distinct candidates when `vec == train_ys`; keep collecting diverse target-consistent programs.
2. **Robust meta-eval calibration:** leave-one-out multi-view calibration on learn tasks (instead of 1-example subview) and allow optimization when >=1 informative pool exists.

## Measured outcome (LogicCircDSL, 44 tasks/seed, op_budget=3000, pool_limit=8)
| Arm | solve_rate | wrong_rate | mean_pool | total_ops |
|---|---:|---:|---:|---:|
| G0_PLAIN (no OE, no alg/lib) | 2.27% (5/220) | 29.55% (65/220) | 0.32 | 519,800 |
| FIRST_FIT_POOL1 (alg+lib, first-fit) | 5.45% (12/220) | 43.64% (96/220) | 0.49 | 418,960 |
| TARGET_POOL_FIRSTFIT (diverse target pool, first-fit) | 5.45% (12/220) | 43.64% (96/220) | 2.18 | 625,488 |
| HAND_MDL_POOL (diverse target pool, hand MDL) | 5.45% (12/220) | 43.64% (96/220) | 2.18 | 625,488 |
| TARGET_POOL_META (diverse target pool, evolved eval) | 5.45% (12/220) | 43.64% (96/220) | 1.13 | 514,768 |

## Interpretation (honest)
- Fix 1 succeeded mechanically: mean target-pool size increased (0.49 -> 2.18), confirming V13 OE target-collapse diagnosis.
- **No improvement in solve or overfit** on this pilot: all non-G0 arms identical (0/5 seed deltas). H_TP1 NOT SUPPORTED (pilot).
- Fix 2 failed to produce signal: calibration found 0 informative LOO pools (24 multi-candidate pools, but none with mixed hidden-ok/hidden-bad labels under the sampled learn-task views), so evolved weights fell back to prior; meta selection did not beat first-fit/MDL.
- Cost increased for target-pool collection (+49% ops vs FIRST_FIT_POOL1) with no measured benefit.

## Blockers / next measurable milestone
1. **Calibration signal is the real blocker:** need ambiguity-rich calibration tasks where some train-consistent candidates generalize and others do not (synthetic ambiguity generators / leave-k-out with larger hidden contrast / cross-task transfer of evaluator features). Current LOO produced multi pools but no discriminative hidden labels.
2. **LogicCirc throughput wall remains (V13 H9):** 3000-op budget exhausts before depth-3/4 circuits; target-pool/meta-eval cannot help when no correct program is in pool.
3. **Next cycle (bounded):** instrument why LOO pools were non-informative (log candidate hidden outcomes), then test bit-packed Boolean evaluation + bidirectional subgoal split on LogicCirc with preregistered >=10-seed protocol.
