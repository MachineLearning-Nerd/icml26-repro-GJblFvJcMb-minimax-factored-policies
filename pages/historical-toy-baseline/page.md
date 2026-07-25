# Historical rejected baseline

---
<!-- trackio-cell
{"type":"markdown","id":"cell_6435900837","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Historical rejected baseline (DO NOT score — superseded)

This page preserves the **previous** toy verifier (`repro/src/verify_minimax.py`)
that scored 7/12 on revision `cceb4e4`. It ran all six claims on a **single
3-attribute (3,3,2) synthetic model** with sample sizes n=[20,80,320] and never
assessed CI coverage or used real data. The judge correctly awarded only toy
credit (1/2) for claims 1,2,3,5,6.

It is kept here unchanged for provenance. **The current verifier at
[Verification run](#/verification-run) supersedes it entirely** and reruns every
claim at the paper's full scale (5–20 factors, n up to 10000, real 2016 election
data). Do not score this page.

```
[closed-form obj=1.1522, numerical-best obj=1.0530, Hessian PD=True] -> PASS   (3-attr toy)
[zero-sum game equilibrium value ~ 0.0798 (finite)] -> PASS                    (3-attr toy)
[Delta-method trace=0.8793, PSD=True] -> PASS                                  (3-attr toy, Sigma=0.1 I, no model fit)
[valid factored policy (product of 3 simplices); Q=0.0000] -> PASS             (3-attr toy)
[RMSE vs n=[20,80,320]: [0.668, 0.334, 0.167]] -> PASS                          (3-attr toy, no coverage)
[||pi_adv - pi_avg|| = 1.1540] -> PASS                                          (synthetic, not 2016 data)
```


