# MatchLife

MatchLife is my synthetic teaching demo for one-to-one donor–recipient matching as maximum bipartite matching. It is not a clinical decision tool. Every record is generated, and the compatibility model intentionally simplifies real transplant decisions.

## Problem

A greedy matcher can choose a locally valid pair that blocks other pairs later. The goal in this demo is to find the largest set of compatible donor–recipient pairs while ensuring each donor and recipient appears at most once.

## How max-flow solves it

The algorithm makes a flow network: source → donors → compatible recipients → sink, with capacity one on every edge. Each unit of maximum flow is one match. Residual edges let the algorithm undo and reroute earlier choices, which is how it can find a larger total matching than a one-pass greedy choice.

## Results

The table summarizes `results/matching.csv`: mean matches across the recorded random seeds at each graph size. These are synthetic experiment outputs, not clinical outcome estimates.

| Donors and recipients each | Seeds | Greedy mean matches | Max-flow mean matches | Mean relative uplift |
|---:|---:|---:|---:|---:|
| 20 | 10 | 16.50 | 17.50 | 5.92% |
| 50 | 10 | 42.90 | 45.30 | 5.69% |
| 100 | 10 | 88.70 | 92.60 | 4.34% |
| 200 | 10 | 186.30 | 190.30 | 2.13% |
| 350 | 5 | 331.80 | 336.20 | 1.33% |
| 500 | 5 | 474.80 | 484.60 | 2.06% |

The values are arithmetic means of the rows grouped by `n_each`, rounded to two decimals; uplift is the mean of the CSV's `uplift_pct` column. The repository also contains density and crossmatch-failure sweeps in `results/density.csv` and `results/sparsity.csv`.

## Run tests and dashboard

From this directory, run the algorithm tests with:

```sh
.venv/bin/python -m unittest -v test_algorithms.py
```

To serve the self-contained dashboard locally:

```sh
python3 -m http.server 8000
```

Then open `http://localhost:8000/dashboard.html`. The dashboard and Python experiments are separate implementations of the same teaching model. Regenerate experiment outputs with `.venv/bin/python experiments.py`; rebuild the offline dashboard with `.venv/bin/python bundle_dashboard.py`.

## What I learned

I learned why a locally sensible choice can be globally worse, and how residual paths let max-flow repair earlier choices. I also learned to separate an algorithm demonstration from a real allocation system: clinical matching needs richer compatibility rules, prioritization, validation, and governance. The generated urgency field is deliberately not used by this cardinality objective.
