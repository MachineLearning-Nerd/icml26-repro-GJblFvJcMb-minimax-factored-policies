"""Cumulative verification orchestrator for GJblFvJcMb (arXiv 2504.19043).

Runs every accepted claim check in one process, writes a combined verdict to
outputs/verdict_all.json, prints a per-claim summary, and exits NONZERO if any
accepted claim fails. Children extend CLAIMS by appending their verifier.

Fixed run command (identical on every node):  bash repro/src/run.sh
which bootstraps uv, syncs the locked env, and runs this file.
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))

PAPER = "GJblFvJcMb"
ARXIV = "2504.19043"
AR5IV = "https://ar5iv.labs.arxiv.org/html/2504.19043"
AR5IV_SHA256 = "8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde"


def _core_smoke(out_dir: Path) -> dict:
    import _test_core as T
    T.test_Q_matches_montecarlo()
    T.test_closed_form_is_optimum()
    T.test_payoff_matrix_is_zero_sum()
    return {"passed": True, "checks": ["Q==MonteCarlo", "closed_form_is_optimum", "payoff_zero_sum_value=0.5"]}


def _claim4(out_dir: Path) -> dict:
    import verify_claim4_closed_form as C4
    rc = C4.main()
    summary_path = OUT / "claim4_closed_form_summary.json"
    data = json.loads(summary_path.read_text())
    return {"passed": bool(data.get("claim4_verified")), "rc": rc,
            "results_sha256": data.get("results_sha256"),
            "cases": len(data.get("cases", [])),
            "factors": data.get("factor_sizes")}


def _claim1(out_dir: Path) -> dict:
    import claim1_formulation as C1
    return C1.main(str(out_dir))


def _claim3(out_dir: Path) -> dict:
    import claim3_minimax as C3
    return C3.main(str(out_dir))


def _claim2(out_dir: Path) -> dict:
    import claim2_delta_method as C2
    return C2.main(str(out_dir))


def _claim5(out_dir: Path) -> dict:
    import claim5_simulation as C5
    return C5.main(str(out_dir))


def _claim6(out_dir: Path) -> dict:
    import claim6_election as C6
    return C6.main(str(out_dir))


# Registry: (claim_id, title, verifier_callable, full_credit_when_pass).
# Children append entries here (committed code change on the child branch).
CLAIMS = [
    ("core", "Core model fidelity (Q==MC, closed-form optimum, zero-sum game)", _core_smoke, False),
    ("claim4", "Claim 4: Proposition 1 closed-form pi*=C^-1B (exact arithmetic)", _claim4, True),
    ("claim1", "Claim 1: stochastic-policy formulation Q(pi) (Eq 1-2), 5-20 factors", _claim1, True),
    ("claim3", "Claim 3: zero-sum minimax equilibrium via von Neumann (LP, 5-10 factors)", _claim3, True),
    ("claim2", "Claim 2: Delta method (fitted model) + asymptotic CI coverage", _claim2, True),
    ("claim5", "Claim 5: simulation RMSE convergence + adversarial CI coverage", _claim5, True),
    ("claim6", "Claim 6: 2016 election application (real Ono & Burden conjoint data)", _claim6, True),
]


def main() -> int:
    t0 = time.time()
    results = {}
    print("=" * 78)
    print(f"CUMULATIVE VERIFICATION  paper={PAPER}  arxiv={ARXIV}")
    print(f"source={AR5IV}  sha256={AR5IV_SHA256}")
    print("=" * 78)
    for cid, title, fn, full in CLAIMS:
        print(f"\n--- {cid}: {title}")
        try:
            res = fn(OUT)
            res.setdefault("title", title)
            res["full_credit"] = bool(full and res.get("passed"))
            results[cid] = res
            tag = "PASS" if res.get("passed") else "FAIL"
            print(f"    [{tag}] {cid}: {res}")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            results[cid] = {"passed": False, "title": title, "error": str(e), "full_credit": False}
            print(f"    [FAIL] {cid}: {e}")

    full_credit = [cid for cid, r in results.items() if r.get("full_credit")]
    all_pass = all(r.get("passed") for r in results.values())
    verdict = {
        "paper": PAPER, "arxiv": ARXIV, "source_url": AR5IV, "source_sha256": AR5IV_SHA256,
        "run_command": "bash repro/src/run.sh",
        "claims": results,
        "full_credit_claims": full_credit,
        "n_full_credit": len(full_credit),
        "all_pass": all_pass,
        "elapsed_s": round(time.time() - t0, 2),
    }
    (OUT / "verdict_all.json").write_text(json.dumps(verdict, indent=2) + "\n")
    print("\n" + "=" * 78)
    print(f"VERDICT: all_pass={all_pass}  full_credit_claims={full_credit}  ({len(full_credit)} accepted)")
    print(f"elapsed={verdict['elapsed_s']}s  wrote {OUT/'verdict_all.json'}")
    print("=" * 78)
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
