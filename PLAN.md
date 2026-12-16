# RSE Cycle (2026-12-16): Target-Pool + Robust Meta-Evaluator Pilot

Status: AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED.

## Deepest limitation targeted (from V13 forensic report)
H10 failed (`G6_ZERO_SHOT` vs `G6_NO_META_EVAL` = +0.00pp, 42.3% overfit on LogicCircDSL). Diagnosed causes:
1. OE collapsed distinct target-consistent programs (`vec == train_ys`) into one representative, starving candidate pools.
2. Meta-evaluator training on 1-example subviews produced few informative pools and sometimes converged to all-zero weights.

## Hypothesis (written before the run, but not published until afterwards)
H_TP1 (pilot): On LogicCircDSL (8 visible / 8 hidden rows), preserving diverse target-consistent candidates (no OE collapse on target hits) and training meta-evaluator with multi-view leave-one-out on learn tasks will reduce hidden-overfit rate vs first-fit at same op budget (3000) on fresh seeds 131-135, without domain-specific rules.

Controls/baselines: G0_PLAIN (OE off, first-fit), G6_NO_META_EVAL (V13 behavior: OE on + target collapse + first-fit), HAND_MDL (human parsimony). Treatment: G6_TARGET_POOL_META (target-pool preserved + robust evolved evaluator).

Decision rule (pilot only): report observed direction + counts; no claim of confirmation. Promotion requires >=10 fresh seeds and Holm-corrected preregistered test.

## Artifacts
- engine patch: v13_rsi_engine.py (isolated copy)
- run script: run_pilot.py
- raw outputs: raw/pilot_rows.jsonl, raw/pilot_summary.json
