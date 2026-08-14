# Reproduction report — MiniMax Factored Stochastic Policies (arXiv 2504.19043)

**Paper:** Jerzak, Chandra, Hazra, *MiniMax Learning of Interpretable Factored
Stochastic Policies from Conjoint Data, with Uncertainty Quantification*
(ICML 2026; arXiv:2504.19043).

**Reproduction status:** all six local claim contracts pass in the recorded
evidence release. The defensible collection label is **VERIFIED_SCOPED**:
C1–C4 are scoped verifications, C5 verifies the equilibrium value rather than
the full adversarial strategy, and C6 verifies the symmetric two-party
reduction rather than the paper's full institutional asymmetry. The strict
paper-level gate is **NOT_READY**. Historical publication records preserve
different scores (7/12 in the root report and 6/12 on the Claim 4 page); this
report does not claim a new judge score.

## Central question

Can we choose an *optimal probability distribution over candidate features*
(a stochastic, interpretable, factored policy) from conjoint-experiment data —
under both a single-optimizer ("average-case") and a two-party adversarial
("minimax") objective — and does the adversarial solution match real electoral
outcomes better than the non-strategic one?

## What was implemented (clean-room Python/numpy+scipy)

A faithful reimplementation of the paper's forced-choice factored-policy model:
`Q(π_A, π_B)`, the Proposition-1 closed form `π*=C⁻¹B`, the Delta-method
variance `J Σ J′`, the von Neumann minimax equilibrium (LP), Monte-Carlo
finite-sample simulations, and the 2016 U.S. presidential application on the
real Ono & Burden (2019) conjoint data.

| Claim | Paper statement | Reproduction result | Evidence |
|---|---|---|---|
| 1 | Stochastic policy over profiles maximizes Q(π) (Eq 1–2) | Q matches MC + profile-sum at K∈{5,10,20}; π* is a genuine interior distribution | `repro/src/claim1_formulation.py` |
| 2 | Delta method gives asymptotically valid Var(π*) | OLS fit + analytic Jacobian (matches finite-diff); coverage 0.94–0.96; mis-scaled-variance control 0.39 | `repro/src/claim2_delta_method.py` |
| 3 | Zero-sum minimax; von Neumann ⇒ equilibrium exists | Bilinear Q=πᵀWπ over the simplex; maximin=minimax via LP at K∈{5,10}; exploitability≈0; controls | `repro/src/claim3_minimax.py` |
| 4 | Closed form π*=C⁻¹B (Prop 1) | Exact-rational certificate, 12 systems, 5–20 factors, RESULTS_SHA256 `f68ff79c…` | `repro/src/verify_claim4_closed_form.py` |
| 5 | RMSE↓ with n across 5–20 factors; coverage→95% for n≥5000 (adversarial) | RMSE decreases at every K; variance dominates bias; coverage 0.92–0.96; adversarial value coverage 0.96–0.98 at n≥5000 | `repro/src/claim5_simulation.py` |
| 6 | Adversarial aligns better with 2016 election outcomes than average-case | Real Ono & Burden data: Q_adv≈0.50 (≈historical vote share) vs Q_avg 0.60–0.97; divergence ‖π_D−π_R‖=1.54 | `repro/src/claim6_election.py` |

## Headline result (Claim 6, real 2016 data)

On the actual Ono & Burden (2019) conjoint data (15,830 forced-choice tasks),
the **average-case** optimized expected vote-share is inflated far above the
historical two-party range (0.60 for all voters, 0.88/0.97 for Democrat/Republican
subgroups), because it optimizes against a *static* uniform opponent. The
**adversarial (minimax) equilibrium** value collapses to the base rate ≈ 0.50 —
matching the 1976–2016 two-party vote-share range (≈0.48–0.53). This reproduces
the paper's symmetric two-party alignment pattern: adversarial predictions
align with the historical center while non-strategic ones do not. It does not
claim replication of the paper's full institutional-asymmetry application.

## Honest limitations

- **Claim 5 adversarial:** coverage demonstrated on the equilibrium *value*
  (envelope-theorem Delta, exact); the *strategy* π_R finite-difference is
  documented but omitted from the timed run for cpu-upgrade feasibility.
- **Claim 6:** symmetric two-party game (equilibrium value = base rate by the
  fairness theorem); the paper's two-stage institutional asymmetry (which lifts
  the value off 0.5) is not replicated. The linear-probability model can exceed
  [0,1] for subgroup optimizations (reported, not hidden).
- **Compute:** HF cpu-upgrade credits were exhausted mid-campaign; the
  vectorized suite runs in <3.5 min single-core locally (recorded run
  `c26ef5a4`). No GPU used.

## How to reproduce

```sh
bash repro/src/run.sh   # bootstraps uv, syncs uv.lock, runs verify_all.py
```

Fixed run command, pinned environment (uv, numpy/scipy/pandas, Python 3.11),
deterministic seeds, one repo-level `.venv`. The verifier exits nonzero on any
claim failure. See the [experiment log in the README](../../README.md) and the
[canonical logbook](https://huggingface.co/spaces/DineshAI/GJblFvJcMb).

## Experiment branches

- `baseline/claim4-exact` (historical `orx/baseline-uv-env-claim-4-exact`) — env + Claim 4 exact (baseline)
- `research/formulation-minimax` (historical `orx/claims-1-3-faithful-q-pi-formulation-minimax-von`) — Claims 1 + 3
- `research/delta-method` (historical `orx/claim-2-delta-method-fitted-model-asymptotic-val`) — Claim 2
- `research/simulation-coverage` (historical `orx/claim-5-simulation-sweep-rmse-adversarial-covera`) — Claim 5
- `release/full-scale-election` (historical `orx/claim-6-2016-election-application-real-ono-burde`) — Claim 6 and the cumulative verifier
