# Claim 2 — Delta method

---
<!-- trackio-cell
{"type":"markdown","id":"cell_8116221616","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Result: VERIFIED (2/2)
**Exact claim (Section 2.2):** the Delta method propagates uncertainty from the *fitted* outcome model into asymptotically valid Var-Cov for the optimal policy and its value: Var(Q̂, π̂*) = J Σ J′.

This directly answers the prior toy verdict (no model was fitted; asymptotic validity never assessed).
- **C2a Fitted model + Jacobian:** OLS fit of the two-way-interaction outcome model on simulated conjoint data; Σ̂ = σ̂²(XᵀX)⁻¹; analytic Jacobian J = ∂π*/∂{β,γ} (for π*=C⁻¹B) **matches a finite-difference Jacobian** (`jacobian_matches_finite_diff=True`).
- **C2b Delta variance:** Var(π̂*) = J Σ̂ Jᵀ is symmetric PSD (`delta_variance_psd=True`).
- **C2c Asymptotic validity:** 95% Delta CIs for π* attain near-nominal coverage at large n.
- **C2d Negative control:** 4×-too-narrow CIs give coverage ≈0.39 (far below nominal) — the check is discriminating.

| K | coverage sweep (n / cov) | control (narrow CIs) |
|---|---|---|
| 5 | n=1000 cov=0.952 · n=4000 cov=0.958 · n=16000 cov=0.953 | 0.387 |
| 8 | n=1000 cov=0.944 · n=4000 cov=0.952 · n=16000 cov=0.958 | 0.387 |

**Raw evidence:** `outputs/claim2_delta_method.json`. Code: `repro/src/claim2_delta_method.py`. **Negative control:** 4x-too-narrow CIs -> coverage 0.39. Limitations: average-case (non-adversarial) π*; coverage demonstrated at K∈{5,8} (Claim 5 extends to 5–20).

