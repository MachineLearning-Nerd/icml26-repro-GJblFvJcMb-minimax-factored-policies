#!/usr/bin/env python3
"""Exact audit of GJblFvJcMb Claim 4 / Proposition 1."""

from __future__ import annotations

from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import random


PAPER = "GJblFvJcMb"
ARXIV = "2504.19043"
AR5IV_URL = "https://ar5iv.labs.arxiv.org/html/2504.19043"
AR5IV_SHA256 = "8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde"
OFFICIAL_REPO = "https://github.com/cjerzak/strategize-software"
OFFICIAL_COMMIT = "03f14c5fa4cf48ba27e3a647dc14fd750f660698"
FACTOR_SIZES = (5, 10, 20)
TRIALS_PER_SIZE = 4


def fstr(x: F) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def parse_fraction(value: str) -> F:
    return F(value)


def matvec(a: list[list[F]], x: list[F]) -> list[F]:
    return [sum((v * w for v, w in zip(row, x)), F(0)) for row in a]


def quadratic(a: list[list[F]], x: list[F]) -> F:
    return sum((x[i] * a[i][j] * x[j] for i in range(len(x)) for j in range(len(x))), F(0))


def solve_exact(a: list[list[F]], b: list[F]) -> list[F]:
    n = len(b)
    aug = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = next((row for row in range(col, n) if aug[row][col]), None)
        if pivot is None:
            raise RuntimeError("singular source system")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        aug[col] = [value / scale for value in aug[col]]
        for row in range(n):
            if row == col or not aug[row][col]:
                continue
            scale = aug[row][col]
            aug[row] = [x - scale * y for x, y in zip(aug[row], aug[col])]
    return [aug[i][-1] for i in range(n)]


def index_groups(levels: list[int]) -> tuple[list[list[int]], list[int]]:
    groups: list[list[int]] = []
    factor_of: list[int] = []
    cursor = 0
    for factor, level_count in enumerate(levels):
        group = list(range(cursor, cursor + level_count - 1))
        groups.append(group)
        factor_of.extend([factor] * len(group))
        cursor += len(group)
    return groups, factor_of


def source_system(
    groups: list[list[int]],
    factor_of: list[int],
    beta: list[F],
    gamma: list[list[F]],
    p: list[F],
    lam: F,
) -> tuple[list[list[F]], list[F]]:
    """Transcribe Proposition 1's displayed C and B entries."""
    n = len(beta)
    c = [[F(0) for _ in range(n)] for _ in range(n)]
    b = [F(0) for _ in range(n)]
    for i in range(n):
        group = groups[factor_of[i]]
        b[i] = -beta[i] - 4 * lam * p[i] - 2 * lam * sum((p[j] for j in group if j != i), F(0))
        for j in range(n):
            if i == j:
                c[i][j] = -4 * lam
            elif factor_of[i] == factor_of[j]:
                c[i][j] = -2 * lam
            else:
                c[i][j] = gamma[i][j]
    return c, b


def differentiated_system(
    groups: list[list[int]],
    beta: list[F],
    gamma: list[list[F]],
    p: list[F],
    lam: F,
) -> tuple[list[list[F]], list[F]]:
    """Independently differentiate Q(pi)-lambda||pi-p||^2."""
    n = len(beta)
    hessian = [row[:] for row in gamma]
    gradient_constant = beta[:]
    for group in groups:
        p_sum = sum((p[i] for i in group), F(0))
        for i in group:
            gradient_constant[i] += 2 * lam * (p[i] + p_sum)
            for j in group:
                hessian[i][j] -= 2 * lam * (F(1) + (F(1) if i == j else F(0)))
    return hessian, [-value for value in gradient_constant]


def objective(
    x: list[F], groups: list[list[int]], beta: list[F], gamma: list[list[F]], p: list[F], lam: F
) -> F:
    value = sum((beta[i] * x[i] for i in range(len(x))), F(0))
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            value += gamma[i][j] * x[i] * x[j]
    for group in groups:
        delta = [x[i] - p[i] for i in group]
        value -= lam * (sum((v * v for v in delta), F(0)) + sum(delta, F(0)) ** 2)
    return value


def full_probabilities(x: list[F], groups: list[list[int]]) -> list[F]:
    values: list[F] = []
    for group in groups:
        free = [x[i] for i in group]
        values.extend(free + [F(1) - sum(free, F(0))])
    return values


def run_case(factors: int, trial: int) -> dict[str, object]:
    rng = random.Random(20260722 + 100 * factors + trial)
    levels = [2 + ((factor + trial) % 3) for factor in range(factors)]
    groups, factor_of = index_groups(levels)
    n = len(factor_of)
    p = [F(1, levels[factor_of[i]]) for i in range(n)]
    beta = [F(rng.randint(-5, 5), 10) for _ in range(n)]
    gamma = [[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if factor_of[i] != factor_of[j]:
                gamma[i][j] = gamma[j][i] = F(rng.randint(-3, 3), 20)
    row_bound = max(sum((abs(value) for value in row), F(0)) for row in gamma)
    lam = row_bound + 1

    for _ in range(8):
        c, b = source_system(groups, factor_of, beta, gamma, p, lam)
        hessian, independent_b = differentiated_system(groups, beta, gamma, p, lam)
        solution = solve_exact(c, b)
        probabilities = full_probabilities(solution, groups)
        if min(probabilities) > 0:
            break
        lam *= 2
    else:
        raise RuntimeError("failed to obtain an interior large-lambda solution")

    coefficient_match = c == hessian and b == independent_b
    residual = [left - right for left, right in zip(matvec(c, solution), b)]
    symmetric = all(c[i][j] == c[j][i] for i in range(n) for j in range(n))
    negativity_margin = 2 * lam - row_bound

    test_points: list[list[F]] = [p]
    for numerator in (1, 2, 3, 4):
        weight = F(numerator, 5)
        test_points.append([weight * a + (1 - weight) * q for a, q in zip(solution, p)])
    gaps: list[F] = []
    for point in test_points:
        delta = [x - y for x, y in zip(point, solution)]
        direct_gap = objective(solution, groups, beta, gamma, p, lam) - objective(point, groups, beta, gamma, p, lam)
        identity_gap = -quadratic(c, delta) / 2
        if direct_gap != identity_gap:
            raise RuntimeError("quadratic global-optimum identity failed")
        gaps.append(direct_gap)

    passed = bool(
        coefficient_match
        and not any(residual)
        and symmetric
        and negativity_margin > 0
        and min(probabilities) > 0
        and all(gap > 0 for gap in gaps)
    )
    return {
        "factors": factors,
        "trial": trial,
        "levels": levels,
        "free_variables": n,
        "lambda": fstr(lam),
        "interaction_abs_row_bound": fstr(row_bound),
        "negative_definite_margin": fstr(negativity_margin),
        "minimum_full_probability": fstr(min(probabilities)),
        "coefficient_match": coefficient_match,
        "stationarity_residual_zero": not any(residual),
        "hessian_symmetric": symmetric,
        "global_identity_checks": len(gaps),
        "minimum_objective_gap": fstr(min(gaps)),
        "passed": passed,
    }


def main() -> int:
    cases = [run_case(factors, trial) for factors in FACTOR_SIZES for trial in range(TRIALS_PER_SIZE)]
    result: dict[str, object] = {
        "paper": PAPER,
        "claim": 4,
        "arxiv_id": ARXIV,
        "paper_source_url": AR5IV_URL,
        "paper_source_sha256": AR5IV_SHA256,
        "paper_source_scope": "Section 2.2 Proposition 1 and Appendix I.0.2",
        "official_repository": OFFICIAL_REPO,
        "official_commit": OFFICIAL_COMMIT,
        "factor_sizes": list(FACTOR_SIZES),
        "trials_per_size": TRIALS_PER_SIZE,
        "cases": cases,
        "universal_certificate": {
            "source_system_equals_differentiated_system": all(bool(case["coefficient_match"]) for case in cases),
            "large_lambda_bound": "C=G-2lambda*blockdiag(I+11T); 2lambda>max_abs_interaction_row_sum",
            "global_optimum_identity": "O(pi*)-O(x)=-0.5*(x-pi*)T*C*(x-pi*)",
            "all_cases_passed": all(bool(case["passed"]) for case in cases),
        },
        "claim4_verified": all(bool(case["passed"]) for case in cases),
    }
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    result["results_sha256"] = digest
    output = Path(__file__).resolve().parents[2] / "outputs" / "claim4_closed_form_summary.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    print("paper=GJblFvJcMb claim=4 proposition=1")
    print("source=ar5iv:2504.19043 Section-2.2 + Appendix-I.0.2")
    print(f"protocol=exact-rational factors={list(FACTOR_SIZES)} trials-per-size={TRIALS_PER_SIZE} cases={len(cases)}")
    for factors in FACTOR_SIZES:
        selected = [case for case in cases if case["factors"] == factors]
        variable_counts = [int(case["free_variables"]) for case in selected]
        print(
            f"factors={factors} cases={len(selected)} free-vars={min(variable_counts)}..{max(variable_counts)} "
            f"coefficients=exact stationarity=exact global-gaps={sum(int(case['global_identity_checks']) for case in selected)} pass={all(bool(case['passed']) for case in selected)}"
        )
    print("certificate=C matches independent derivative; 2lambda exceeds interaction row bound; exact quadratic identity proves unique global maximum")
    print(f"verdict={'supports' if result['claim4_verified'] else 'inconclusive'}")
    print("RESULTS_SHA256=" + digest)
    return 0 if result["claim4_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
