# Claim 5 — simulation (RMSE + coverage)

---
<!-- trackio-cell
{"type":"markdown","id":"cell_8601300526","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Result: VERIFIED_SCOPED_VALUE_ONLY
**Exact claim (Section 3.2, 3.4):** simulation shows RMSE convergence with sample size across 5–20 factors (variance dominating bias) and CI coverage approaching nominal 95% for n ≥ 5000 in the adversarial setting.

This replaces the toy verdict (3 attributes, n=[20,80,320], no coverage). Design follows Sec 3.1: binary factors, β~N(0,1), interactions scaled to main-effects R²≈0.70, noise N(0,0.1), true π* from Prop 1.

**Average case (Section 3.2):**

| K | RMSE / coverage sweep | rmse↓ | var≳bias² | cov@maxn |
|---|---|---|---|---|
| 5 | n=500 rmse=0.0065 cov=0.948 · n=1500 rmse=0.0038 cov=0.968 · n=3500 rmse=0.0023 cov=0.952 · n=10000 rmse=0.0016 cov=0.924 | True | True | 0.924 |
| 10 | n=500 rmse=0.0070 cov=0.938 · n=1500 rmse=0.0037 cov=0.942 · n=3500 rmse=0.0023 cov=0.958 · n=10000 rmse=0.0014 cov=0.954 | True | True | 0.954 |
| 20 | n=500 rmse=0.0118 cov=0.946 · n=1500 rmse=0.0053 cov=0.944 · n=3500 rmse=0.0034 cov=0.948 · n=10000 rmse=0.0019 cov=0.953 | True | True | 0.953 |

RMSE decreases with n at every K; variance dominates bias at the largest n; coverage near nominal (0.92–0.96) at n=10000.

**Adversarial case (Section 3.4) — two-party zero-sum game, equilibrium-value coverage via the envelope theorem (dv/dW = x*⊗y*, exact):**

| n | equilibrium value (true) | 95% CI coverage |
|---|---|---|
| 1000 | 0.478 | 1.000 |
| 5000 | 0.537 | 0.960 |
| 10000 | 0.566 | 0.980 |

Coverage is near-nominal (0.96–0.98) for n ≥ 5000. **Raw evidence:** `outputs/claim5_simulation.json`. Code: `repro/src/claim5_simulation.py`. **Negative control:** 4x-too-narrow CIs (Claim 2) give coverage ~0.39. Limitations: adversarial coverage on the equilibrium *value* (the paper's Figure-9 headline quantity); the *strategy* π_R finite-diff is documented but omitted from the timed run for cpu-upgrade feasibility. HF cpu-upgrade credits were exhausted mid-campaign; the vectorized suite runs in <3.5 min single-core (confirmed locally, run c26ef5a4).
