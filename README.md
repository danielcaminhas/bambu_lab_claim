# Can the AMS HT fit in the same carton?

**No, given the exact dimensions and packing rules below.** The carton cannot
hold the nine filament boxes, the large filament kit and the AMS HT box
simultaneously. This tests the geometry of one carton. It does not establish
what was dispatched or whether there was a separate shipment.

## Inputs

| Item | Quantity | Centimetres | Millimetres |
| --- | ---: | --- | --- |
| Carton, internal | 1 | 45 x 33 x 54 | 450 x 330 x 540 |
| Filament box | 9 | 21 x 21 x 7 | 210 x 210 x 70 |
| Large filament kit | 1 | 29.5 x 22 x 23 | 295 x 220 x 230 |
| AMS HT box | 1 | 34.8 x 31.2 x 19.6 | 348 x 312 x 196 |

[parameters.json](./parameters.json) records the carton, external package sizes,
quantities and solver settings. The carton axes are x, y, z in the order shown.
Each rigid box can move anywhere and independently turn in 90-degree steps.
Faces stay parallel to the carton walls. Touching is allowed; overlap, nesting,
compression and diagonal tilting are not. No padding or original layout is
required. The boxes occupy 63,990,896 of 80,190,000 cubic millimetres, so
volume alone does not answer the question.

## Reproduce the result

Use Python 3.13 in a fresh virtual environment. Run from the repository root.
The first check uses only the Python standard library.

```sh
python grid_check.py
python -m pip install -r requirements.txt
python pack_carton.py
python verify_orientations.py
```

| Check | Expected result |
| --- | --- |
| [Independent counting proof](./grid_check.py) | At least 177 marked cells needed; only 168 available. |
| [Full CP-SAT model](./pack_carton.py) | `INFEASIBLE` with all orientations and positions free. |
| [Case-by-case replay](./verify_orientations.py) | 1,320 `INFEASIBLE` results and a byte-for-byte match to [orientation_checks.CSV](./orientation_checks.CSV). |

The replay checks the measured inputs against the original model, then solves
each case **before reading the reference CSV**. To keep your own copy, run
`python verify_orientations.py --output reproduced.csv` with a new filename.
The verifier returns a nonzero exit code on a mismatch, an incomplete search
or any case not proven infeasible.

Original outputs: [solver transcript](./solver_run.txt) (`python pack_carton.py --log`)
and [counting check](./grid_run.txt). The recorded run used Python 3.13.7 and
OR-Tools 9.14.6206 with one worker, seed 1, linearization level 0, no objective
and no time limit. Timing may vary. `UNKNOWN` is not proof of infeasibility.
Plotly is used only if a feasible layout is found.

## What the 1,320 rows mean

Each row fixes just the **rotations**, not the coordinates. The solver still
has to determine whether *any* placement works for that row.

- Each filament box has three orientations, identified by the axis of its
  70 mm edge. The three `filament_thin_*_count` columns sum to nine. There
  are 55 nonnegative triples with that sum, not nine separately labelled boxes
  to permute.
- All six rotations of the kit fit individually.
- The AMS HT has six rotations. Two put its 348 mm edge along the 330 mm
  carton axis, leaving four that fit individually.

That gives **55 x 6 x 4 = 1,320** distinct rotation combinations.
The `kit_*_mm` and `ams_*_mm` columns give the oriented side lengths.
`cp_sat_status` records the result of the corresponding placement problem.
The model with rotations free also considers the two impossible AMS rotations
and rules them out with its wall constraints.

## Why the checks cover every placement

For integer side length `d`, a separation `a + d <= b` implies
`floor(a) + d <= floor(b)`. Rounding every lower corner down to whole
millimetres preserves all separations and wall bounds, even if the original
packing used fractional positions.

CP-SAT links each orientation index to a row in a table of distinct side
permutations. For each of the 55 box pairs, at least one of six Boolean
choices must hold: one box ends at or before the other starts on x, y or z,
in either order. A packing may be reflected on each axis to put the AMS
centre in the lower half. The nine identical boxes may then be relabelled in
order of orientation and lower corner. Neither symmetry changes feasibility.

### Independent proof without OR-Tools

1. Number the 1 mm slices on each axis starting at zero. Choose one remainder
   from 50 through 69 **independently per axis** and mark every 70th slice
   starting there. A cell is marked if all three slices are marked. The carton
   lengths leave remainders 30, 50 and 50 when divided by 70, so every allowed
   grid has exactly `6 x 4 x 7 = 168` marked cells.
2. Any 70 consecutive slices contain each remainder once. In any proposed
   packing, choose the grid to suit the single AMS HT box. Its 348 mm edge
   covers four complete groups of 70 plus 68 slices, so only two remainders
   miss a fifth mark. Similarly, 196 mm covers two groups plus 56, so only
   14 miss a third mark. Every remainder gives at least four marks along
   312 mm. With 20 choices per axis, one common grid always gives the AMS HT
   at least `5 x 4 x 3 = 60` marked cells.
3. On **that same grid**, every filament box covers `3 x 3 x 1 = 9` marked
   cells and the kit covers at least `4 x 3 x 3 = 36`. These bounds work for
   every offset. Rotations only permute the factors.

Disjoint boxes cannot share a whole cell. They would require at least
`9 x 9 + 36 + 60 = 177` cells, more than the 168 available. This argument
does not use the CSV or the solver.
