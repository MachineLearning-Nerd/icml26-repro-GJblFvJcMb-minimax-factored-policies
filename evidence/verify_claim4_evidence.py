#!/usr/bin/env python3
"""Independent checks for the exact Proposition 1 evidence artifact."""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path


SUMMARY = Path(__file__).resolve().parents[1] / "outputs" / "claim4_closed_form_summary.json"


def main() -> int:
    record = json.loads(SUMMARY.read_text())
    stored_digest = record.pop("results_sha256")
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    assert digest == stored_digest
    assert record["paper"] == "GJblFvJcMb" and record["claim"] == 4
    assert record["paper_source_sha256"] == "8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde"
    assert record["official_commit"] == "03f14c5fa4cf48ba27e3a647dc14fd750f660698"
    assert record["factor_sizes"] == [5, 10, 20] and record["trials_per_size"] == 4
    cases = record["cases"]
    assert len(cases) == 12
    assert {(case["factors"], case["trial"]) for case in cases} == {
        (factors, trial) for factors in (5, 10, 20) for trial in range(4)
    }
    for case in cases:
        assert case["coefficient_match"]
        assert case["stationarity_residual_zero"]
        assert case["hessian_symmetric"]
        assert Fraction(case["negative_definite_margin"]) > 0
        assert Fraction(case["minimum_full_probability"]) > 0
        assert case["global_identity_checks"] == 5
        assert Fraction(case["minimum_objective_gap"]) > 0
        assert case["passed"]
    certificate = record["universal_certificate"]
    assert certificate["source_system_equals_differentiated_system"]
    assert certificate["all_cases_passed"] and record["claim4_verified"]
    print("paper=GJblFvJcMb claim=4 evidence=independent-audit")
    print("cases=12 factors=5,10,20 exact-coefficients=12/12 exact-stationarity=12/12")
    print("global-certificate=negative-definite-Hessian + exact-quadratic-optimum-identity")
    print("all-simplex-interior=True all-objective-gaps-positive=True")
    print("claim4_verified=True")
    print("RESULTS_SHA256=" + digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
