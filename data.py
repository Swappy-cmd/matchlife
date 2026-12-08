"""Synthetic compatibility data for MatchLife. Never patient data."""
from __future__ import annotations
import random

# Approximate all-India donor-population mix from S. K. et al., Indian J Med Res
# 2014, multicentric ABO/Rh(D) study (n=100,000; Rh+ 94.61%; O>B>A>AB).
# Integerized, explicitly approximate weights; not a clinical prior.
BLOOD_WEIGHTS = {
    "O+": 35.12, "O-": 2.00, "B+": 30.55, "B-": 1.71,
    "A+": 21.65, "A-": 1.23, "AB+": 7.32, "AB-": 0.42,
}
GROUPS = tuple(BLOOD_WEIGHTS)

def compatible(donor: str, recipient: str) -> bool:
    """Simplified ABO/Rh red-cell-style rule for an educational model only."""
    d_abo, d_rh = donor[:-1], donor[-1]
    r_abo, r_rh = recipient[:-1], recipient[-1]
    abo_ok = d_abo == "O" or r_abo == "AB" or d_abo == r_abo
    rh_ok = d_rh == "-" or r_rh == "+"
    return abo_ok and rh_ok

def make_pool(n: int, seed: int, crossmatch_fail: float = 0.08):
    rng = random.Random(seed)
    weights = [BLOOD_WEIGHTS[g] for g in GROUPS]
    donors = [{"id": f"D{i+1}", "blood": rng.choices(GROUPS, weights=weights)[0]}
              for i in range(n)]
    recipients = [{"id": f"R{i+1}", "blood": rng.choices(GROUPS, weights=weights)[0],
                   "urgency": rng.randint(1, 5)} for i in range(n)]
    edges = {(r["id"], d["id"]) for r in recipients for d in donors
             if compatible(d["blood"], r["blood"]) and rng.random() >= crossmatch_fail}
    return donors, recipients, edges

