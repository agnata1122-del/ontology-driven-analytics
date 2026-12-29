# Concept & Architecture by OHCSEOK · 2026
"""Runs every pass criterion in DEMO_DESIGN.md and writes RESULTS.md and figure.png."""
import itertools
import platform
import sys
from pathlib import Path

import matplotlib
import numpy as np
import scipy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import generate as generator
from explore import COMBOS, INDEX, LEVEL, MEMBER, explore, label
from generate import A, A_MARGIN, B, C, C_MARGIN, D, DIMS, NAMES, generate, mask

HERE = Path(__file__).parent
SEEDS = range(1, 101)       # evaluation seeds; settings were chosen on seeds 90000-90099


def index(where):
    return INDEX[tuple((NAMES.index(k), DIMS[k].index(v)) for k, v in where.items())]


def keys(result):
    return {(f["combo"], f["measure"]) for f in result["findings"]}


def reconciles(orders):
    """Integer group totals must equal the overall total for every set of dimensions."""
    for column in (orders.revenue, orders.cost):
        cells = np.zeros(MEMBER.shape[1], np.int64)
        np.add.at(cells, orders.cell, column)
        totals = MEMBER.astype(np.int64) @ cells
        for k in range(1, len(NAMES) + 1):
            for axes in itertools.combinations(range(len(NAMES)), k):
                rows = [i for i, c in enumerate(COMBOS) if tuple(a for a, _ in c) == axes]
                if totals[rows].sum() != column.sum():
                    return False
    return True


def draw(orders, path):
    month = orders.period * 12 + orders.month
    revenue = np.bincount(month, orders.revenue, 24)
    inside = mask(A).ravel()[orders.cell]
    rev = np.bincount(month[inside], orders.revenue[inside], 24)
    cost = np.bincount(month[inside], orders.cost[inside], 24)
    x = np.arange(1, 25)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    series = [
        (axes[0], revenue / revenue[:12].mean() * 100, "Total revenue (first-year average = 100)", "#2a6fbb",
         [revenue[:12].mean() / revenue[:12].mean() * 100, revenue[12:].mean() / revenue[:12].mean() * 100], "{:.0f}"),
        (axes[1], (rev - cost) / rev * 100, "Margin rate, North x Home x Online (%)", "#c2571a",
         [(rev[s].sum() - cost[s].sum()) / rev[s].sum() * 100 for s in (slice(0, 12), slice(12, 24))], "{:.1f}%"),
    ]
    for ax, y, title, color, means, form in series:
        ax.plot(x, y, color=color, lw=2)
        for k, m in enumerate(means):
            ax.hlines(m, 1 + 12 * k, 12 + 12 * k, color="#555", lw=1.2, ls="--")
            ax.annotate(f"year {k + 1}: " + form.format(m), (1.2 + 12 * k, 0.03),
                        xycoords=("data", "axes fraction"), color="#333", fontsize=9)
        ax.axvline(12.5, color="#ccc", lw=1)
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.set_xlabel("Month")
        ax.set_xticks([1, 6, 12, 18, 24])
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylim(80, 120)
    axes[1].set_ylim(0, 45)
    fig.savefig(path, dpi=150, metadata={"Software": None})
    plt.close(fig)


def weaker_signals(a, c):
    """Detection of A and C when the planted margin changes are smaller."""
    original = generator.A_MARGIN, generator.C_MARGIN
    table = []
    for generator.A_MARGIN, generator.C_MARGIN in ((-0.06, -0.04), (-0.04, -0.03), (-0.03, -0.02)):
        runs = [keys(explore(generate(s, True), s)) for s in SEEDS]
        table.append((generator.A_MARGIN, sum((a, "margin rate") in k for k in runs),
                      generator.C_MARGIN, sum((c, "margin rate") in k for k in runs)))
    generator.A_MARGIN, generator.C_MARGIN = original
    return table


def main():
    a, b, c, d = (index(w) for w in (A, B, C, D))
    offsets = {i for i in np.flatnonzero(LEVEL == 2)
               if [x for x, _ in COMBOS[i]] == [0, 3] and i != c and set(COMBOS[i]) & set(COMBOS[c])}
    hits = dict.fromkeys("ABCD", 0)
    false_runs = false_findings = both = full = 0
    total = offset = 0
    reconciled = disclosed = True
    skipped, control_list = [], []

    for seed in SEEDS:
        orders = generate(seed, True)
        result, complete = explore(orders, seed), explore(orders, seed, exhaustive=True)
        found, reference = keys(result), keys(complete)
        hits["A"] += (a, "margin rate") in found
        hits["B"] += (b, "revenue") in found
        hits["C"] += (c, "margin rate") in found
        hits["D"] += any(i == d for i, _ in found)
        both += len(found & reference)
        full += len(reference)
        total += len(found)
        offset += sum(i in offsets and m == "margin rate" for i, m in found)

        control = generate(seed, False)
        quiet = explore(control, seed)
        false_runs += bool(quiet["findings"])
        false_findings += len(quiet["findings"])
        control_list += [(seed, f) for f in quiet["findings"]]
        reconciled &= reconciles(orders) and reconciles(control)
        for r in (result, quiet):
            disclosed &= r["examined"] + r["skipped"] == len(COMBOS)
            skipped.append(r["skipped"])

    repeatable = all(explore(generate(s, p), s) == explore(generate(s, p), s)
                     for s in range(1, 11) for p in (True, False))
    recall = both / full
    rows = [
        ("Reconciliation", "exact, in cents", "exact in all 200 datasets" if reconciled else "mismatch", reconciled),
        ("Reproducibility", "identical", "identical in 20 repeated runs" if repeatable else "different", repeatable),
        ("Detection of A", "at least 90 of 100", f"{hits['A']} of 100", hits["A"] >= 90),
        ("Detection of B", "at least 90 of 100", f"{hits['B']} of 100", hits["B"] >= 90),
        ("Detection of C", "at least 90 of 100", f"{hits['C']} of 100", hits["C"] >= 90),
        ("Trap D reported", "at most 5 of 100", f"{hits['D']} of 100", hits["D"] <= 5),
        ("False discovery, control data", "at most 10 of 100", f"{false_runs} of 100", false_runs <= 10),
        ("Staged vs exhaustive search", "at least 95%", f"{recall:.1%} ({both} of {full})", recall >= 0.95),
        ("Disclosure of skipped combinations", "always", "always" if disclosed else "missing", disclosed),
    ]
    planted = hits["A"] + hits["B"] + hits["C"]
    out = ["# Results", "",
           "Generated by `python run_checks.py`. The criteria come from [DEMO_DESIGN.md](DEMO_DESIGN.md).",
           "All data is synthetic.", "", "| Check | Criterion | Result | |", "|---|---|---|---|"]
    out += [f"| {n} | {k} | {v} | {'pass' if ok else '**missed**'} |" for n, k, v, ok in rows]
    out += ["", "![Overall trend and situation A](figure.png)", "",
            "Dashed lines are averages for each year. Seed 1.", "",
            "## Planted data", "",
            f"The 100 planted datasets produced {total} verified findings:", "",
            f"- {planted} are situations A, B, and C.",
            f"- {offset} are region x segment groups that move the opposite way to C. "
            "The generator creates these shifts so that C cancels out in the totals.",
            f"- {total - planted - offset} are other groups. Some reflect small real side effects of the planted "
            "situations, and some are chance. They are not separated here.", "",
            "## Control data", "",
            f"Datasets with a verified finding: {false_runs} of 100. Every such finding is false (total {false_findings})."]
    if control_list:
        out += ["", "| Seed | Measure | Group | p-value |", "|---|---|---|---|"]
        out += [f"| {s} | {f['measure']} | {label(f['combo'])} | {f['p']:.1e} |" for s, f in control_list]
    out += ["", "## How to read these results", "",
            "The planted changes in A, B, and C are large compared with the noise, so high detection is expected. "
            "Trap D has about 6 orders per period and the method does not test groups with fewer than 30, "
            "so that check confirms the minimum-size rule works. It is not evidence of finer judgment.", "",
            "With smaller planted margin changes, detection falls. This table was added after the main results "
            "were seen and is not a pass criterion.", "",
            "| Change in A | A found | Change in C | C found |", "|---|---|---|---|",
            f"| {A_MARGIN * 100:.0f} points | {hits['A']} of 100 | {C_MARGIN * 100:.0f} points | {hits['C']} of 100 |"]
    out += [f"| {x * 100:.0f} points | {n} of 100 | {y * 100:.0f} points | {k} of 100 |"
            for x, n, y, k in weaker_signals(a, c)]
    out += ["", "## Coverage", "",
            f"On average {np.mean(skipped):.0f} of {len(COMBOS)} combinations "
            f"({np.mean(skipped) / len(COMBOS):.0%}) were skipped, meaning they were never considered as candidates.", "",
            "This is not a saving in computation. The code calculates statistics for all combinations at once "
            "and then selects which ones to consider. The figure describes the search scope only.", "",
            "## Environment", "",
            f"Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}, "
            f"Matplotlib {matplotlib.__version__}", "", "---", "", "Concept & Architecture by OHCSEOK · 2026", ""]
    (HERE / "RESULTS.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    draw(generate(1, True), HERE / "figure.png")
    for n, k, v, ok in rows:
        print(f"{'pass  ' if ok else 'MISSED'} {n}: {v} (criterion: {k})")
    return 0 if all(r[3] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
