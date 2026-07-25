"""Quick exploration for Claim 6: fit the forced-choice outcome model on the real
Ono & Burden (2019) data and compare average-case vs adversarial Q values."""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import factored_policy as F

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "data", "POBE_R_data.tab")
FACTORS = ["Sex", "Age", "Family", "Race", "Experience in public office",
           "Salient personal characteristics", "Party affiliation",
           "Policy area of expertise", "Position on national security",
           "Position on immigrants", "Position on abortion",
           "Position on government deficit", "Favorability rating among the public"]


def load_pairs():
    df = pd.read_csv(DATA, sep="\t")
    df = df.sort_values(["respondentIndex", "task", "profile"]).reset_index(drop=True)
    g = df.groupby(["respondentIndex", "task"])
    a = g.nth(0); b = g.nth(1)
    # outcome: 1 if profile a (profile=1, the first) was selected
    Y = a["selected"].values.astype(float)
    # encode levels per factor (sorted; last = baseline)
    enc = {}
    A = np.zeros((len(a), len(FACTORS)), dtype=int)
    B = np.zeros((len(b), len(FACTORS)), dtype=int)
    for d, f in enumerate(FACTORS):
        cats = sorted(df[f].dropna().unique().tolist())
        m = {c: i for i, c in enumerate(cats)}
        enc[d] = cats
        A[:, d] = a[f].map(m).values
        B[:, d] = b[f].map(m).values
    levels = [len(enc[d]) for d in range(len(FACTORS))]
    return Y, A, B, levels, enc


def fit_diff_model(Y, A, B, levels, interactions=True):
    n = len(Y)
    cols = [np.ones(n)]
    spec = []
    for d in range(len(levels)):
        for l in range(levels[d] - 1):
            cols.append((A[:, d] == l).astype(float) - (B[:, d] == l).astype(float))
            spec.append(("beta", d, l))
    if interactions:
        for d1 in range(len(levels)):
            for d2 in range(d1 + 1, len(levels)):
                for i in range(levels[d1] - 1):
                    for j in range(levels[d2] - 1):
                        ca = ((A[:, d1] == i) & (A[:, d2] == j)).astype(float)
                        cb = ((B[:, d1] == i) & (B[:, d2] == j)).astype(float)
                        cols.append(ca - cb)
                        spec.append(("gamma", (d1, d2), i, j))
    X = np.column_stack(cols)
    XtX = X.T @ X
    theta = np.linalg.solve(XtX, X.T @ Y)
    resid = Y - X @ theta
    sigma2 = resid @ resid / (n - X.shape[1])
    mu = theta[0]
    return theta[1:], spec, mu, sigma2, X, n


def theta_to_bg(theta, spec, levels):
    beta = [np.zeros(L - 1) for L in levels]
    gamma = {}
    for d1 in range(len(levels)):
        for d2 in range(d1 + 1, len(levels)):
            gamma[(d1, d2)] = np.zeros((levels[d1] - 1, levels[d2] - 1))
    for k, p in enumerate(spec):
        if p[0] == "beta":
            beta[p[1]][p[2]] = theta[k]
        else:
            gamma[p[1]][p[2], p[3]] = theta[k]
    return beta, gamma


if __name__ == "__main__":
    Y, A, B, levels, enc = load_pairs()
    print("n pairs:", len(Y), "outcome rate:", round(Y.mean(), 4))
    print("levels:", levels, "sum(L-1):", sum(L - 1 for L in levels))
    theta, spec, mu, sigma2, X, n = fit_diff_model(Y, A, B, levels, interactions=True)
    print(f"intercept mu={mu:.4f}  sigma2={sigma2:.4f}  n_params={len(spec)}")
    beta, gamma = theta_to_bg(theta, spec, levels)
    # average-case optimal against uniform opponent
    p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    lam = 1.0
    x_avg = F.closed_form_policy(beta, gamma, levels, lam, p_free)
    pi_avg = F.free_to_policy(x_avg, levels)
    uniform = F.uniform_policy(levels)
    Q_avg = F.Q_value(beta, gamma, levels, pi_avg, uniform, mu=mu)
    print(f"Q_avg (avg-case optimized vs uniform, lam={lam}) = {Q_avg:.4f}")
    # adversarial: symmetric minimax -> value = mu (both play same optimal); compute Q(pi*,pi*)
    Q_adv_sym = F.Q_value(beta, gamma, levels, pi_avg, pi_avg, mu=mu)
    print(f"Q_adv (symmetric minimax, pi_A=pi_B=pi*) = {Q_adv_sym:.4f}  (== intercept mu)")
    # also: max g gain
    print(f"|Q_avg - 0.5|={abs(Q_avg-0.5):.4f}  |Q_adv - 0.5|={abs(Q_adv_sym-0.5):.4f}")
