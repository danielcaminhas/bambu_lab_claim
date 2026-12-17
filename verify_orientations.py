#!/usr/bin/env python3
"""Re-solve the fixed-orientation cases, then compare to the original CSV."""

import argparse
import csv
import io
import json
import sys
from collections import Counter
from itertools import combinations_with_replacement, product
from pathlib import Path

from ortools.sat.python import cp_model

import pack_carton as packing


ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / "orientation_checks.CSV"
HEADER = (
    "case", "filament_thin_x_count", "filament_thin_y_count", "filament_thin_z_count",
    "kit_x_mm", "kit_y_mm", "kit_z_mm", "ams_x_mm", "ams_y_mm", "ams_z_mm", "cp_sat_status",
)


def configured_solver():
    data = json.loads((ROOT / "parameters.json").read_text(encoding="utf-8"))
    sizes = [
        tuple(box["external_mm"])
        for box in data["boxes"]
        for _ in range(box["quantity"])
    ]
    if tuple(data["carton_internal_mm"]) != packing.CARTON or sizes != [
        size for _, size in packing.SPECS
    ]:
        raise ValueError("The recorded measurements or quantities disagree with the model.")

    settings = data["cp_sat"]
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = settings["num_search_workers"]
    solver.parameters.random_seed = settings["random_seed"]
    solver.parameters.linearization_level = settings["linearization_level"]
    return solver


def fitting_rotations(edges):
    # Keep the original orientation indices even when a rotation hits a wall.
    return {
        i: dims for i, dims in enumerate(packing.orientations(edges))
        if all(d <= c for d, c in zip(dims, packing.CARTON))
    }


def solve_cases():
    solver = configured_solver()
    model, boxes = packing.build_model()
    filaments = fitting_rotations(packing.FILAMENT)
    kits = fitting_rotations(packing.KIT)
    ams = fitting_rotations(packing.AMS)
    # The model sorts the nine identical boxes by orientation before position.
    groups = combinations_with_replacement(filaments, packing.N_FILAMENT)
    for number, (group, k, a) in enumerate(product(groups, kits, ams), 1):
        case = model.clone()
        for box, index in zip(boxes, (*group, k, a), strict=True):
            variable = case.get_int_var_from_proto_index(box.orientation.index)
            case.add(variable == index)
        status = solver.solve(case)
        thin_axes = Counter(filaments[i].index(min(packing.FILAMENT)) for i in group)
        yield (number, thin_axes[0], thin_axes[1], thin_axes[2],
               *kits[k], *ams[a], solver.status_name(status))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also save a new CSV without overwriting any file.")
    args = parser.parse_args()
    if args.output is not None and args.output.exists():
        parser.error(f"Output file already exists: {args.output}")

    rows = list(solve_cases())
    totals = Counter(row[-1] for row in rows)
    print(f"Recomputed {len(rows)} cases: {dict(totals)}")
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\r\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    actual = output.getvalue().encode("ascii")
    if args.output is not None:
        with args.output.open("xb") as stream:
            stream.write(actual)

    if totals != {"INFEASIBLE": 1320}:
        print("The 1,320 infeasibility results were not reproduced.", file=sys.stderr)
        return 1
    if actual != REFERENCE.read_bytes():
        print(f"Recomputed CSV differs from {REFERENCE.name}.", file=sys.stderr)
        return 1
    print(f"All 1,320 cases are INFEASIBLE. Byte-for-byte match: {REFERENCE.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
