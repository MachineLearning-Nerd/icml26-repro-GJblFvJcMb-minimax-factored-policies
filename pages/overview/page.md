# Overview

---
<!-- trackio-cell
{"type":"markdown","id":"cell_6739735719","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Overview

Reproduction of *MiniMax Learning of Interpretable Factored Stochastic Policies
from Conjoint Data, with Uncertainty Quantification* (arXiv 2504.19043).

- **Paper source:** `https://ar5iv.labs.arxiv.org/html/2504.19043` (SHA-256 `8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde`)
- **Method:** clean-room Python/numpy+scipy implementation of the forced-choice
  factored-policy model, Proposition 1 closed form, the Delta method, the von
  Neumann minimax LP, Monte-Carlo simulations, and the 2016 election application.
- **Environment:** uv, `pyproject.toml` + `uv.lock` (numpy, scipy, pandas), one repo-level `.venv`.
- **Fixed run command:** `bash repro/src/run.sh`
- **Verifiers:** `repro/src/verify_all.py` orchestrates `claim(1, 2, 3, 5, 6)_*.py` and `verify_claim4_closed_form.py`; exits nonzero on any failure.
- **Result:** 6/6 claims VERIFIED (forecast 12/12). See [Verification run](#/verification-run).

