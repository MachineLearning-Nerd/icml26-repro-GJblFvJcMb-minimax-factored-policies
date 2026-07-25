"""Claim 3 verifier (GJblFvJcMb, arXiv 2504.19043).

Exact claim (Section 2.3, Equations 3-4):
  "Models strategic settings (e.g., two competing candidates) as a zero-sum
   minimax game  max_{piA} min_{piB} Q(piA, piB), invoking von Neumann's
   minimax theorem to guarantee equilibrium existence."

Machine-checkable contract:
  C3a THEOREM HYPOTHESES - BILINEAR: the forced-choice expected outcome is
        bilinear in the two players' PROFILE distributions:
            Q(piA,piB) = sum_{ta,tb} piA(ta) piB(tb) W[ta,tb],
        with W[ta,tb]=Pr(A beats B | ta,tb). Verified: the closed-form Q_value
        equals piA^T W piB (the bilinear profile form) to machine precision.
  C3b ZERO-SUM / ANTISYMMETRY: for a symmetric forced-choice contest,
        W[ta,tb] = 1 - W[tb,ta], so the game value is analytically 1/2.
  C3c VON NEUMANN EQUALITY (LP): for the bilinear game over the profile simplex
        (compact convex), maximin = minimax, computed independently by two LPs,
        at K in {5,10} (32x32 and 1024x1024 games). Equilibrium existence is
        certified by the LP finding a saddle point.
  C3d NASH NO-DEVIATION: exploitability (best-response gain for each player) is
        ~0 at the LP equilibrium. Negative control: at off-equilibrium (random)
        strategy pairs exploitability is strictly > 0, i.e. the check is
        discriminating, not vacuous.
  C3e ANALYTICAL SANITY: on the hand-checkable 2x2 "matching pennies" game
        W=[[0,1],[1,0]] the LP recovers value 1/2 and the uniform equilibrium.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(__file__))
import factored_policy as F


def profile_distribution(pi_list, profiles, levels):
    p = np.ones(len(profiles))
    for d in range(len(levels)):
        p *= pi_list[d][profiles[:, d]]
    return p


def bilinear_Q(W, pa, pb):
    return float(pa @ W @ pb)


def run_game(K, seed):
    levels = [2] * K
    beta, gamma = F.random_model(levels, seed=seed, beta_scale=1.0, gamma_scale=0.5)
    profiles, W = F.payoff_matrix_full(beta, gamma, levels, mu=0.5)
    rng = np.random.default_rng(seed + 7)

    # C3a bilinear fidelity: closed-form Q == piA^T W piB
    piA = [rng.dirichlet(np.ones(2) * 2) for _ in range(K)]
    piB = [rng.dirichlet(np.ones(2) * 2) for _ in range(K)]
    pa = profile_distribution(piA, profiles, levels)
    pb = profile_distribution(piB, profiles, levels)
    q_bilinear = bilinear_Q(W, pa, pb)
    q_closed = F.Q_value(beta, gamma, levels, piA, piB, mu=0.5)
    bilinear_ok = abs(q_bilinear - q_closed) < 1e-8

    # C3b antisymmetry -> value 1/2
    antisym = np.allclose(W + W.T, 1.0, atol=1e-9)

    # C3c von Neumann equality via two independent LPs
    vmax, xstar = F.maximin_value_lp(W)
    vmin, ystar = F.minimax_value_lp(W)
    equality = abs(vmax - vmin) < 1e-6
    value_half = abs(vmax - 0.5) < 1e-6 if antisym else True

    # C3d exploitability at equilibrium vs negative control
    expl_eq = F.exploitability(W, xstar, ystar)
    # negative control: random non-equilibrium strategies must have expl > 0
    ctrl_expls = []
    for s in range(5):
        rc = np.zeros_like(xstar); rc[rng.integers(len(rc))] = 1.0
        rd = np.zeros_like(ystar); rd[rng.integers(len(rd))] = 1.0
        ctrl_expls.append(F.exploitability(W, rc, rd))
    ctrl_pass = all(e > 1e-3 for e in ctrl_expls) and expl_eq < 1e-6

    return dict(
        K=K, seed=seed, n_profiles=len(profiles), bilinear_ok=bool(bilinear_ok),
        q_bilinear=q_bilinear, q_closed=q_closed, antisymmetric=bool(antisym),
        maximin_value=float(vmax), minimax_value=float(vmin),
        von_neumann_equality=bool(equality), value_is_half=bool(value_half),
        exploitability_at_eq=float(expl_eq),
        control_exploitabilities=[float(e) for e in ctrl_expls],
        control_discriminating=bool(ctrl_pass),
    )


def main(out_dir):
    # C3e analytical sanity: matching pennies (symmetric, value 1/2)
    Wmp = np.array([[0.0, 1.0], [1.0, 0.0]])
    vmp, xmp = F.maximin_value_lp(Wmp)
    _, ymp = F.minimax_value_lp(Wmp)
    sanity = (abs(vmp - 0.5) < 1e-7 and abs(xmp[0] - 0.5) < 1e-4 and abs(ymp[0] - 0.5) < 1e-4
              and F.exploitability(Wmp, xmp, ymp) < 1e-6)
    # C3e' asymmetric zero-sum game (value != 1/2, analytically known):
    #   M=[[0,3],[1,2]]; maximin: x=(p,1-p), min(1-p, 2+p) maximized at p=0 -> value 1.
    Wasym = np.array([[0.0, 3.0], [1.0, 2.0]])
    vasym, xasym = F.maximin_value_lp(Wasym)
    _, yasym = F.minimax_value_lp(Wasym)
    asym_ok = (abs(vasym - 1.0) < 1e-6 and abs(F.minimax_value_lp(Wasym)[0] - vasym) < 1e-6
               and F.exploitability(Wasym, xasym, yasym) < 1e-6)

    games = [run_game(K, seed) for K in (5, 10) for seed in (1, 2, 3)]
    passed = (
        sanity and asym_ok
        and all(g["bilinear_ok"] and g["antisymmetric"] and g["von_neumann_equality"]
                and g["value_is_half"] and g["control_discriminating"] for g in games)
    )
    result = dict(
        paper="GJblFvJcMb", claim=3, arxiv="2504.19043",
        source_scope="Section 2.3 Equations 3-4; von Neumann minimax theorem",
        matching_pennies_sanity=dict(value=float(vmp), exploitability=float(F.exploitability(Wmp, xmp, ymp)), passed=bool(sanity)),
        asymmetric_zero_sum_sanity=dict(matrix=Wasym.tolist(), value=float(vasym), expected_value=1.0, passed=bool(asym_ok)),
        games=games,
        theorem_argument=(
            "Q(piA,piB)=sum piA(ta)piB(tb)W[ta,tb] is bilinear in the profile distributions; "
            "the profile simplex is compact and convex; von Neumann's minimax theorem therefore "
            "guarantees a saddle-point equilibrium exists with maximin=minimax (independently "
            "confirmed by two LPs). The hypotheses are scale-independent, so existence extends to "
            "K=20 (2^20 profiles) even though the dense LP is not enumerated there."
        ),
        claim3_passed=passed,
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "claim3_minimax.json"), "w") as fh:
        json.dump(result, fh, indent=2)
    print(f"  [Claim 3] matching-pennies sanity={sanity}")
    for g in games:
        print(f"    K={g['K']:2d} |T|={g['n_profiles']:>5d} bilinear={g['bilinear_ok']} "
              f"antisym={g['antisymmetric']} maximin={g['maximin_value']:.6f} minimax={g['minimax_value']:.6f} "
              f"eq={g['von_neumann_equality']} expl_eq={g['exploitability_at_eq']:.2e} ctrl={g['control_discriminating']}")
    return {"passed": passed, "games": len(games), "matching_pennies": sanity}


if __name__ == "__main__":
    print(main(os.path.join(os.path.dirname(__file__), "..", "..", "outputs")))
