# Claims


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_45fe39062c54", "created_at": "2026-07-21T12:09:23+00:00", "title": "Claims to reproduce"}
-->
## Claims to reproduce

Current scoped status: C1–C4 VERIFIED_SCOPED, C5
VERIFIED_SCOPED_VALUE_ONLY, and C6 VERIFIED_SCOPED_SYMMETRIC_GAME. The
external judge score is historical; no new score is claimed.

1. Formulates optimal treatment selection from conjoint data as finding a stochastic policy over combinatorial profiles that maximizes expected outcome Q(π), rather than a single best profile (Section 2.2, Equation 1).
2. Uses the Delta method to propagate parameter uncertainty from the fitted outcome model into asymptotically valid variance-covariance estimates for the estimated optimal policy and its value (Section 2.2).
3. Models strategic settings (e.g., two competing candidates) as a zero-sum minimax game max_πA min_πB Q(πA, πB), invoking von Neumann's minimax theorem to guarantee equilibrium existence (Section 2.3, Equation 3).
4. Derives a closed-form average-case optimal policy π^{a*} = C^{-1}B under pairwise (two-way) interaction effects, using an L2-regularization term λn·||π^a − p||² that shrinks the solution toward the empirical profile distribution p (Section 2.2, Proposition 1).
5. Simulation studies show RMSE convergence with sample size across 5–20 factors (variance dominating bias) and confidence interval coverage approaching the nominal 95% level for n ≥ 5000 in the adversarial setting (Section 3.2, Section 3.4).
6. Applies the minimax framework to 2016 U.S. presidential election conjoint data, finding that adversarial equilibrium predictions align more closely with actual electoral outcomes than non-strategic (single-optimizer) predictions (Section 4).
