# Concept & Architecture by OHCSEOK · 2026
"""Staged two-directional exploration, verified on held-out orders.

Usage: python explore.py [seed] [--control]
"""
import itertools
import sys

import numpy as np
from scipy import stats

from generate import DIMS, NAMES, SHAPE, generate

KEEP = 24              # groups expanded per level and direction
SAMPLE = 0.30          # share of 3- and 4-dimension combinations examined regardless
CANDIDATE_Z = 2.0      # exploration-half signal needed to become a candidate
MIN_ORDERS = 30        # per period, in the half being tested
FDR = 0.05
MEASURES = ("margin rate", "revenue")


def all_combinations():
    combos = []
    for k in range(1, len(NAMES) + 1):
        for axes in itertools.combinations(range(len(NAMES)), k):
            for values in itertools.product(*(range(SHAPE[a]) for a in axes)):
                combos.append(tuple(zip(axes, values)))
    return combos


COMBOS = all_combinations()
LEVEL = np.array([len(c) for c in COMBOS])
INDEX = {c: i for i, c in enumerate(COMBOS)}
GRID = np.indices(SHAPE).reshape(len(SHAPE), -1)
MEMBER = np.array([np.all([GRID[a] == v for a, v in c], axis=0) for c in COMBOS])
CHILDREN = [
    [INDEX[tuple(sorted(c + ((a, v),)))]
     for a in range(len(SHAPE)) if a not in dict(c) for v in range(SHAPE[a])]
    for c in COMBOS
]


def label(i):
    return " x ".join(DIMS[NAMES[a]][v] for a, v in COMBOS[i])


def aggregate(orders, use):
    """Per period and cell: orders, revenue, profit, and their second moments."""
    key = orders.period[use] * MEMBER.shape[1] + orders.cell[use]
    rev = orders.revenue[use].astype(float)
    pro = rev - orders.cost[use]
    columns = (np.ones_like(rev), rev, pro, rev * rev, rev * pro, pro * pro)
    size = 2 * MEMBER.shape[1]
    return np.stack([np.bincount(key, c, size) for c in columns], -1).reshape(2, -1, 6)


def change(total):
    """Change between periods, its variance and order counts. total: (2, ..., 6)."""
    n, r, p, rr, rp, pp = np.moveaxis(total, -1, 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        rate = p / r
        var_rate = (pp - 2 * rate * rp + rate**2 * rr) / r**2
        margin = rate[1] - rate[0], var_rate[0] + var_rate[1]
        revenue = np.log(r[1] / r[0]), (rr / r**2).sum(0)
    return {"margin rate": margin, "revenue": revenue}, n


def compare(group, other, measure):
    """Difference between two groups' changes, with a two-sided p-value."""
    a, na = change(group)
    b, nb = change(other)
    with np.errstate(divide="ignore", invalid="ignore"):
        diff = a[measure][0] - b[measure][0]
        z = diff / np.sqrt(a[measure][1] + b[measure][1])
    enough = (np.minimum(na.min(0), nb.min(0)) >= MIN_ORDERS) & np.isfinite(z)
    z = np.where(enough, z, 0.0)
    df = np.maximum(np.minimum(na.sum(0), nb.sum(0)) - 2, 1)
    return np.where(enough, diff, 0.0), z, np.where(enough, 2 * stats.t.sf(np.abs(z), df), 1.0)


def against_rest(cells):
    group = np.einsum("gc,pck->pgk", MEMBER.astype(float), cells)
    rest = cells.sum(1, keepdims=True) - group
    return group, {m: compare(group, rest, m) for m in MEASURES}


def excess_contribution(group, cells):
    """Revenue change beyond what the group's earlier share would predict."""
    before, after = group[0, :, 1], group[1, :, 1]
    t0, t1 = cells[:, :, 1].sum(1)
    return after - before * t1 / t0


def staged_search(tests, excess, rng):
    """Indexes considered: all 1- and 2-dimension combinations, then guided expansion.

    This narrows the search scope, not the computation: `tests` already covers every combination.
    """
    examined = set(np.flatnonzero(LEVEL <= 2))
    for level in (3, 4):
        pool = np.flatnonzero(LEVEL == level)
        examined.update(rng.choice(pool, int(len(pool) * SAMPLE), replace=False))
    for level in (2, 3):
        here = np.array(sorted(i for i in examined if LEVEL[i] == level))
        for score in (np.abs(excess[here]), np.abs(tests["margin rate"][1][here])):
            for i in here[np.argsort(-score, kind="stable")[:KEEP]]:
                examined.update(CHILDREN[i])
    return np.array(sorted(examined))


def benjamini_hochberg(p):
    """Largest p-value that may be accepted, or -1 when none may."""
    ordered = np.sort(p)
    ok = np.flatnonzero(ordered <= FDR * np.arange(1, len(p) + 1) / max(len(p), 1))
    return ordered[ok[-1]] if len(ok) else -1.0


def remove_explained(found, cells, cutoff):
    """Keep a finding only if it survives without the cells of stronger findings."""
    kept = []
    for measure in MEASURES:
        mine = sorted((f for f in found if f["measure"] == measure), key=lambda f: -abs(f["z"]))
        taken = []
        for f in mine:
            inside = MEMBER[f["combo"]]
            parents = [t for t in taken if not (inside & ~MEMBER[t]).any()]
            scope = np.ones(MEMBER.shape[1], bool)
            if parents:      # narrower finding: compare inside the closest broader one
                scope = MEMBER[min(parents, key=lambda t: MEMBER[t].sum())].copy()
            for t in taken:
                if t not in parents:
                    scope &= ~MEMBER[t]
            group = cells[:, inside & scope].sum(1)
            other = cells[:, ~inside & scope].sum(1)
            diff, _, p = compare(group, other, measure)
            if p <= cutoff and np.sign(diff) == np.sign(f["difference"]):
                taken.append(f["combo"])
                kept.append(f)
    return kept


def explore(orders, seed, exhaustive=False):
    split, sampling = np.random.default_rng([seed, 99]).spawn(2)
    first = split.random(len(orders.cell)) < 0.5
    explore_cells, verify_cells = aggregate(orders, first), aggregate(orders, ~first)

    group, tests = against_rest(explore_cells)
    excess = excess_contribution(group, explore_cells)
    examined = np.arange(len(COMBOS)) if exhaustive else staged_search(tests, excess, sampling)

    candidates = [(i, m) for m in MEASURES for i in examined if abs(tests[m][1][i]) >= CANDIDATE_Z]
    _, held_out = against_rest(verify_cells)
    p = np.array([held_out[m][2][i] for i, m in candidates])
    cutoff = benjamini_hochberg(p)
    found = [
        {"combo": int(i), "measure": m, "difference": float(held_out[m][0][i]),
         "z": float(held_out[m][1][i]), "p": float(q)}
        for (i, m), q in zip(candidates, p)
        if q <= cutoff and np.sign(held_out[m][0][i]) == np.sign(tests[m][0][i])
    ]
    return {
        "findings": remove_explained(found, verify_cells, cutoff),
        "examined": len(examined),
        "skipped": len(COMBOS) - len(examined),
        "candidates": len(candidates),
    }


def main():
    seed = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1)
    planted = "--control" not in sys.argv
    result = explore(generate(seed, planted), seed)
    print(f"{'planted' if planted else 'control'} dataset, seed {seed}")
    print(f"examined {result['examined']} of {len(COMBOS)} combinations, "
          f"skipped {result['skipped']}, candidates {result['candidates']}")
    for f in result["findings"]:
        if f["measure"] == "margin rate":
            text = f"{f['difference'] * 100:+.1f} points vs the rest"
        else:
            text = f"{(np.exp(f['difference']) - 1) * 100:+.1f}% growth vs the rest"
        print(f"  {f['measure']:<12} {label(f['combo']):<40} {text}  p={f['p']:.1e}")
    if not result["findings"]:
        print("  no verified findings")


if __name__ == "__main__":
    main()
