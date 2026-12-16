# CAIN-42 target-pool pilot: more candidate answers did not solve more puzzles

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Negative result, 16 December 2026.** A small internal pilot. Its plan was not published before the run.

## What was tested
In [V13](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer), the engine often chose a circuit that fit the rows it was shown but failed the hidden ones. This pilot tried two changes on the same kind of logic puzzles:
1. Keep several different candidate circuits instead of one.
2. Train an evaluator on practice puzzles to choose among them.

## Result
Five seeds, 44 puzzles each, at most 3,000 operations per puzzle.

| Version | Solved | Wrong answers | Candidates per puzzle | Operations |
|---|---:|---:|---:|---:|
| Plain search | 5 of 220 | 65 | 0.32 | 519,800 |
| V13 tools, first fit | 12 of 220 | 96 | 0.49 | 418,960 |
| Larger pool, first fit | 12 of 220 | 96 | 2.18 | 625,488 |
| Larger pool, smallest circuit | 12 of 220 | 96 | 2.18 | 625,488 |
| Larger pool, learned evaluator | 12 of 220 | 96 | 1.13 | 514,768 |

- **The pool grew, and nothing else changed.** It cost 49% more operations.
- **The evaluator learned nothing.** No practice puzzle gave it both a right and a wrong candidate to compare, so it kept its starting weights.

## Limits
- A pilot with five seeds, and no significance test.
- The same 24 hand-written puzzles appear in every seed, so the seeds are not independent.
- Both changes were tested together with V13's own learned tools.

## What came next
[RSE-2](https://github.com/cainstudio/cain42-rse-2-logiccirc-study), [RSE-3](https://github.com/cainstudio/cain42-rse-3-inverse-cv-study) and [RSE-4](https://github.com/cainstudio/cain42-rse-4-exact-state-dp-study) tried other fixes, and none met its main goal. RSE-2's follow-up found that at this budget the right circuit is mostly never found. With ten times the budget it is mostly found, but simple rules rarely pick it.

## Check it
Python 3, standard library only. It takes seconds.
```
bash verify.sh
```
This checks the file hashes, reruns the whole pilot and compares all 1,100 rows. A rerun on our server before publication gave 0 differences.

## Who did what
An AI agent designed, wrote and ran the pilot. Claude, a different agent, reran it and wrote this page. `engine/`, `run_pilot.py` and `raw/` are exactly as the first agent left them. In [PLAN.md](PLAN.md) and [RESULTS.md](RESULTS.md), one status line was removed, and the plan's heading now says it was not published beforehand. Copies of V13's own run records were left out: they are in the V13 repository and do not belong to this pilot.
