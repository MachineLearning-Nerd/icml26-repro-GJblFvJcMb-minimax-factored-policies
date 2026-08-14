# Reproduction audit report

## Executive result

The cumulative verifier passes six declared local claim contracts for the
MiniMax factored-policy paper. The evidence-release gate passes, but the
correct collection status is **VERIFIED_SCOPED**, not an unrestricted six-claim
paper proof.

The main boundaries are:

- C1 uses synthetic outcome coefficients for model fidelity.
- C2 tests fitted-model coverage at K = 5 and 8.
- C3 uses dense LPs at K = 5 and 10; K = 20 is justified analytically.
- C4 audits the two-way-interaction Proposition 1 under its large-regularizer
  and interior conditions.
- C5’s adversarial coverage is for equilibrium value, not the complete
  strategy uncertainty route.
- C6 uses the symmetric two-party game and does not reproduce the paper’s
  two-stage institutional asymmetry.

## Claim outcomes

### C1 — stochastic-policy formulation

The implementation computes Q three ways: factored closed-form expectation,
explicit profile enumeration where feasible, and Monte Carlo. The values agree
at K = 5, 10, and 20, point-mass policies satisfy the degenerate special case,
and the regularized optimum is interior. This verifies the model formulation
on the declared synthetic coefficient families; it is not a data-specific
identification result.

Producer: repro/src/claim1_formulation.py.

### C2 — Delta method

The outcome model is fitted by OLS. The analytic policy Jacobian matches a
finite-difference calculation, J Sigma J-transpose is symmetric PSD, and
95-percent coverage is approximately 0.94–0.96 over the reported K and n
grid. The four-times-too-narrow confidence-interval control gives coverage
near 0.39, showing the check can fail.

Producer: repro/src/claim2_delta_method.py.

### C3 — minimax and von Neumann

The payoff is checked as a bilinear form over compact-convex policy simplexes.
Independent maximin and minimax LPs agree at K = 5 and 10, exploitability is
approximately zero at the equilibrium, and off-equilibrium controls are
flagged. The existence argument extends by theorem structure, but no dense
LP is enumerated at K = 20.

Producer: repro/src/claim3_minimax.py.

### C4 — Proposition 1

Twelve deterministic exact-rational systems cover 5, 10, and 20 factors. The
independent derivative produces the same C and B system, the Hessian is
negative definite under the audited large-regularization gate, and exact
objective-gap identities certify the unique global maximum. The result is
scoped to the paper’s two-way-interaction model and stated regularization
conditions.

Producers: repro/src/verify_claim4_closed_form.py and
evidence/verify_claim4_evidence.py.

### C5 — simulation

The average-case RMSE decreases at K = 5, 10, and 20 for n through 10,000,
with variance dominating bias at the largest n. The adversarial two-party
simulation reports coverage near nominal for n at least 5,000. The final
timed route uses the envelope theorem for equilibrium value coverage; the
full strategy finite-difference route is documented but not part of the
timed cumulative run.

Producer: repro/src/claim5_simulation.py.

### C6 — election application

The bundled 15,830-task Ono–Burden conjoint data are fitted with the paper’s
forced-choice linear model. The symmetric minimax equilibrium is near the
two-party base rate (about 0.50), while average-case subgroup values are
inflated (about 0.60–0.97), reproducing the direction of the paper’s
alignment result. The paper’s two-stage institutional asymmetry is not
reproduced, and subgroup linear probabilities can exceed [0, 1].

Producer: repro/src/claim6_election.py.

## Reproduction command

```bash
bash repro/src/run.sh
```

The authoritative committed output is outputs/verdict_all.json. It records
the audited ar5iv source hash, all six claim results, all_pass true, and the
fixed command.

## External judge status

The preserved publication pages disagree: the root report states a previous
7/12 result, while the Claim 4 page says 6/12. This audit does not choose
between those historical records and does not claim a new score. A fresh
external evaluation is required.

## Strict-gate follow-up

1. Add the complete adversarial strategy uncertainty route to the final timed
   evidence, or label that route separately in publication scoring.
2. Reproduce the paper’s two-stage institutional asymmetry for Claim 6.
3. Extend or analytically justify the factor-count and asymptotic regimes
   beyond the finite checks already recorded.
4. Obtain an authoritative fresh judge result.
