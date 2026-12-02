"""Independent exact axis costs and simulation helpers for S3."""
import itertools
from functools import lru_cache
import numpy as np

RULES = ("VD", "MF", "BC", "MS", "FT")


@lru_cache(None)
def geometry(m):
    axes = np.array([p for p in itertools.permutations(range(m)) if p[0] < p[-1]], dtype=np.int8)
    ballots = np.arange(1, 1 << m, dtype=np.int16)
    costs = np.zeros((5, len(ballots), len(axes)), dtype=np.int16)
    trip = np.array(list(itertools.combinations(range(m), 3)), dtype=np.int8)
    tt = axes[:, trip]
    for ai, ax in enumerate(axes):
        for bi, ballot in enumerate(ballots):
            approved = [j for j, c in enumerate(ax) if (ballot >> int(c)) & 1]
            lo, hi = approved[0], approved[-1]
            bc = sum(not ((ballot >> int(ax[j])) & 1) for j in range(lo, hi + 1))
            costs[0, bi, ai] = int(bc > 0)
            costs[1, bi, ai] = min(
                sum(j < x or j > y for j in approved)
                + sum(not ((ballot >> int(ax[j])) & 1) for j in range(x + 1, y))
                for x in approved for y in approved if x <= y
            )
            costs[2, bi, ai] = bc
            costs[3, bi, ai] = sum(
                min(sum(j < z for j in approved), sum(j > z for j in approved))
                for z in range(m) if not ((ballot >> int(ax[z])) & 1)
            )
            costs[4, bi, ai] = sum(
                ((ballot >> int(ax[x])) & 1) * (1 - ((ballot >> int(ax[z])) & 1))
                * ((ballot >> int(ax[y])) & 1)
                for x, z, y in trip
            )
    return axes, ballots, costs, tt


def axis_costs(X):
    m = X.shape[1]
    axes, ballots, lookup, tt = geometry(m)
    powers = 1 << np.arange(m)
    ids = X.astype(np.int16) @ powers
    counts = np.bincount(ids, minlength=1 << m)[1:].astype(np.float64)
    raw = np.einsum("b,rba->ra", counts, lookup, optimize=True)
    n = len(X)
    p = X.mean(axis=0)
    e = n * p[tt[:, :, 0]] * (1 - p[tt[:, :, 1]]) * p[tt[:, :, 2]]
    den = e.sum(axis=1)
    h = np.divide(raw[4], den, out=np.zeros(len(axes)), where=den > 1e-12)
    return np.vstack((raw, h))


def brute_cost(ballot, axis):
    m = len(axis)
    a = [j for j, c in enumerate(axis) if ballot[c]]
    if not a:
        return (0, 0, 0, 0, 0)
    bc = sum(not ballot[axis[z]] for z in range(a[0], a[-1] + 1))
    mf = min(sum(j < x or j > y for j in a) + sum(not ballot[axis[z]] for z in range(x + 1, y))
             for x in a for y in a if x <= y)
    ms = sum(min(sum(j < z for j in a), sum(j > z for j in a)) for z in range(m) if not ballot[axis[z]])
    ft = sum(ballot[axis[x]] * (1 - ballot[axis[z]]) * ballot[axis[y]]
             for x, z, y in itertools.combinations(range(m), 3))
    return (int(bc > 0), mf, bc, ms, ft)


def best(cost):
    return np.flatnonzero(np.isclose(cost, cost.min(), atol=1e-9, rtol=1e-12))


def error_scores(scores, truth, tie_atol=1e-10):
    # Each equal score contributes half an inversion before the direction minimum.
    # A small absolute tolerance prevents roundoff from ordering symmetric scores.
    delta = scores[np.array(truth)]
    d = sum(.5 if abs(delta[i] - delta[j]) <= tie_atol
            else 1.0 if delta[i] > delta[j] else 0.0
            for i in range(len(truth)) for j in range(i + 1, len(truth)))
    return min(d, len(truth) * (len(truth) - 1) / 2 - d)


def axis_errors(axes, truth=None):
    truth = list(range(axes.shape[1])) if truth is None else list(truth)
    return np.array([error_scores(np.argsort(ax), truth) for ax in axes])


def spectral_scores(X, empty_mean=False):
    m = X.shape[1]
    Y = X.astype(float)
    C = np.cov(Y, rowvar=False)
    sd = np.sqrt(np.maximum(np.diag(C), 1e-9))
    R = C / np.outer(sd, sd)
    def top(M):
        _, V = np.linalg.eigh(M)
        s = V[:, -1]
        if empty_mean and np.any(Y.sum(0) == 0):
            ok = Y.sum(0) > 0
            s[~ok] = s[ok].mean()
        return s
    scores = {"PCAcov": top(C), "PCAcor": top(R)}
    r = Y.sum(1, keepdims=True)
    c0 = Y.sum(0, keepdims=True)
    c = np.maximum(c0, 1e-9)
    N = Y.sum()
    Z = (Y / N - r * c / N**2) / np.sqrt(r * c / N**2)
    _, _, Vt = np.linalg.svd(Z, full_matrices=False)
    ca = Vt[0] / np.sqrt(c[0] / N)
    if empty_mean and np.any(c0 == 0):
        ok = c0[0] > 0
        ca[~ok] = ca[ok].mean()
    scores["CA"] = ca
    return scores


def gen_m1(rng, n, spread, slope, voter="uniform"):
    m = 7
    pc = np.sort(rng.random(m))
    if voter == "normal":
        v = np.clip(rng.normal(.5, .2, n), 0, 1)
    elif voter == "bimodal":
        v = np.clip(rng.normal(np.where(rng.random(n) < .5, .25, .75), .1), 0, 1)
    else:
        v = rng.random(n)
    val = rng.normal(0, spread, m)
    prob = 1 / (1 + np.exp(slope * (abs(v[:, None] - pc) - .25) - val))
    X = (rng.random((n, m)) < prob).astype(np.int8)
    return X[X.sum(1) > 0]


def gen_m2(rng, name, n=100):
    m = 7
    pc = np.sort(rng.random(m)); v = rng.random(n)
    if name.startswith("euclid_"):
        radius = rng.uniform(.1, .35, n)
        X = (abs(v[:, None] - pc) <= radius[:, None]).astype(np.int8)
        X ^= (rng.random(X.shape) < float(name.split("_")[1])).astype(np.int8)
    elif name == "logit":
        X = (rng.random((n, m)) < 1 / (1 + np.exp(12 * (abs(v[:, None] - pc) - .2)))).astype(np.int8)
    elif name == "valence":
        val = rng.normal(0, 1.2, m)
        X = (rng.random((n, m)) < 1 / (1 + np.exp(10 * (abs(v[:, None] - pc) - .25) - val))).astype(np.int8)
    else:
        raise ValueError(name)
    return X[X.sum(1) > 0]
