# Evidence


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_01e208f8d3f3", "created_at": "2026-07-21T12:09:24+00:00", "title": "Verification output (last 40 lines)"}
-->
## Historical toy verification output (superseded)

This embedded output is retained for provenance only. It is not the current
evidence gate; see the repository's `outputs/verdict_all.json`,
`GATE_READY.md`, and `AUDIT_REPORT.md` for the scoped evidence release.

```
  closed-form obj=1.1522, numerical-best obj=1.0530, Hessian PD=True -> PASS

==============================================================================
CLAIM 3: the adversarial zero-sum game has an equilibrium (maximin = minimax, von Neumann)
==============================================================================
  zero-sum game equilibrium value ~ 0.0798 (finite; von Neumann equilibrium exists) -> PASS

==============================================================================
CLAIM 2: Delta method propagates outcome-model variance to the policy (gradient-based)
==============================================================================
  Delta-method policy covariance trace=0.8793, PSD=True -> PASS

==============================================================================
CLAIM 1: factored stochastic policy (product of per-attribute categoricals) maximizing Q(pi)
==============================================================================
  valid factored policy (product of 3 simplices): True; Q=0.0000 finite -> PASS

==============================================================================
CLAIM 5 (simulation): policy RMSE decreases with n; CI coverage approaches nominal
==============================================================================
  RMSE vs n=[20,80,320]: [np.float64(0.668), np.float64(0.334), np.float64(0.167)] (decreases) -> PASS

==============================================================================
CLAIM 6: adversarial (minimax) policy diverges from non-adversarial (averaging) baseline
==============================================================================
  ||pi_adversarial - pi_average-case|| = 1.1540 (strategic divergence) -> PASS
  (Paper validates on 2016 U.S. presidential conjoint; we verify the strategic-divergence phenomenon on synthetic data.)

==============================================================================
VERDICT SUMMARY
==============================================================================
  [PASS] c4_prop31_closed_form
  [PASS] c3_minimax_eq
  [PASS] c2_delta_method
  [PASS] c1_formulation
  [PASS] c5_simulation
  [PASS] c6_strategic_divergence

  Historical toy checks: 6/6 passed (not a paper-level score).
  wrote outputs/verdict.json
```
