# Concept & Architecture by OHCSEOK · 2026
"""Synthetic orders for a fictional retail company. No real data is used."""
from dataclasses import dataclass

import numpy as np

DIMS = {
    "region": ["North", "South", "East", "West", "Central"],
    "category": ["Electronics", "Home", "Grocery", "Apparel", "Sports", "Beauty"],
    "channel": ["Store", "Online", "Partner"],
    "segment": ["Consumer", "Family", "Business", "Student"],
}
NAMES = list(DIMS)
SHAPE = tuple(len(v) for v in DIMS.values())
SHARES = [
    np.array([0.24, 0.20, 0.18, 0.20, 0.18]),
    np.array([0.18, 0.17, 0.19, 0.16, 0.15, 0.15]),
    np.array([0.40, 0.35, 0.25]),
    np.array([0.32, 0.28, 0.22, 0.18]),
]

ORDERS_BEFORE = 40_000      # expected orders in the 12 months before
GROWTH = 0.06               # overall revenue growth, both dataset types
BASE_MARGIN = 0.30
MARGIN_NOISE = 0.15         # order-level standard deviation
TRAP_ORDERS = 6             # expected orders per period in situation D

# Planted situations, written as {dimension: value}
A = {"region": "North", "category": "Home", "channel": "Online"}
B = {"category": "Electronics"}
C = {"region": "West", "segment": "Business"}
D = {"region": "South", "category": "Beauty", "channel": "Partner", "segment": "Student"}
A_GROWTH, A_MARGIN = 0.20, -0.12
B_GROWTH = 0.25
C_MARGIN = -0.08


@dataclass
class Orders:
    cell: np.ndarray      # flat index into the four-dimensional grid
    period: np.ndarray    # 0 = before, 1 = after
    month: np.ndarray     # 0..11 inside the period
    revenue: np.ndarray   # integer cents
    cost: np.ndarray      # integer cents


def mask(where):
    """Boolean grid of the cells selected by {dimension: value}."""
    m = np.ones(SHAPE, bool)
    for name, value in where.items():
        axis = NAMES.index(name)
        shape = [1] * len(SHAPE)
        shape[axis] = SHAPE[axis]
        m = m & (np.arange(SHAPE[axis]) == DIMS[name].index(value)).reshape(shape)
    return m


def expected(planted):
    """Expected orders per cell and period, and margin rate per cell and period."""
    share = np.einsum("a,b,c,d->abcd", *SHARES)
    before = share * ORDERS_BEFORE
    if not planted:
        margin = np.full(SHAPE, BASE_MARGIN)
        return np.stack([before, before * (1 + GROWTH)]), np.stack([margin, margin])

    before[mask(D)] = TRAP_ORDERS
    growth = np.full(SHAPE, np.nan)
    growth[mask(B)] = B_GROWTH
    growth[mask(A)] = A_GROWTH
    growth[mask(D)] = 0.0
    # The remaining cells share one growth rate that brings the total to GROWTH.
    rest = np.isnan(growth)
    needed = before.sum() * GROWTH - (before * np.where(rest, 0, growth)).sum()
    growth[rest] = needed / before[rest].sum()

    # C: an interaction that cancels out in the region and segment totals.
    u = np.full(SHAPE[0], 0.0)
    v = np.full(SHAPE[3], 0.0)
    r, s = DIMS["region"].index(C["region"]), DIMS["segment"].index(C["segment"])
    u[:] = -SHARES[0][r] / (1 - SHARES[0][r])
    v[:] = -SHARES[3][s] / (1 - SHARES[3][s])
    u[r] = v[s] = 1.0
    shift = C_MARGIN * np.einsum("a,d->ad", u, v)[:, None, None, :] * np.ones(SHAPE)
    shift[mask(A)] += A_MARGIN
    shift[mask(D)] = 0.0    # D has no real change
    margin = np.full(SHAPE, BASE_MARGIN)
    return np.stack([before, before * (1 + growth)]), np.stack([margin, margin + shift])


def generate(seed, planted):
    rng = np.random.default_rng([seed, int(planted)])
    orders, margin = expected(planted)
    counts = rng.poisson(orders).reshape(2, -1)
    cells = np.arange(counts.shape[1])
    cell = np.concatenate([np.repeat(cells, counts[p]) for p in (0, 1)])
    period = np.repeat([0, 1], counts.sum(axis=1))
    n = len(cell)
    revenue = np.rint(rng.lognormal(np.log(8000), 0.6, n)).astype(np.int64)
    rate = margin.reshape(2, -1)[period, cell] + rng.normal(0, MARGIN_NOISE, n)
    cost = np.rint(revenue * (1 - rate)).astype(np.int64)
    return Orders(cell, period, rng.integers(0, 12, n), revenue, cost)
