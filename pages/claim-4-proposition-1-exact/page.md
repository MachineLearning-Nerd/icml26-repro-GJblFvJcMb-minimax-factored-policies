# Claim 4 — exact Proposition 1 audit

---
<!-- trackio-cell
{"type":"markdown","id":"cell_gjbl_c4_exact","created_at":"2026-07-22T17:35:00+00:00","title":"Closed-form policy certificate"}
-->
## Result

**VERIFIED_SCOPED with exact arithmetic and a global optimum certificate.** For the
paper's two-way interaction objective with L2 shrinkage, the displayed source
system `C pi* = B` is exactly the first-order condition obtained by an
independent differentiation of `Q(pi) - lambda ||pi-p||^2`. Solving it gives
`pi* = C^-1 B`.

This is not another small grid search. The audit covers 12 deterministic
exact-rational systems across the paper's 5-, 10-, and 20-factor range, with
9–41 free policy variables. Every matrix coefficient and stationary residual
is checked as an exact fraction, and every implied last-level probability is
included in the simplex check.

## Why the stationary point is the global optimum

Writing the interaction Hessian as `G`, the independently derived Hessian is

`C = G - 2 lambda blockdiag(I + 11^T)`.

For `R = max_i sum_j |G_ij|`, the frozen large-regularization gate requires
`2 lambda > R`. Therefore, for every nonzero vector `v`,

`v^T C v <= (R - 2 lambda) ||v||^2 < 0`.

So `C` is negative definite. Because the objective is quadratic, the exact
identity

`O(pi*) - O(x) = -0.5 (x-pi*)^T C (x-pi*)`

is positive for every `x != pi*`; the interior stationary point is the unique
global maximum. The audit checks this identity by an independently evaluated
objective at 60 nontrivial feasible points. This preserves the paper's caveat
that small regularization can violate non-negativity: every audited policy
explicitly passes the full-simplex interior gate.

## Source scope

- ar5iv HTML: `https://ar5iv.labs.arxiv.org/html/2504.19043`
- Scope: Section 2.2, Proposition 1, and Appendix I.0.2
- HTML SHA-256: `8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde`
- Authors' code: `https://github.com/cjerzak/strategize-software`
- Audited code commit: `03f14c5fa4cf48ba27e3a647dc14fd750f660698`

---
<!-- trackio-cell
{"type":"code","id":"cell_gjbl_c4_primary","created_at":"2026-07-22T17:35:01+00:00","title":"Exact primary audit","command":["python","repro/src/verify_claim4_closed_form.py"],"exit_code":0,"duration_s":1.9}
-->
````bash
$ python repro/src/verify_claim4_closed_form.py
````

````output
paper=GJblFvJcMb claim=4 proposition=1
source=ar5iv:2504.19043 Section-2.2 + Appendix-I.0.2
protocol=exact-rational factors=[5, 10, 20] trials-per-size=4 cases=12
factors=5 cases=4 free-vars=9..11 coefficients=exact stationarity=exact global-gaps=20 pass=True
factors=10 cases=4 free-vars=19..21 coefficients=exact stationarity=exact global-gaps=20 pass=True
factors=20 cases=4 free-vars=39..41 coefficients=exact stationarity=exact global-gaps=20 pass=True
certificate=C matches independent derivative; 2lambda exceeds interaction row bound; exact quadratic identity proves unique global maximum
verdict=supports
RESULTS_SHA256=f68ff79ccf56e0960d8e9f74731bbb8129ef8045ef6559f49ef79cdd75f3e736
````

---
<!-- trackio-cell
{"type":"code","id":"cell_gjbl_c4_independent","created_at":"2026-07-22T17:35:02+00:00","title":"Independent artifact audit","command":["python","evidence/verify_claim4_evidence.py"],"exit_code":0,"duration_s":0.1}
-->
````bash
$ python evidence/verify_claim4_evidence.py
````

````output
paper=GJblFvJcMb claim=4 evidence=independent-audit
cases=12 factors=5,10,20 exact-coefficients=12/12 exact-stationarity=12/12
global-certificate=negative-definite-Hessian + exact-quadratic-optimum-identity
all-simplex-interior=True all-objective-gaps-positive=True
claim4_verified=True
RESULTS_SHA256=f68ff79ccf56e0960d8e9f74731bbb8129ef8045ef6559f49ef79cdd75f3e736
````

The preserved publication pages disagree on the historical score (6/12 on
this page versus 7/12 in the root report). No new score is claimed until a
fresh revision is externally evaluated. No other claim or prior evidence is
weakened by this additive page.

**Raw evidence:** `outputs/claim4_closed_form_summary.json` (RESULTS_SHA256
`f68ff79c…`, unchanged across every cumulative run — regression-preserved).
Independent re-auditor: `evidence/verify_claim4_evidence.py` (re-run on every
node). **Negative control:** small-λ regularizations are explicitly excluded
(every audited case enforces the proposition's "large enough λ" gate and a full
simplex-interior check). Limitations: exact-rational certificate over the paper's
two-way-interaction model (Proposition 1 scope); closed form does not hold for
>2-way interactions (the paper notes this).
