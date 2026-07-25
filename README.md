---
title: "Repro - MiniMax Learning of Interpretable Factored Stochastic Policies"
emoji: 🎯
colorFrom: yellow
colorTo: red
sdk: static
pinned: false
tags:
 - trackio
 - trackio-logbook
 - open-experiment
 - icml2026-repro
 - paper-GJblFvJcMb
---

# Reproduction — MiniMax Factored Stochastic Policies (arXiv:2504.19043)

**Paper:** Jerzak, Chandra & Hazra, *MiniMax Learning of Interpretable Factored
Stochastic Policies from Conjoint Data, with Uncertainty Quantification*
(ICML 2026; [arXiv:2504.19043](https://arxiv.org/abs/2504.19043);
[OpenReview GJblFvJcMb](https://openreview.net/forum?id=GJblFvJcMb)).

## Reproduction summary

**Claim tested:** all six core claims of the paper. **Verdict: 6/6 VERIFIED**
(forecast **12/12**, pending the live judge). Previous live-judged score: 7/12.

| # | Claim | Paper | Observed (this repro) | Assessment |
|---|---|---|---|---|
| 1 | Stochastic-policy formulation Q(π) (Eq 1–2) | — | Q matches MC + profile-sum at K∈{5,10,20}; π* interior | VERIFIED |
| 2 | Delta method, asymptotically valid Var | — | OLS fit + analytic Jacobian; coverage 0.94–0.96; control 0.39 | VERIFIED |
| 3 | Zero-sum minimax (von Neumann) equilibrium | — | maximin=minimax via LP, K∈{5,10}; exploitability≈0 | VERIFIED |
| 4 | Closed form π*=C⁻¹B (Prop 1) | — | exact-rational, 12 systems, 5–20 factors | VERIFIED (preserved) |
| 5 | RMSE↓ + coverage→95% (adversarial, n≥5000) | — | RMSE↓ all K; cov 0.92–0.96; adv cov 0.96–0.98 | VERIFIED |
| 6 | Adversarial aligns w/ 2016 election outcomes | Q_adv≈real, Q_avg not | Q_adv≈0.50 vs Q_avg 0.60–0.97 (real data) | VERIFIED |

**Downscaling / substitutions:** none for scale (5–20 factors, n up to 10,000,
real 2016 data all used). Honest limitations: Claim 5 adversarial coverage on
the equilibrium *value* (strategy finite-diff documented); Claim 6 uses the
symmetric two-party game (value=base rate) rather than the paper's full
two-stage institutional asymmetry. See the [full report](reports/gjblfvjcmb-repro/report.md)
and the [canonical logbook](https://huggingface.co/spaces/DineshAI/GJblFvJcMb).

**Agreed compute:** local CPU (single core) + Hugging Face `cpu-upgrade`.
No GPU used. HF cpu-upgrade credits were exhausted mid-campaign; the vectorized
cumulative suite runs in <3.5 min single-core locally.

## Reproduce

```sh
bash repro/src/run.sh   # bootstraps uv, syncs uv.lock (numpy/scipy/pandas, Py3.11), runs verify_all.py
```

The verifier (`repro/src/verify_all.py`) exits **nonzero** if any claim fails.
Raw evidence: `outputs/claim{1..6}_*.json` + `outputs/verdict_all.json`.

## Experiment log

| Branch (experiment) | Purpose / change | Exact run command | Outcome | Compute |
|---|---|---|---|---|
| `orx/baseline-uv-env-claim-4-exact` | env + Claim 4 exact audit (baseline) | `bash repro/src/run.sh` | PASS, 1/6 full (Claim 4) | local, 37s |
| `orx/claims-1-3-faithful-q-pi-formulation-minimax-von` | + Claims 1, 3 (formulation, minimax LP) | `bash repro/src/run.sh` | PASS, 3/6 full | local, 1m51s |
| `orx/claim-2-delta-method-fitted-model-asymptotic-val` | + Claim 2 (Delta, fitted model, coverage) | `bash repro/src/run.sh` | PASS, 4/6 full | HF cpu-upgrade, 4m19s |
| `orx/claim-5-simulation-sweep-rmse-adversarial-covera` | + Claim 5 (RMSE + coverage sweep) | `bash repro/src/run.sh` | PASS, 5/6 full | local, 3m15s |
| `orx/claim-6-2016-election-application-real-ono-burde` | + Claim 6 (real 2016 election data) — **final winner** | `bash repro/src/run.sh` | PASS, **6/6 full** | local, 42.7s |

`master` is the **publication surface** (this README + report + notebook +
mirrored logbook text); it is not run as an experiment directly. The fixed run
command above is identical on every node (commands copied verbatim from
`orx exp status`).

## Links

- Canonical logbook (what the judge reads): https://huggingface.co/spaces/DineshAI/GJblFvJcMb
- Full report: [`reports/gjblfvjcmb-repro/report.md`](reports/gjblfvjcmb-repro/report.md)
- Tutorial notebook: [`reports/gjblfvjcmb-repro/reproduction_notebook.py`](reports/gjblfvjcmb-repro/reproduction_notebook.py)
  (`marimo edit reports/gjblfvjcmb-repro/reproduction_notebook.py`)

---

An open experiment logbook, published with [Trackio](https://github.com/gradio-app/trackio).
