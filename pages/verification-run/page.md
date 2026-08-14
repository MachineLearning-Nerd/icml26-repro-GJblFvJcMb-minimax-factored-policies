# Verification run

## Current cumulative verification

The fixed verifier passes all six declared local contracts. The appropriate
collection label is VERIFIED_SCOPED; this page does not claim 12/12 judge
credit.

- **Command:** bash repro/src/run.sh
- **Cumulative verifier:** repro/src/verify_all.py
- **Paper:** arXiv 2504.19043v3
- **Source snapshot:** ar5iv HTML, SHA-256
  8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde
- **Winning historical source branch:** orx/claim-6-2016-election-application-real-ono-burde
- **Final branch name:** release/full-scale-election
- **Recorded local run:** c26ef5a4, exit 0, all_pass true, 42.7 seconds

| Claim | Result | Scope |
| --- | --- | --- |
| C1 | PASS | Synthetic model-fidelity contract |
| C2 | PASS | K = 5 and 8 fitted-model coverage |
| C3 | PASS | Dense LPs at K = 5 and 10 |
| C4 | PASS | 12 exact-rational two-way systems |
| C5 | PASS | Average-case RMSE plus equilibrium-value coverage |
| C6 | PASS | Real data under symmetric two-party reduction |

The raw aggregate is outputs/verdict_all.json. The historical rejected toy
page is [Historical rejected baseline](#/historical-toy-baseline).
