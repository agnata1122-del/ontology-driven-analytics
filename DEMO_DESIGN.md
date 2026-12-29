# Synthetic Demo Design

**Status: design only. Nothing described here has been implemented or measured yet.**

This document specifies a small, reproducible demonstration of the multidimensional exploratory analysis described in the [README](README.md). It fixes the data, the hidden patterns, and the pass criteria before any code is written, so that the results cannot be tuned to fit.

## 1. Question

Total revenue is growing. Can the exploration find the specific combination of dimensions whose profitability is getting worse, without being told where to look? And when nothing is hidden, does it stay quiet?

## 2. Independence

- All data is generated for a fictional retail company.
- The code will be written from scratch using publicly documented statistical methods.
- No proprietary code, data, thresholds, or business rules are used.

## 3. Synthetic Data

| Item | Design |
|---|---|
| Periods | 12 months before, 12 months after |
| Region | 5 values |
| Product category | 6 values |
| Sales channel | 3 values |
| Customer segment | 4 values |
| Row grain | One order |
| Measures | Revenue and cost, stored as integer cents |
| Derived measure | Margin rate = (sum of revenue - sum of cost) / sum of revenue |
| Randomness | Fixed seed per dataset |

The four dimensions produce 839 non-empty combinations of fixed values: 18 with one dimension, 119 with two, 342 with three, and 360 with four. This is small enough to evaluate exhaustively, which provides a reference for judging the staged search.

Margin rates are always recalculated from summed revenue and cost. They are never averaged across groups.

## 4. Datasets

### Planted dataset

Overall revenue grows by about 6%. Four situations are placed in the data.

| ID | Situation | What it tests |
|---|---|---|
| A | One region × category × channel combination grows in revenue while its margin rate falls by 12 percentage points | A loss hidden by healthy totals |
| B | One product category supplies most of the total revenue growth | Top-down contribution analysis |
| C | One region × segment combination loses margin while sibling combinations gain, leaving both single-dimension margins nearly unchanged | A pattern invisible at lower dimensions |
| D | One combination with very few orders shows a large change produced by chance | A trap that should not be reported as a finding |

### Control dataset

The same generator and the same overall growth, with none of these situations placed. Any verified finding here is a false discovery.

Each dataset type is generated with 100 different seeds.

## 5. Method

```mermaid
flowchart TD
    A["Generate data"] --> B["Aggregate"]
    B --> C["Top-down contribution"]
    B --> D["Bottom-up deviation"]
    C --> E["Merge candidates"]
    D --> E
    E --> F["Verify on held-out orders"]
    F --> G["Report findings and coverage"]
```

1. Split orders at random into an exploration half and a verification half.
2. Top-down: rank groups by their contribution to the total change.
3. Bottom-up: compare each combination's change with the change in the rest of the data.
4. Expand promising combinations one dimension at a time. Also sample higher-dimensional combinations independently, so that situation C is not lost through early pruning.
5. Test the candidates on the verification half, with the false discovery rate controlled by the Benjamini-Hochberg procedure at 5%.
6. Remove findings that are fully explained by a broader or narrower finding.
7. Report how many of the 839 combinations were examined and how many were skipped.

## 6. Pass Criteria

| Check | Criterion |
|---|---|
| Reconciliation | Group totals equal the overall total exactly, in cents |
| Reproducibility | The same seed and library versions produce identical results |
| Detection of A, B, and C | Each is found in at least 90 of 100 planted datasets |
| Trap D | Reported as a verified finding in at most 5 of 100 planted datasets |
| False discovery | At most 10 of 100 control datasets contain any verified finding |
| Staged search | Finds at least 95% of the findings obtained by exhaustive search |
| Disclosure | Skipped combinations are always counted in the output |

These thresholds were chosen for this demonstration. If a criterion is missed, the result will be published as missed. If a criterion is changed after results are seen, the change and the reason will be recorded here.

## 7. Planned Deliverables

- A data generator
- The exploration and verification script
- A test script that runs the pass criteria
- One figure comparing the overall trend with situation A
- A results section showing both the planted and the control datasets

There will be no user interface and no AI component. The first version demonstrates only the deterministic part of the architecture.

## 8. Limits

- Planted patterns are cleaner than real ones. Success here shows that the method works as designed, not that it will perform equally well on real data.
- The search space is small. Runtime at larger scale is not demonstrated.
- A verified finding shows that a change exists. It does not explain the cause.

---

Concept & Architecture by OHCSEOK · 2026
