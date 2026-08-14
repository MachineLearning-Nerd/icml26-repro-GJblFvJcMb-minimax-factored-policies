# Overview

This repository audits *MiniMax Learning of Interpretable Factored Stochastic
Policies from Conjoint Data, with Uncertainty Quantification* by Connor T.
Jerzak, Priyanshi Chandra, and Rishi Hazra.

| Item | Value |
| --- | --- |
| Current paper | [arXiv 2504.19043v3](https://arxiv.org/abs/2504.19043) |
| Competition identifier | GJblFvJcMb |
| Fixed command | bash repro/src/run.sh |
| Cumulative output | outputs/verdict_all.json |
| Local result | Six declared contracts pass |
| Collection status | VERIFIED_SCOPED |
| Strict paper-level gate | NOT_READY |

The implementation covers factored Q evaluation, the Delta method, minimax LP
equilibrium, the exact Proposition 1 certificate, finite-sample simulation,
and the Ono–Burden 2016 election application. Scope qualifications are
recorded on the claim pages and in AUDIT_REPORT.md.
