# MatchLife project

MatchLife is a synthetic educational demonstration of one-to-one donor–recipient matching as maximum bipartite matching. It is not a clinical decision tool.

![MatchLife dashboard: greedy vs maximum matching](docs/dashboard.png)

![Matched pairs: greedy vs max-flow](results/matching.png)


## Run

```sh
cd 5-Sem-CSE/aa/EL/organ-match
.venv/bin/python -m unittest -v test_algorithms.py
.venv/bin/python experiments.py
python3 -m http.server 8000
```

Open `http://localhost:8000/dashboard.html`. The Python implementation and browser demo are separate ports of the same teaching model. `urgency` is generated but deliberately not used by cardinality matching; prioritization would require a weighted objective and clinical governance.

After experiment regeneration, `dashboard.html` is rebundled as a single offline file with its plots and summary table embedded. From the parent `EL` folder, run `python3 build_docs.py` to refresh the abstract, manual, and poster DOCX/PDF deliverables.

## Interpretation

All generated records are synthetic. Blood-type proportions are approximate integerized weights from Agrawal et al. (2014), a multicentric Indian donor study; compatibility uses a simplified ABO/Rh rule and optional independent crossmatch-failure probability. Those assumptions omit clinical features and must not be used for allocation.
