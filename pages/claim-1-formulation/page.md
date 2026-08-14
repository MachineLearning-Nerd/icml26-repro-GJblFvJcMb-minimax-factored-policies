# Claim 1 — stochastic-policy formulation

---
<!-- trackio-cell
{"type":"markdown","id":"cell_2996444040","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Result: VERIFIED_SCOPED
**Exact claim (Section 2.2, Eq 1):** optimal treatment selection is formulated as finding a *stochastic policy* over combinatorial profiles that maximizes Q(π) = Σ_t E[Y(t)|T=t]·Pr_π(T=t), rather than a single best profile.

**Contract & evidence (K ∈ {5,10,20}):**
- **C1a Fidelity:** Q(π) computed three independent ways agrees: closed-form factored expectation, explicit profile enumeration (K≤10), and Monte Carlo (K≤20). `outputs/claim1_formulation.json`.
- **C1b Stochastic generality (Eq 2):** a point-mass policy δ_t gives Q(δ_t)=E[Y(t)] exactly for every profile t (single-best-profile is the degenerate special case). Verified.
- **C1c Non-degenerate optimum:** the regularized optimal stochastic intervention π* (Prop 1) is a genuine interior factored distribution at every K (no entry 0 or 1), so the formulation's output is a real policy, not a point mass.
- **C1d High-dim motivation:** at K=20 binary factors |T|=1,048,576 >> typical n while the factored policy has only 20 free parameters — single-best-profile is infeasible to identify, the factored stochastic intervention is estimable.

| K | seed | \|T\| | Q(closed) | Q(MC) | fidelity | generality | non-degenerate | stochastic≥best |
|---|---|---|---|---|---|---|---|---|
| 5 | seed 1 | 32 | 0.6178 | 0.6170 | True | True | True | True |
| 5 | seed 2 | 32 | -0.5845 | -0.5830 | True | True | True | True |
| 10 | seed 1 | 1,024 | 1.1265 | 1.1265 | True | True | True | True |
| 10 | seed 2 | 1,024 | 0.4555 | 0.4559 | True | True | True | True |
| 20 | seed 1 | 1,048,576 | -0.7485 | -0.7501 | True | True | True | True |
| 20 | seed 2 | 1,048,576 | -1.5016 | -1.4999 | True | True | True | True |

**Negative control:** a degenerate (point-mass) policy collapses to the single-profile value — confirming the formulation strictly generalizes it. Code: `repro/src/claim1_formulation.py`. Limitations: synthetic coefficients (paper provides no canonical Q ground-truth beyond the model itself).
