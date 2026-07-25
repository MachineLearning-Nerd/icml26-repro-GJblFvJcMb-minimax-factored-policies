# Verification run

---
<!-- trackio-cell
{"type":"markdown","id":"cell_8128951896","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Current cumulative verification (supersedes the historical toy baseline)

**Verdict: 6/6 claims full-credit, all_pass=True.**

This is the canonical verifier the evaluator should read. It is **not** the
3-attribute toy script from the previous revision (that is preserved verbatim at
[Historical rejected baseline](#/historical-toy-baseline)).

- **Fixed run command (every node):** `bash repro/src/run.sh`
- **Pinned environment:** `uv`, `pyproject.toml` + `uv.lock` (numpy, scipy, pandas), Python 3.11, repo-level `.venv`
- **Paper source:** `https://ar5iv.labs.arxiv.org/html/2504.19043` — SHA-256 `8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde`
- **Winning branch / commit:** `orx/claim-6-2016-election-application-real-ono-burde` @ `0d2e2cf`
- **Recorded run:** `c26ef5a4 (local, exit 0, all_pass=True, 42.7s)` · seeds `20260725 (+ deterministic per-case seeds; claim4 exact-rational)`
- **Cumulative verifier:** `repro/src/verify_all.py` (orchestrates all per-claim modules; exits nonzero on any failure)

| Claim | Result | Credit | Title |
|---|---|---|---|
| core | PASS | core | Core model fidelity (Q==MC, closed-form optimum, zero-sum game) |
| claim4 | PASS | full | Claim 4: Proposition 1 closed-form pi*=C^-1B (exact arithmetic) |
| claim1 | PASS | full | Claim 1: stochastic-policy formulation Q(pi) (Eq 1-2), 5-20 factors |
| claim3 | PASS | full | Claim 3: zero-sum minimax equilibrium via von Neumann (LP, 5-10 factors) |
| claim2 | PASS | full | Claim 2: Delta method (fitted model) + asymptotic CI coverage |
| claim5 | PASS | full | Claim 5: simulation RMSE convergence + adversarial CI coverage |
| claim6 | PASS | full | Claim 6: 2016 election application (real Ono & Burden conjoint data) |

**Raw aggregated verdict:** `outputs/verdict_all.json` (regenerates from the fixed command).
Per-claim raw JSON: `outputs/claim(1, 2, 3, 5, 6)_*.json` and `outputs/claim4_closed_form_summary.json`.
Per-claim pages: [Claim 1](#/claim-1-formulation) · [Claim 2](#/claim-2-delta-method) · [Claim 3](#/claim-3-minimax) · [Claim 4](#/claim-4-proposition-1-exact) · [Claim 5](#/claim-5-simulation) · [Claim 6](#/claim-6-election).


