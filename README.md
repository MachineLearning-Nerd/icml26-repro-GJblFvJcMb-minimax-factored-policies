---
title: "ICML 2026 Reproduction — MiniMax Factored Stochastic Policies"
emoji: 🎯
colorFrom: yellow
colorTo: red
sdk: static
pinned: false
tags:
 - trackio
 - trackio-logbook
 - open-experiment
 - icml2026-repro
 - paper-GJblFvJcMb
---

# ICML 2026 reproduction: MiniMax factored stochastic policies

This repository audits **MiniMax Learning of Interpretable Factored Stochastic
Policies from Conjoint Data, with Uncertainty Quantification** for the ICML
2026 reproduction competition.

The current assessment is **VERIFIED_SCOPED**. The cumulative verifier passes
all six local contracts, but the evidence includes explicit scope boundaries:
synthetic coefficients for the formulation checks, dense minimax LPs only at
5 and 10 factors, equilibrium-value rather than full-strategy coverage in the
adversarial simulation, and a symmetric two-party election reduction. The
strict paper-level gate is therefore **NOT_READY**.

## Paper identity

- **Title:** MiniMax Learning of Interpretable Factored Stochastic Policies from Conjoint Data, with Uncertainty Quantification
- **Authors:** Connor T. Jerzak, Priyanshi Chandra, and Rishi Hazra
- **Current arXiv record:** [2504.19043v3](https://arxiv.org/abs/2504.19043)
- **Initial submission:** 26 April 2025
- **Current arXiv revision:** 29 May 2026
- **Venue note:** arXiv records the paper as ICML 2026
- **Competition/reproduction identifier:** GJblFvJcMb (recorded in the repository metadata and evidence)
- **Authors’ software:** [cjerzak/strategize-software](https://github.com/cjerzak/strategize-software)
- **Repository owner:** [MachineLearning-Nerd](https://github.com/MachineLearning-Nerd)

The paper learns interpretable product-of-Categorical policies from conjoint
data. It studies an average-case optimizer, a two-player minimax extension,
Delta-method uncertainty propagation, a closed-form two-way-interaction
solution, synthetic finite-sample behavior, and a U.S. presidential conjoint
application.

The formal evidence was pinned to an audited ar5iv source snapshot:
https://ar5iv.labs.arxiv.org/html/2504.19043, SHA-256
8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde. The
citation below uses the current arXiv record; the machine evidence retains the
exact source hash used by the verifiers.

## Status at a glance

| Area | Status | Meaning |
| --- | --- | --- |
| Evidence-release gate | PASSED | The cumulative run, six claim outputs, source audit, raw data, and negative controls are committed. |
| C1 formulation | VERIFIED_SCOPED | Model fidelity and non-degenerate factored policies pass on declared synthetic coefficient families. |
| C2 Delta method | VERIFIED_SCOPED | Fitted-model Jacobian, PSD variance, and coverage checks pass at K = 5 and 8. |
| C3 minimax theorem | VERIFIED_SCOPED | Bilinearity, LP equality, and equilibrium controls pass at K = 5 and 10; K = 20 is theorem-level extrapolation. |
| C4 Proposition 1 | VERIFIED_SCOPED | Exact-rational stationarity and global-optimum certificate pass for 12 two-way systems. |
| C5 simulation | VERIFIED_SCOPED_VALUE_ONLY | RMSE and average-case coverage pass across K = 5, 10, 20; adversarial coverage is for equilibrium value. |
| C6 election application | VERIFIED_SCOPED_SYMMETRIC_GAME | Real Ono–Burden data reproduce the symmetric-game alignment pattern; full institutional asymmetry is not reproduced. |
| Strict paper-level gate | NOT_READY | The documented deviations prevent an unrestricted six-claim or 12/12 assertion. |
| External publication | AWAITING_JUDGE | Preserved pages record 7/12 in the root report and 6/12 on the Claim 4 page; no new score is claimed. |

The historical outputs/verdict.json is the rejected three-attribute toy
snapshot. The authoritative local result is outputs/verdict_all.json, which
records all_pass: true, six accepted claims, and the fixed command.

## Claim ledger

Each row records the paper statement, the producer that creates the result, the
independent or negative-control evidence, and the scope that remains.

| Claim | What is tested | How the claim is produced | Evidence and control | Status |
| --- | --- | --- | --- | --- |
| C1 | The factored stochastic-policy formulation computes Q over combinatorial profiles and generalizes point-mass policies. | repro/src/claim1_formulation.py computes Q by closed-form expectation, explicit profile enumeration, and Monte Carlo at K = 5, 10, 20; it also checks an interior optimizer and point-mass special case. | outputs/claim1_formulation.json and pages/claim-1-formulation/page.md | VERIFIED_SCOPED |
| C2 | The Delta method propagates fitted outcome-model uncertainty to policy/value variance and gives asymptotically valid coverage. | repro/src/claim2_delta_method.py fits OLS, computes an analytic Jacobian, compares it with finite differences, forms J Sigma J-transpose, and runs coverage sweeps. | outputs/claim2_delta_method.json, four-times-too-narrow CI control, and pages/claim-2-delta-method/page.md | VERIFIED_SCOPED |
| C3 | The two-player objective is a bilinear zero-sum game with a minimax equilibrium. | repro/src/claim3_minimax.py checks Q = pi-A-transpose W pi-B, solves independent maximin and minimax LPs, checks exploitability, and runs matching-pennies/asymmetric controls. | outputs/claim3_minimax.json, off-equilibrium exploitability control, and pages/claim-3-minimax/page.md | VERIFIED_SCOPED |
| C4 | Proposition 1 gives pi-star = C-inverse B for the regularized two-way-interaction model. | repro/src/verify_claim4_closed_form.py and evidence/verify_claim4_evidence.py independently derive and check exact rational coefficients, stationarity, negative definiteness, and objective gaps over 12 cases at 5, 10, and 20 factors. | outputs/claim4_closed_form_summary.json, evidence/CLAIM4_SOURCE_AUDIT.md, and the exact-rational checker | VERIFIED_SCOPED |
| C5 | Synthetic RMSE decreases with n and adversarial confidence coverage approaches nominal levels. | repro/src/claim5_simulation.py runs the paper-shaped binary-factor grid at K = 5, 10, 20 and n through 10,000; the adversarial route evaluates equilibrium-value coverage with the envelope theorem. | outputs/claim5_simulation.json, narrow-CI control, and pages/claim-5-simulation/page.md | VERIFIED_SCOPED_VALUE_ONLY |
| C6 | Adversarial policy values align with historical 2016 election outcomes better than the average-case optimizer. | repro/src/claim6_election.py fits the forced-choice model on bundled Ono–Burden data, computes average and symmetric minimax policies, checks antisymmetry, and compares subgroup values with the historical center. | data/POBE_R_data.tab, outputs/claim6_election.json, and pages/claim-6-election/page.md | VERIFIED_SCOPED_SYMMETRIC_GAME |

The cumulative producer is repro/src/verify_all.py; it invokes the core smoke
checks, Claims 1–3, 4, 5, and 6 and exits nonzero on any failure. The
machine-readable gate is publication_gate.json.

## What the evidence does not establish

- C1 uses synthetic coefficients because the paper does not publish a
  canonical ground-truth Q instance.
- C2 demonstrates coverage at K = 5 and 8; it does not establish every
  asymptotic regime or every factor count.
- C3 solves dense LPs at K = 5 and 10. The extension to K = 20 is an
  analytical compact-convexity argument, not a 2²⁰-profile LP run.
- C4 is scoped to the paper’s two-way-interaction objective and the
  proposition’s sufficiently-large regularization/interior conditions.
- C5’s timed adversarial result covers the equilibrium value, while the
  full adversarial strategy uncertainty route is not part of the final run.
- C6 uses the symmetric two-party game, where the equilibrium value equals the
  base rate. The paper’s two-stage institutional asymmetry is not reproduced,
  and linear subgroup probabilities can leave the [0, 1] interval.
- A local six-claim pass is not an external judge score.

## Branch map

The final branch names describe purpose. Historical orx/* names are retained
only as provenance and are removed from the final remote.

| Final branch | Historical source | Purpose |
| --- | --- | --- |
| main | master | Publication surface, README, reports, gate, and logbook navigation. |
| baseline/claim4-exact | orx/baseline-uv-env-claim-4-exact | Locked environment and exact Proposition 1 baseline. |
| research/formulation-minimax | orx/claims-1-3-faithful-q-pi-formulation-minimax-von | Claims 1 and 3: Q formulation and minimax LP. |
| research/delta-method | orx/claim-2-delta-method-fitted-model-asymptotic-val | Fitted outcome model, analytic Jacobian, and coverage. |
| research/simulation-coverage | orx/claim-5-simulation-sweep-rmse-adversarial-covera | RMSE and confidence-coverage simulation grid. |
| release/full-scale-election | orx/claim-6-2016-election-application-real-ono-burde | Final cumulative verifier and real-data election application. |

See BRANCH_AUDIT.md for the cleanup policy and final remote verification.

## Reproduce

The fixed command used by every experiment node is:

```bash
bash repro/src/run.sh
```

The script bootstraps uv if needed, syncs the pinned environment, runs
repro/src/verify_all.py, writes outputs/verdict_all.json, and exits nonzero if
any accepted claim fails.

## Repository layout

| Path | Role |
| --- | --- |
| repro/src/ | Claim producers, cumulative verifier, model implementation, and checkers. |
| outputs/verdict_all.json | Current cumulative machine verdict. |
| outputs/verdict.json | Historical rejected toy baseline; not authoritative. |
| outputs/claim*.json | Per-claim raw evidence. |
| evidence/ | Independent Claim 4 source audit and checker. |
| reports/ | Full reproduction report and notebook. |
| pages/ | Claim-by-claim publication/logbook pages. |
| data/POBE_R_data.tab | Bundled public Ono–Burden conjoint data used by Claim 6. |
| publication_gate.json and GATE_READY.md | Scope-aware release status. |

## Citation

```bibtex
@article{jerzak2025minimax,
  title   = {MiniMax Learning of Interpretable Factored Stochastic Policies from Conjoint Data, with Uncertainty Quantification},
  author  = {Jerzak, Connor T. and Chandra, Priyanshi and Hazra, Rishi},
  journal = {arXiv preprint arXiv:2504.19043},
  year    = {2025},
  url     = {https://arxiv.org/abs/2504.19043}
}
```

## Thank you

Thank you to Connor T. Jerzak, Priyanshi Chandra, and Rishi Hazra for making
this ambitious connection between conjoint-data policy learning, uncertainty
quantification, and strategic minimax behavior available for reproduction.
The paper’s explicit model structure and public data pointer made it possible
to separate exact algebraic checks, finite-sample diagnostics, and real-data
limitations in a transparent audit.

This repository is maintained and attributed to
[MachineLearning-Nerd](https://github.com/MachineLearning-Nerd).
