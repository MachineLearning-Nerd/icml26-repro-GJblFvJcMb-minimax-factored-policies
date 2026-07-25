# Evidence

---
<!-- trackio-cell
{"type":"markdown","id":"cell_8019361872","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Evidence (current revision)

Raw machine-readable outputs (regenerate via `bash repro/src/run.sh`): `outputs/verdict_all.json`,
`outputs/claim1_formulation.json`, `outputs/claim2_delta_method.json`,
`outputs/claim3_minimax.json`, `outputs/claim4_closed_form_summary.json`,
`outputs/claim5_simulation.json`, `outputs/claim6_election.json`.

Independent checkers: `evidence/verify_claim4_evidence.py` (Claim 4 exact-rational
re-audit, RESULTS_SHA256 `f68ff79c…` — unchanged across all runs, regression-preserved).
Negative controls: Claim 2 mis-scaled-variance (cov 0.39); Claim 3 off-equilibrium
exploitability; Claim 5 4×-narrow CIs. Deterministic seeds: 20260725 (+ deterministic per-case seeds; claim4 exact-rational).
Runtime: c26ef5a4 (local, exit 0, all_pass=True, 42.7s). Compute: local CPU (single core, <3.5 min cumulative); HF
cpu-upgrade used for Claims 2 and 5 development runs (credits exhausted before final).

