#!/usr/bin/env python3
"""Check the counting proof independently, using only Python's standard library.

Integer mm lengths allow every start to be floored, since a+d <= b implies
floor(a)+d <= floor(b). Work with disjoint 1 mm cells indexed from zero.
Mark cells whose x, y and z indices have chosen remainders modulo 70.
Each axis may use a different remainder, selected AFTER seeing the AMS box.

For ordinary edges, minimize over all axes, starts AND allowed remainders.
For the single AMS, maximize over remainders for each given axis and start,
THEN minimize over axes and starts. Its three choices are independent. They
define ONE common grid, on which the other boxes retain all their bounds.
An orientation only permutes the edge bounds, so their product is unchanged.
"""

from itertools import product
from math import prod


CARTON = (450, 330, 540)
FILAMENT = (210, 210, 70)
KIT = (295, 220, 230)
AMS = (348, 312, 196)
STEP = 70
OFFSETS = range(50, 70)


def guaranteed_hits(length, *, adaptive):
    """Count marked indices in every possible 1-D interval of this length."""
    choices = []
    for limit in CARTON:
        grids = [range(r, limit, STEP) for r in OFFSETS]
        for start in range(limit - length + 1):  # empty if this axis is too short
            hits = [sum(start <= i < start + length for i in g) for g in grids]
            choices.append(max(hits) if adaptive else min(hits))
    return min(choices)


def main():
    counts = [
        prod(len(range(r, limit, STEP)) for r, limit in zip(triple, CARTON))
        for triple in product(OFFSETS, repeat=3)
    ]
    capacity = max(counts)
    print(f"Carton {CARTON} mm. Mark one residue per axis modulo {STEP}.")
    print(f"Allowed residues: {OFFSETS.start} to {OFFSETS.stop-1} inclusive.")
    print(f"Checked {len(counts)} grids: min={min(counts)}, max={capacity} marked cells.")
    needed = 0
    for name, qty, edges, adaptive in (
        ("Filament", 9, FILAMENT, False),
        ("Large filament kit", 1, KIT, False),
        ("AMS HT", 1, AMS, True),
    ):
        bounds = tuple(guaranteed_hits(d, adaptive=adaptive) for d in edges)
        demand = qty * prod(bounds)
        print(f"{name} {edges} mm: {qty} x product{bounds} = at least {demand} cells.")
        needed += demand
    print(f"Marked cells required: >= {needed}; available: <= {capacity}.")
    if needed <= capacity:
        print("INCONCLUSIVE: this counting argument does not settle feasibility.")
        return 2
    print("INFEASIBLE: disjoint boxes cannot share a marked cell.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
