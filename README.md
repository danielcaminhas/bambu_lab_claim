# The AMS HT carton: an exact packing certificate

**Can the AMS HT box fit alongside nine filament boxes and one large kit? No.**
The eleven packages use about **79.80%** of the carton's volume. Yet any
axis-aligned packing would imply a second packing requiring **177 unit cells
in a space of 168**. The contradiction holds even for real-valued positions,
independent rotations and zero clearance.

[Proof by separation graphs](#the-nine-cell-deficit) |
[1,320 orientation cases](#orientation-space) |
[Independent proof](#lattice-certificate) |
[Reproduce the result](#reproduce-the-result)

![Volume requires 63,990,896 of 80,190,000 cubic millimetres. The discrete packing would require at least 177 of 168 cells.](./figures/capacity.svg)

## Instance

| Object | Symbol | Count | Dimensions (cm) | Dimensions (mm) | Distinct orientations that fit individually |
| :--- | :---: | ---: | :--- | :--- | ---: |
| Carton interior | $C$ | 1 | 45 x 33 x 54 | 450 x 330 x 540 | Fixed axes |
| Filament box | $F$ | 9 | 21 x 21 x 7 | 210 x 210 x 70 | 3 of 3 |
| Large filament kit | $K$ | 1 | 29.5 x 22 x 23 | 295 x 220 x 230 | 6 of 6 |
| AMS HT box | $A$ | 1 | 34.8 x 31.2 x 19.6 | 348 x 312 x 196 | 4 of 6 |

The [inputs](./parameters.json) use the **inside** of the carton and the
**outside** of each rigid package. A box may turn onto any face. Its edges must
stay parallel to the carton axes. Touching is legal; overlap, nesting, diagonal
tilting and deformation are not. No original layout, stacking order, padding
or support requirement is imposed.

The two capacity ratios in Figure 1 lie on opposite sides of the feasibility
threshold. The first counts cubic millimetres; the second follows from Theorem 1.

```math
\underbrace{\frac{63{,}990{,}896}{80{,}190{,}000}}_{\text{volume}}
\;<\;1\;<\;
\underbrace{\frac{177}{168}}_{\text{discrete load}}=\frac{59}{56}.
```

This is a feasibility decision for the stated measurements, not an inference
about what was shipped, a separate parcel or anyone's intent.

## Separation graphs

Index the axes in order $(x,y,z)$. Let $b_i$ be the nominal edge vector of
box $i$. Its orientations are the distinct permutations of its three lengths.
Choose $d_i \in \lbrace \pi b_i : \pi \in S_3 \rbrace$ and a lower corner
$s_i \in \mathbb R^3$. Use half-open boxes so a shared face is not an intersection:

```math
B_i=\prod_{a=1}^{3}[s_{ia},s_{ia}+d_{ia}),\qquad
0\le s_{ia}\le C_a-d_{ia}.
```

Two such Cartesian products are disjoint precisely when their projections
are disjoint on at least one axis. For every pair $i<j$ this gives

```math
\bigvee_{a=1}^{3}
\left[(s_{ia}+d_{ia}\le s_{ja})\ \lor\ (s_{ja}+d_{ja}\le s_{ia})\right].
```

Pick **one** true inequality per pair. Encode $s_{ia}+d_{ia}\le s_{ja}$
by an edge $i\to j$ in the directed graph $G_a$. The three graphs together
assign a direction and an axis to each edge of the complete graph on 11 vertices.

### Lemma 1. Exact path characterization

For fixed orientations, the chosen edges can be realized simultaneously
**if and only if** each $G_a$ is acyclic and its longest vertex-weighted
path fits the carton:

```math
L_a=\max_{P\text{ a directed path in }G_a}\ \sum_{i\in P}d_{ia}
\ \le\ C_a,\qquad a\in\{1,2,3\}.
```

Include single-vertex paths. **Necessity.** Every edge strictly increases the
start coordinate since all side lengths are positive. A cycle is impossible.
Adding the inequalities along a path bounds its total length by $C_a$.

**Sufficiency.** In a topological order of each graph, independently set

```math
s_{ia}=\max\!\left(\{0\}\cup
\{s_{ja}+d_{ja}:j\to i\text{ in }G_a\}\right).
```

The end coordinate is the longest path length ending at $i$. Thus all wall
bounds hold, and every pair retains a separating axis. This construction
also yields integral starts for integral lengths.

**Why the millimetre grid is exact.** Alternatively, floor all the starts in
any real packing. For integral $d$, the implication
$u+d\le v\Rightarrow\lfloor u\rfloor+d\le\lfloor v\rfloor$ preserves
every chosen edge and every wall bound. No submillimetre solution is lost.

## The nine-cell deficit

### Theorem 1. No admissible packing of the eleven boxes exists

**Proof.** Suppose there is a packing. Keep its three separation graphs.
Replace the side lengths by the following integer weights, applying the
**same axis permutation** to the weights as to each original box.

| Box | Original $b_i$ (mm) | New weights $w_i$ | Change $70w_i-b_i$ (mm) | New volume |
| :--- | :--- | :--- | :--- | ---: |
| $F$ | (210, 210, 70) | (3, 3, 1) | (0, 0, 0) | 9 |
| $K$ | (295, 220, 230) | (4, 3, 3) | (-15, -10, -20) | 36 |
| $A$ | (348, 312, 196) | (5, 4, 3) | (+2, -32, +14) | 60 |

The delicate step is **rounding two AMS HT edges up**. No other box grows,
and any directed path visits the single AMS HT vertex at most once. Therefore
the total increase along a path is at most 14 mm, regardless of orientation:

```math
70\sum_{i\in P} w_{ia}
\ \le\ \sum_{i\in P} d_{ia}+14
\ \le\ C_a+14.
```

The new path weights are integers. Their three upper bounds are

```math
\left(
\left\lfloor\frac{464}{70}\right\rfloor,
\left\lfloor\frac{344}{70}\right\rfloor,
\left\lfloor\frac{554}{70}\right\rfloor
\right)=(6,4,7).
```

By Lemma 1 the transformed boxes would pack in a $6\times4\times7$ carton.
But disjoint boxes cannot occupy more volume than their container:

```math
\boxed{\underbrace{9\cdot9+36+60}_{177}
\ \le\ \underbrace{6\cdot4\cdot7}_{168}}
\qquad\text{(contradiction).}
```

The proof rebuilds coordinates from the graphs. It never assumes that rounding
sizes at the original coordinates preserves a packing. This is why the second
volume test is valid even though the physical volume test is inconclusive.

**Corollary 1.** With both large boxes present, the number $n$ of filament
boxes satisfies $9n+96\le168$, hence **$n\le8$**. This upper bound does not
assert that eight fit.

**Corollary 2.** The proof still works for an interior of **475 x 335 x 545 mm**:
adding 14 gives $(489,349,559)$, still below $(490,350,560)$ componentwise.
Every smaller carton embeds in that one. This is a sufficient region of
infeasibility for the same packages, not a claim that its boundary is sharp.

## Orientation space

### Quotient by the nine identical boxes

The thin edge of each filament box points along one of three axes. Permuting
the nine labels does not change the physical problem. The resulting classes
are indexed by triples $n_x+n_y+n_z=9$ of nonnegative integers.

```math
\#\text{classes}=\binom{9+3-1}{3-1}=55,\qquad
\sum_{n_x+n_y+n_z=9}\frac{9!}{n_x!\,n_y!\,n_z!}=3^9.
```

The sum checks that the classes cover every labelled assignment. Two AMS HT
orientations put 348 mm along the 330 mm axis. The full model rejects them
at the walls; the [case replay](./verify_orientations.py) omits them up front.

```math
\underbrace{3^9\cdot6\cdot4}_{472{,}392\ \text{labelled choices}}
\quad\xrightarrow{\text{forget filament labels}}\quad
\underbrace{55\cdot6\cdot4}_{1{,}320\ \text{orientation cases}}.
```

**Each CSV row fixes rotations, not positions.** The three
`filament_thin_*_count` columns encode the triple. The `kit_*_mm` and
`ams_*_mm` columns give the oriented side lengths. Each `cp_sat_status`
answers a separate placement problem with all coordinates still variable.

### Compatibility of the large boxes

For individually admissible kit and AMS HT orientations $k$ and $a$, define
their signed clearance

```math
\Delta(k,a)=\max_{j\in\{x,y,z\}}(C_j-k_j-a_j).
```

The two orientations are adjacent in the bipartite compatibility graph
exactly when $\Delta(k,a)\ge0$. A nonnegative entry supplies an axis on
which the two boxes can be placed end to end. A negative entry rules out
the pair even in the absence of filament boxes.

![Signed clearance matrix for six kit and four AMS HT orientations. Twelve entries are negative, four separate on x and eight on z.](./figures/clearance.svg)

For example, the second row and third column have axial slacks
$(-118,-161,-2)$ mm. Even the best axis falls 2 mm short. Each of the 24
entries represents 55 rows of [orientation_checks.CSV](./orientation_checks.CSV).
The pair test alone eliminates **660** rows. The **220** x-separable and
**440** z-separable rows still fail the full eleven-box test.

## Lattice certificate

The [standard-library checker](./grid_check.py) proves the same deficit
without constructing graphs. After flooring the starts, every box is a union
of whole 1 mm cubes. The key is the order of quantifiers: **for every proposed
placement, choose one grid on which to count all the boxes**.

### Lemma 2. Residue counts on a finite interval

Write $[v]_p$ for the least nonnegative residue of $v$ modulo a positive
integer period $p$. For an integer start $s$ and integer length $d\ge0$,
the number of indices in $[s,s+d)$ with residue $r$ is

```math
h_p(s,d;r)=\left\lfloor\frac{d}{p}\right\rfloor
+\mathbf{1}\!\left\{[r-s]_p<[d]_p\right\}.
```

**Proof.** Each complete block of $p$ consecutive indices contributes one.
The final $[d]_p$ indices give distinct residues starting at $[s]_p$.

Define the common set of allowed shifts and the resulting carton capacity:

```math
\tau_p=\max_j [C_j]_p,\qquad R_p=\{\tau_p,\ldots,p-1\},\qquad
M_p=\prod_{j=1}^{3}\left\lfloor C_j/p\right\rfloor.
```

Every shift vector $\mathbf r\in R_p^3$ misses the incomplete block on
each carton axis. Exactly $M_p$ unit cells have lower corners in
$\mathbf r+p\mathbb Z^3$ inside the carton. For $p=70$, the remainders
are $(30,50,50)$, so all $20^3=8{,}000$ grids mark exactly 168 cells.

For an ordinary edge, every shift gives at least $\lfloor d/p\rfloor$
hits. For a single distinguished box, the shift on each axis can instead
be chosen after observing its start. Lemma 2 gives the exact worst-case
best count:

```math
\min_{s\in\mathbb Z_{\ge0}}\ \max_{r\in R_p}h_p(s,d;r)
=\left\lfloor d/p\right\rfloor+\mathbf{1}\!\left\{[d]_p>\tau_p\right\}.
```

Indeed, if the tail has more than $\tau_p$ residues, it cannot fit entirely
outside $R_p$. Otherwise the start $s=0$ realizes the lower count.
Apply the adaptive rule only to the AMS HT; the other ten boxes keep their
ordinary bounds on **that same grid**.

| AMS HT edge | Division by 70 | Required hits | Residues failing that target, out of 70 | Guaranteed choices in $R_{70}$ |
| ---: | :--- | ---: | ---: | ---: |
| 348 mm | $4\cdot70+68$ | 5 | 2 | At least 18 |
| 312 mm | $4\cdot70+32$ | 4 | 0 | All 20 |
| 196 mm | $2\cdot70+56$ | 3 | 14 | At least 6 |

At least $18\cdot20\cdot6=2{,}160$ shift vectors meet all three AMS HT
targets for any given placement. On any one of them, the disjoint boxes
would require $9(3\cdot3\cdot1)+(4\cdot3\cdot3)+(5\cdot4\cdot3)=177$
marked cells. The carton supplies 168.

### Theorem 2. Four fixed grids suffice, and three cannot guarantee 60 AMS HT cells

Of the 8,000 admissible grids, preselect just the four diagonal shifts

```math
\mathcal S=\{(r,r,r):r\in\{50,52,67,69\}\}.
```

**Upper bound.** The 348 mm edge can miss its fifth hit at only two
consecutive residues modulo 70. This excludes at most one selected shift.
The 196 mm edge misses its third hit on a cyclic interval of 14 residues.
Such an interval contains at most two selected shifts. The 312 mm edge
always gives four or more. At most $1+2=3$ of the four grids fail.

![An AMS HT box at (64, 0, 69) mm with edges (196, 312, 348) mm yields 40, 40, 48 and 60 marked cells on the four outlined grids.](./figures/phases.svg)

**Lower bound.** Take *any* three vectors in $R_{70}^3$, even with different
shifts on different axes. Orient the AMS HT as $(196,312,348)$ and set
its y start to zero. Every allowed y shift gives exactly four hits.
Among the three x shifts, two differ by at most nine: the total span is
at most 19. Place the 14-residue miss interval of the 196 mm edge over
those two. Place the two-residue miss interval of the 348 mm edge over
the third vector's z shift. Both choices are possible because the x and
z starts each have room to realize all 70 residues independently.

The first two grids now give at most $2\cdot4\cdot5=40$ cells each, and
the third at most $3\cdot4\cdot4=48$. Thus four is minimal **for this
60-cell guarantee on the isolated AMS HT box within this grid family**.
It is not a lower bound on the size of every possible infeasibility proof.

## Period spectrum

Why use 70 mm? For an edge vector $b$, define ordinary and adaptive counts

```math
U_p(b)=\prod_j\left\lfloor b_j/p\right\rfloor,\qquad
W_p(b)=\prod_j\left(\left\lfloor b_j/p\right\rfloor
+\mathbf{1}\!\left\{[b_j]_p>\tau_p\right\}\right).
```

These products are invariant under axis permutations. A necessary condition
for a packing, at every integer period $1\le p\le330$ mm, is

```math
\rho_p=\frac{9U_p(F)+U_p(K)+W_p(A)}{M_p}\le1.
```

![The integer-period spectrum and a close-up of 65 to 73 mm. Only 69 and 70 mm cross the capacity line; both reach 105.36 percent.](./figures/periods.svg)

At $p=1$ this reduces to physical volume. Only **69 and 70 mm** yield a
strict contradiction in this sweep, both with $\rho_p=177/168=59/56$.
At 68 mm the 196 mm edge loses the guaranteed third hit. At 71 mm the
70 mm filament edge loses even its first guaranteed hit. A ratio at or
below one is **inconclusive**, not evidence of a packing.

<details>
<summary>Recompute the spectrum in exact rational arithmetic (Python standard library)</summary>

Run from the repository root. This checks the plotted ratios without
importing either solver or reading the result CSV.

```python
import json
from fractions import Fraction
from math import prod
from pathlib import Path

data = json.loads(Path("parameters.json").read_text(encoding="utf-8"))
C = data["carton_internal_mm"]
F, K, A = (box["external_mm"] for box in data["boxes"])
n = data["boxes"][0]["quantity"]

def ratio(p):
    tau = max(c % p for c in C)
    def ordinary(edges):
        return prod(d // p for d in edges)
    adaptive = prod(d // p + int(d % p > tau) for d in A)
    return Fraction(n * ordinary(F) + ordinary(K) + adaptive, ordinary(C))

spectrum = {p: ratio(p) for p in range(1, min(C) + 1)}
assert {p: v for p, v in spectrum.items() if v > 1} == {
    69: Fraction(59, 56), 70: Fraction(59, 56)
}
print(spectrum[1], spectrum[68], spectrum[70], spectrum[71])
# 3999431/5011875 157/168 59/56 4/7
```

</details>

## Computational audit

The [CP-SAT model](./pack_carton.py) uses **neither counting bound** as a
constraint. It solves the original geometry. An allowed-tuples table links
one orientation index to the three side lengths of each box. For each pair,
a Boolean disjunction selects at least one of six directed inequalities.
One-way implications suffice: a true literal enforces its inequality, and
every separated pair admits a true witness.

| Before presolve | Derivation | Count |
| :--- | :--- | ---: |
| Integer variables | 11 boxes, each with 3 starts, 3 lengths and 1 orientation | 77 |
| Boolean witnesses | 6 directions for each of 55 pairs | 330 |
| Linear constraints | 33 upper wall bounds + 330 guarded separations + 8 ordering + 3 reflection bounds | 374 |
| Other constraints | 11 orientation tables + 55 disjunctions | 66 |
| **Totals** | **407 variables, 440 constraints** | |

The variable domains enforce the lower walls. Reflecting the entire packing
about each midplane as needed puts the AMS HT centre in the lower half on
each axis: $2s_{Aj}+d_{Aj}\le C_j$. Then relabel the nine identical boxes
in lexicographic order of orientation and lower corner. Strict ordering is
safe because two positive-volume boxes cannot share a lower corner.

The [recorded unrestricted run](./solver_run.txt) used Python 3.13.7,
OR-Tools 9.14.6206, one worker, seed 1, linearization level 0, no objective
and no time limit.

| Status | Branches | Conflicts | Boolean propagations | Integer propagations | Wall time |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `INFEASIBLE` | 57,743 | 17,396 | 1,265,127 | 394,202 | 0.891853 s |

These are statistics for **one unrestricted solve**, not totals for the
1,320 replays. Branches are search decisions, not physical layouts. The
replays reuse the same model; the mathematical proofs do not depend on it.

## Reproduce the result

Use Python 3.13 in a fresh virtual environment. Run from the repository root.
The first check needs no third-party packages.

```sh
python grid_check.py
python -m pip install -r requirements.txt
python pack_carton.py
python verify_orientations.py
```

| Check | Expected result |
| :--- | :--- |
| [Grid checker](./grid_check.py) | [Recorded count](./grid_run.txt): at least 177 required, at most 168 available. |
| [Full model](./pack_carton.py) | `INFEASIBLE`. Add `--log` for the full search trace. |
| [Orientation replay](./verify_orientations.py) | 1,320 `INFEASIBLE` results and a byte-for-byte match to the [reference CSV](./orientation_checks.CSV). |

The replay checks the measurements against the model, solves every case
**before reading the CSV**, and exits nonzero on any mismatch or unproven
case. To keep a separate copy, use `python verify_orientations.py --output reproduced.csv`
with a new filename. The reference CSV uses CRLF record endings.

```text
SHA-256  orientation_checks.CSV
93420fdeca41b4a287d7c482da84d1936ffb1ced47889062abe704598c2e00c3
```

Timing can vary. `UNKNOWN` is not a proof. A feasible result would instead
require a placement, which the full program independently checks before
exporting JSON and an interactive Plotly view. The [pinned dependencies](./requirements.txt)
include Plotly for that branch only.
