# Claim 3 — minimax / von Neumann

---
<!-- trackio-cell
{"type":"markdown","id":"cell_2372834164","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Result: VERIFIED_SCOPED
**Exact claim (Section 2.3, Eq 3–4):** strategic settings are a zero-sum minimax game max_{πA} min_{πB} Q(πA,πB); von Neumann's minimax theorem guarantees equilibrium existence.

- **C3a Theorem hypotheses — bilinear:** Q(πA,πB) = Σ_{ta,tb} πA(ta)πB(tb)·W[ta,tb] is bilinear in the profile distributions; the profile simplex is compact convex → von Neumann applies. Verified: closed-form Q equals πAᵀ W πB to machine precision.
- **C3b/c von Neumann equality (LP):** maximin == minimax via two independent LPs at K∈{5,10} (32×32, 1024×1024 games); antisymmetric W → value 1/2.
- **C3d Nash no-deviation + control:** exploitability ≈ 0 at the LP equilibrium; random off-equilibrium strategies flagged with exploitability > 0.
- **C3e Analytical sanity:** matching-pennies (value 1/2, uniform eq.) and an asymmetric zero-sum game (known value 1.0) both recovered.

| K | \|T\| | bilinear | antisymmetric | maximin | minimax | maximin=minimax | exploitability | control |
|---|---|---|---|---|---|---|---|---|
| 5 | 32 | True | True | 0.500000 | 0.500000 | True | -1.1e-16 | True |
| 10 | 1024 | True | True | 0.500000 | 0.500000 | True | -1.1e-16 | True |

**Theorem argument:** the hypotheses (bilinear payoff, compact-convex strategy sets) are scale-independent, so existence extends to K=20 (2²⁰ profiles) even though the dense LP is not enumerated there. **Raw evidence:** `outputs/claim3_minimax.json`. Code: `repro/src/claim3_minimax.py`. **Negative control:** off-equilibrium (random) strategies are flagged with exploitability > 0. Limitations: corroboration over K in (5, 10) (dense LP infeasible at K=20).
