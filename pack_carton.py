#!/usr/bin/env python3
"""Exact 11-box feasibility test. Run with: python pack_carton.py

All dimensions and lower corners are in mm. Real-valued starts add no
solutions: for integer d, a+d <= b implies floor(a)+d <= floor(b).
Flooring all starts preserves every separating inequality and every wall.
There is no objective, time limit, imposed layer, or precomputed volume cut.
"""

import argparse
import json
import platform
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import combinations, pairwise, permutations, product
from math import comb, prod
from pathlib import Path

import ortools
from ortools.sat.python import cp_model


def mm(*centimetres: str) -> tuple[int, ...]:
    scaled = [10 * Fraction(s) for s in centimetres]
    if len(scaled) != 3 or any(d <= 0 or d.denominator != 1 for d in scaled):
        raise ValueError("Expected three positive lengths in whole millimetres.")
    return tuple(int(d) for d in scaled)


CARTON = mm("45", "33", "54")
FILAMENT = mm("21", "21", "7")
KIT = mm("29.5", "22", "23")
AMS = mm("34.8", "31.2", "19.6")
N_FILAMENT = 9
SPECS = [(f"Filament {i+1}", FILAMENT) for i in range(N_FILAMENT)]
SPECS += [("Large filament kit", KIT), ("AMS HT", AMS)]
AXES = "xyz"


@dataclass(frozen=True)
class Variables:
    position: tuple[cp_model.IntVar, ...]
    size: tuple[cp_model.IntVar, ...]
    orientation: cp_model.IntVar


@dataclass(frozen=True)
class Placement:
    name: str
    position_mm: tuple[int, ...]
    size_mm: tuple[int, ...]
    orientation_index: int


def orientations(edges):
    return sorted(set(permutations(edges)))


def build_model(carton=CARTON):
    model = cp_model.CpModel()
    boxes = []
    for i, (_, edges) in enumerate(SPECS):
        options = orientations(edges)
        o = model.new_int_var(0, len(options) - 1, f"o{i}")
        d = tuple(model.new_int_var(min(edges), max(edges), f"d{i}{a}") for a in AXES)
        p = tuple(model.new_int_var(0, c, f"p{i}{a}") for a, c in zip(AXES, carton))
        model.add_allowed_assignments(
            [o, *d], [(k, *dims) for k, dims in enumerate(options)]
        )
        for start, length, limit in zip(p, d, carton):
            model.add(start + length <= limit)
        boxes.append(Variables(p, d, o))

    for i, j in combinations(range(len(boxes)), 2):
        witnesses = []
        for k, axis in enumerate(AXES):
            for left, right in ((i, j), (j, i)):
                a, b = boxes[left], boxes[right]
                w = model.new_bool_var(f"{left}_before_{right}_{axis}")
                model.add(a.position[k] + a.size[k] <= b.position[k]).only_enforce_if(w)
                witnesses.append(w)
        # A true witness implies its inequality. One true witness suffices;
        # other valid separations need not also be selected.
        model.add_bool_or(witnesses)

    # Relabel identical boxes in lexicographic (orientation, x, y, z) order.
    # Two positive-volume non-overlapping boxes cannot share a lower corner.
    def rank(box):
        key = box.orientation
        for c, start in zip(carton, box.position):
            key = (c + 1) * key + start
        return key

    for a, b in pairwise(boxes[:N_FILAMENT]):
        model.add(rank(a) < rank(b))

    # Reflect the entire packing independently on each axis, then relabel.
    # This puts the AMS centre in the lower half on each axis, not at a wall.
    ams = boxes[-1]
    for start, length, limit in zip(ams.position, ams.size, carton):
        model.add(2 * start + length <= limit)

    error = model.validate()
    if error:
        raise ValueError(f"Invalid model: {error}")
    return model, boxes


def verify(carton, layout):
    """Check a candidate with ordinary integer arithmetic, not CP-SAT literals."""
    if len(layout) != len(SPECS):
        raise ValueError("Wrong box count.")
    for item, (name, edges) in zip(layout, SPECS):
        p, d, k = item.position_mm, item.size_mm, item.orientation_index
        if item.name != name or sorted(d) != sorted(edges) or len(p) != 3:
            raise ValueError(f"Incorrect item or dimensions: {name}")
        if not 0 <= k < len(orientations(edges)) or d != orientations(edges)[k]:
            raise ValueError(f"Incorrect orientation: {name}")
        if any(s < 0 or s + n > c for s, n, c in zip(p, d, carton)):
            raise ValueError(f"Outside carton: {name}")
    for a, b in combinations(layout, 2):
        # Intersection must have strictly positive length on all three axes.
        if all(
            max(p, q) < min(p + d, q + e)
            for p, q, d, e in zip(a.position_mm, b.position_mm, a.size_mm, b.size_mm)
        ):
            raise ValueError(f"Overlap: {a.name}, {b.name}")


def save_layout(carton, layout):
    """Only used for a verified feasible result. Plotly is optional otherwise."""
    from plotly import graph_objects as go

    data = {"carton_mm": carton, "axes": list(AXES), "boxes": list(map(asdict, layout))}
    Path("arrangement.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    fig = go.Figure()
    corners = list(product((0, 1), repeat=3))
    triangles = []
    for bit in (1, 2, 4):
        for face in (0, bit):
            u, v, w, t = [i for i in range(8) if (i & bit) == face]
            triangles.extend(((u, v, t), (u, t, w)))
    ii, jj, kk = zip(*triangles)
    for item in layout:
        p, d = item.position_mm, item.size_mm
        vertices = [tuple(a + b * c for a, b, c in zip(p, pt, d)) for pt in corners]
        x, y, z = zip(*vertices)
        highlight = item.name == "AMS HT"
        color = {"AMS HT": "#e94b14", "Large filament kit": "#258659"}.get(
            item.name, "#2976b5"
        )
        fig.add_trace(go.Mesh3d(
            x=x, y=y, z=z, i=ii, j=jj, k=kk, flatshading=True, color=color,
            opacity=0.95 if highlight else 0.42, name=item.name, showlegend=True,
            hovertemplate=f"{item.name}<br>Start {p} mm<br>Size {d} mm<extra></extra>"
        ))
    scene = {a + "axis": {"title": a + " (mm)", "range": [0, limit]}
             for a, limit in zip(AXES, carton)}
    fig.update_layout(title="Verified carton layout - AMS HT in orange",
                      scene=dict(**scene, aspectmode="data"))
    fig.write_html("arrangement.html", include_plotlyjs=True, auto_open=False)


def run(carton=CARTON, log=False):
    model, boxes = build_model(carton)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1
    solver.parameters.linearization_level = 0
    solver.parameters.log_search_progress = log
    print(f"Python {platform.python_version()} | OR-Tools CP-SAT {ortools.__version__}")
    print(f"Internal carton (x,y,z) mm: {carton}")
    for edges, label, count in ((FILAMENT, "Filament", N_FILAMENT),
                                (KIT, "Large filament kit", 1), (AMS, "AMS HT", 1)):
        print(f"{count} x {label} {edges} mm; orientations: {orientations(edges)}")
    print(f"Volumes (mm^3): boxes={sum(prod(s) for _, s in SPECS)}, carton={prod(carton)}")
    print(f"{len(boxes)} boxes; {comb(len(boxes), 2)} pairs; 6 witnesses per pair.")
    print("Symmetry: relabel filament boxes; reflect about carton midplanes.")
    print("Feasibility only; no objective. Model validation: OK.")
    print("1 worker, seed 1, linearization_level=0.")
    print(f"Wall limit (s): {solver.parameters.max_time_in_seconds}; "
          f"deterministic limit: {solver.parameters.max_deterministic_time}")
    print(model.model_stats(), flush=True)
    status = solver.solve(model)
    if not log:  # The full search log already includes the final response.
        print(solver.response_stats())
    if status == cp_model.INFEASIBLE:
        print("IMPOSSIBLE: NO VALID ARRANGEMENT EXISTS.")
        return 0
    if status == cp_model.UNKNOWN:
        print("UNKNOWN: no feasible witness and no proof of infeasibility from CP-SAT.")
        return 2
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"No conclusion: {solver.status_name(status)}")
    layout = [
        Placement(name, tuple(map(solver.value, box.position)),
                  tuple(map(solver.value, box.size)), solver.value(box.orientation))
        for (name, _), box in zip(SPECS, boxes)
    ]
    verify(carton, layout)
    for item in layout:
        print(item)
    print("Independent checks of inventory, orientations, containment and all pairs passed.")
    save_layout(carton, layout)
    print("SUCCESS: ALL BOXES FIT.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", action="store_true", help="Include CP-SAT search progress.")
    args = parser.parse_args()
    raise SystemExit(run(log=args.log))
