#!/usr/bin/env python3
"""Check the two replays, numerical manuscript tables and the I9 illustration.

Run both wrappers first, or pass --recorded to inspect the archived results.
This read-only audit adapts the
cross-certificate comparisons of the Claude Fable 5.2 referee, adding
direct checks of the TeX source and an independent point-charge calculation.
It never supplies a bound to either verifier or to Lean.
"""

import argparse
import csv
import hashlib
import json
import math
import re
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARB = ROOT / "verifiers" / "arb"
SECOND = ROOT / "verifiers" / "independent" / "out"


def require(ok, name):
    if not ok:
        raise ValueError(name)


def ball(value):
    """Read the exact rational hull of a serialized Arb enclosure."""
    mid, sep, radius = value.strip().strip("[]").partition("+/-")
    mid = Q(mid.strip() or "0")
    radius = Q(radius.strip()) if sep else Q(0)
    require(radius >= 0, "negative interval radius")
    return mid - radius, mid + radius


def pair(bounds):
    return Q(bounds[0]), Q(bounds[1])


def common(*intervals):
    low = max(x[0] for x in intervals)
    high = min(x[1] for x in intervals)
    require(low <= high, "disjoint intervals")
    return low, high


def compare(atom, i9, i3, fab, source):
    """Match shared scalars, row encodings, group data and summaries exactly."""
    compared, matched, transfers = [], [], []

    def real(name, *ranges):
        intervals = [r for r in ranges if r is not None]
        low = min(x[0] for x in intervals)
        high = max(x[1] for x in intervals)
        require(max(x[0] for x in intervals) <= min(x[1] for x in intervals), name)
        # Use integer/rational comparisons even for this width diagnostic.
        require((high - low) * 10**23 <= max(abs(low), abs(high)), name + " width")
        compared.append(name)

    def integer(name, first, second):
        require(first == second, f"{name} differs ({first!r}, {second!r})")
        matched.append(name)

    require(
        fab["ledgers_run"] and all(c["ok"] for c in fab["scalar_checks"]),
        "incomplete independent run",
    )
    require(fab["i9"]["ok"] and fab["int3"]["ok"], "independent ledgers")
    for name in ("i9", "int3"):
        require(fab[name]["matches_frozen_gate1_5_values"], name + " regression values")
        require(all(fab[name]["strict_inequalities"].values()), name + " strict comparisons")

    sc = {c["id"]: c for c in fab["scalar_checks"]}
    own_d = fab["g1_derived"]["own-integer-kernel"]
    mp_d = fab["g1_derived"]["mpmath.iv"]
    ge = fab["g1_exact"]
    require(
        fab["PASS"] is True
        and len(sc)
        == len(fab["scalar_checks"])
        == fab["scalar_checks_passed"]
        == fab["scalar_checks_total"]
        == 58,
        "independent scalar census",
    )

    # atom
    A, B = atom["A_expanded_divided_differences"], atom["B_divergence_poles"]
    for k in A:
        a, b = ball(A[k]), ball(B[k])
        if not (max(a[0], b[0]) <= min(a[1], b[1])):
            raise ValueError("Arb paths A and B disjoint: " + k)

    def both(k):
        return common(ball(A[k]), ball(B[k]))

    def lhs(cid, side="lhs"):
        c = sc[cid]
        return pair(c["own_" + side]), pair(c["mpmath_" + side])

    table = [
        ("mu (trial energy)", "energy", "G1.mu", None, ge["mu"]),
        ("J (weighted residual)", "weighted", "G1.J", "J", ge["J"]),
        ("R_star", "R_star", None, "R_star", None),
        ("leakage epsilon", "leakage_upper", "G1.leak", "eps", None),
        ("affinity lower end g", "affinity_lower", "G1.A_lo", "gap", None),
        ("affinity upper end", "affinity_upper", "G1.A_hi", "A_hi", None),
        ("lower bound on e_2", "e2_lower", "G1.e2", "e2_low", None),
        ("s2 = <r^2+s^2>", "s2", "G1.s2", None, ge["s2"]),
        ("s4 = <r^4+s^4>", "s4", "G1.s4", None, ge["s4"]),
        ("dipole square", "dipole2", "G1.D2", None, ge["D2"]),
        ("count beyond 19", "past_19", "G1.tail19", None, ge["tails"]["count_19"]),
        ("count beyond 24", "past_24", "G1.tail24", None, ge["tails"]["count_24"]),
        ("count beyond 30", "past_30", "G1.tail30", None, ge["tails"]["count_30"]),
        ("count beyond 38", "past_38", "G1.tail38", None, ge["tails"]["count_38"]),
        ("count beyond 40", "past_40", "G1.tail40", None, ge["tails"]["count_40"]),
        ("r^2 beyond 38", "past_38_r2", "G1.tail_r2_38", None, ge["tails"]["r2_38"]),
    ]
    for name, akey, cid, dkey, exact in table:
        own = mpi = None
        if cid is not None:
            own, mpi = lhs(cid)
        if dkey is not None:
            o2, m2 = pair(own_d[dkey]), pair(mp_d[dkey])
            if own is None:
                own, mpi = o2, m2
            else:  # both sources exist: they must agree too
                own, mpi = common(own, o2), common(mpi, m2)
        real("atom: " + name, both(akey), own, mpi, None if exact is None else pair(exact))
    # exact rational mu: identical fraction, compared through Fable's SHA-256 of "num/den"
    integer(
        "atom: exact rational mu (sha256 of num/den)",
        hashlib.sha256(atom["mu_exact"].encode()).hexdigest(),
        ge["mu_exact_sha256"],
    )
    integer("atom: witness sha256", atom["witness_sha256"], fab["witness_sha256"])
    integer("atom: terms before exchange", atom["terms_before_exchange"], ge["terms"])
    # energy_error = affinity_upper - affinity_lower
    ee = ball(B["energy_error"])
    fe = (
        pair(own_d["A_hi"])[0] - pair(own_d["gap"])[1],
        pair(own_d["A_hi"])[1] - pair(own_d["gap"])[0],
    )
    fm = (
        pair(mp_d["A_hi"])[0] - pair(mp_d["gap"])[1],
        pair(mp_d["A_hi"])[1] - pair(mp_d["gap"])[0],
    )
    real("atom: mu - e_2 bound (energy error)", ee, fe, fm)
    # hydrogen tails: same quantity in both suites
    for t in (10, 19, 24):
        a = ball(atom["transfers_B"][f"H_count_{t}"]["upper_estimate"])
        o, m = lhs(f"H.tail{t}")
        real(f"atom: hydrogen count beyond {t}", a, o, m)
    # transferred bounds: Astra uses the unrounded trial integrals, Fable the rounded
    # lemma constants. So Astra <= Fable < ceiling is the correct relation.
    for akey, cid in [
        ("count_19", "X.count19"),
        ("count_24", "X.count24"),
        ("count_30", "X.count30"),
        ("count_40", "X.count40"),
        ("clipped_s2_38", "X.second38"),
        ("clipped_s2_46", "X.second46"),
        ("clipped_s4_38", "X.fourth38"),
        ("clipped_dipole2_38", "X.dipole38"),
    ]:
        for path in ("transfers_A", "transfers_B"):
            t = atom[path][akey]
            a = ball(t["upper_estimate"])
            o, m = lhs(cid)
            ceil = Q(t["ceiling"])
            require(a[1] <= min(o[0], m[0]) and max(o[1], m[1]) < ceil, akey)
            for side in lhs(cid, "rhs"):
                require(side[0] <= ceil <= side[1], akey + " ceiling")
            transfers.append((akey, path))

    # I9 scalars
    s = i9["scalars"]
    for name, akey, cid, side in [
        ("shell w = pi^2/(8*19^2)", "shell", "I9.w", "lhs"),
        ("shell saving 0.008 B(19) sin^2(1.4)", "saving_gain", "I9.shell", "lhs"),
        ("touched gain 0.17 B(9.5) sin^2", "touch_gain", "I9.touched", "lhs"),
        ("touched deficit 1/19 - 2/57", "touch_deficit", "I9.touched", "rhs"),
        ("mixed coefficient 2/3 + ...", "mixed_coefficient_squared_upper", "I9.mixed", "lhs"),
        ("trial cut cost", "trial_charge", "I9.cut", "lhs"),
    ]:
        o, m = lhs(cid, side)
        real("I9: " + name, ball(s[akey]), o, m)
    o, m = lhs("I9.K")
    real("I9: outer kinetic constant", ball(i9["outer"]["K"]), o, m)

    def g(r, R):
        return 2 / (r + R) - 1 / r

    near = min(g(Q(419, 5) - 38, 38), g(Q(2 * 263 + 38), 38))
    far = min(g(Q(419, 10), 38), g(Q(2 * 11000 + 263), 38))
    real(
        "I9: near gain (exact rational by referee)",
        ball(s["near_gain"]),
        (near, near),
        (near, near),
    )
    real("I9: far gain (exact rational by referee)", ball(s["far_gain"]), (far, far), (far, far))
    kin = Q("1.4") ** 2 / 512
    real("I9: kinetic constant 1.4^2/512 (exact)", ball(s["kinetic"]), (kin, kin), (kin, kin))
    S = i9["scale"]
    for cid, label, fn, target in [
        ("I9.switch", "inner switch cost (ceil)", math.ceil, i9["outer"]["inner_cost"]),
        ("I9.outer1", "single distant coefficient (floor)", math.floor, i9["outer"]["single"]),
        ("I9.outer2", "multiple distant cost (ceil)", math.ceil, i9["outer"]["multiple_cost"]),
        ("I9.cut", "trial cut cost (ceil)", math.ceil, 117254),
    ]:
        for eng in ("own", "mpmath"):
            lo_, hi_ = pair(sc[cid][eng + "_lhs"])
            vals = {fn(lo_ * S), fn(hi_ * S)}
            integer(
                f"I9: {label}, Fable {eng}", target, vals.pop() if len(vals) == 1 else sorted(vals)
            )
    # I9 ledger
    f9 = fab["i9"]["summary"]
    a9 = i9["summary"]
    for name, a, b in [
        ("lower bound 13 electrons", a9["lower_N_minus_2"], f9["lower_13"]),
        ("lower bound 14 electrons", a9["lower_N_minus_1"], f9["lower_14"]),
        (
            "inner lower bound 15 electrons (after switch)",
            a9["inner_lower_N"],
            f9["lower_15_inner_before_switch"] - f9["inner_cost"],
        ),
        ("upper bound 14 electrons", a9["upper_N_minus_1"], f9["upper_14"]),
        ("upper bound 16 electrons", a9["upper_N_plus_1"], f9["upper_16"]),
        ("reserve prior", a9["reserves"]["prior"], f9["prior"]),
        ("reserve inner", a9["reserves"]["inner"], f9["inner"]),
        ("reserve pair", a9["reserves"]["pair"], f9["pair"]),
        (
            "single distant coefficient",
            a9["reserves"]["single_coefficient"],
            f9["outer_coefficient"],
        ),
        ("reserve multiple distant", a9["reserves"]["multiple"], f9["outer_two"]),
        ("inner switch cost", i9["outer"]["inner_cost"], f9["inner_cost"]),
        ("multiple distant cost", i9["outer"]["multiple_cost"], f9["two_cost"]),
        ("minimizing occupation 13", a9["minimizing_occupations"]["13"], str(f9["min_13"])),
        ("minimizing occupation 14", a9["minimizing_occupations"]["14"], str(f9["min_14"])),
        ("minimizing occupation 15", a9["minimizing_occupations"]["15"], str(f9["min_15"])),
        ("row counts by k", i9["counts_by_k"], f9["counts"]),
        ("total rows", len(i9["cases"]) + len(i9["holes"]), f9["rows"]),
    ]:
        integer("I9: " + name, a, b)
    body = (source / "i9_rows.csv").read_bytes().split(b"\n", 1)[1]
    integer(
        "I9: Fable CSV body sha256 equals certificate rows_sha256",
        hashlib.sha256(body).hexdigest(),
        fab["i9"]["rows_sha256"],
    )
    frows = {}
    with (source / "i9_rows.csv").open() as fh:
        for r in csv.DictReader(fh):
            row_key = (r["k"], r["holes"], r["ext"], r["near"], r["numbers"])
            require(row_key not in frows, "duplicate I9 key")
            frows[row_key] = int(r["lower_1e-12Ha"])
    arows = {(str(k), "0", str(t), str(near), occ): v for k, t, near, occ, v in i9["cases"]}
    arows.update({(str(k), str(h), "", "", ""): v for k, h, v in i9["holes"]})
    differing = sum(1 for k in set(arows) | set(frows) if arows.get(k) != frows.get(k))
    integer(f"I9: rows differing between Astra and Fable (of {len(arows)})", differing, 0)
    integer("I9: row key sets identical", len(set(arows) ^ set(frows)), 0)
    h = hashlib.sha256()
    for kk in sorted(arows, key=lambda t: tuple(map(str, t))):
        h.update((",".join(kk) + f",{arows[kk]}\n").encode())
    integer("I9: Fable rows_sha256 rebuilt from Arb rows", h.hexdigest(), fab["i9"]["rows_sha256"])
    integer(
        "I9: Fable engines identical (384-bit vs mpmath.iv)",
        [fab["i9"]["engines_identical_rows"], fab["i9"]["rows_differing_between_engines"]],
        [True, 0],
    )

    # Int3 scalars
    s3 = i3["scalars"]
    for name, akey, cid, side in [
        ("shell pi^2/(8*22^2)", "shell_exact", "Int3.w", "lhs"),
        ("touched gain 0.14 (0.527751-1/3) sin^2(0.79)", "touch_gain", "Int3.touched", "lhs"),
        ("touched deficit 1/36 - 1/70", "touch_deficit", "Int3.touched", "rhs"),
        ("trial cut cost", "trial_charge", "Int3.cut", "lhs"),
    ]:
        o, m = lhs(cid, side)
        real("Int3: " + name, ball(s3[akey]), o, m)
    o, m = lhs("Int3.K")
    real("Int3: outer kinetic constant", ball(i3["outer"]["K"]), o, m)
    price = Q("0.14") * Q("0.79") ** 2 / 72
    real(
        "Int3: touch price 0.14*0.79^2/72 (exact)",
        ball(s3["touch_price"]),
        (price, price),
        (price, price),
    )
    for idx, r in enumerate((Q(100), Q(960))):
        v = g(r, 46)
        real(f"Int3: near endpoint g({r}) (exact)", ball(s3["near_endpoints"][idx]), (v, v), (v, v))
    for idx, r in enumerate((Q(73), Q(26457))):
        v = g(r, 46)
        real(f"Int3: far endpoint g({r}) (exact)", ball(s3["far_endpoints"][idx]), (v, v), (v, v))
    axial = Q(1, 898) + Q(4, 898 + 92) - Q(4, 898 + 46)
    real(
        "Int3: axial sharpness example (exact)",
        ball(s3["axial_example"]),
        (axial, axial),
        (axial, axial),
    )
    S3 = i3["scale"]
    for cid, label, fn, target in [
        ("Int3.switch", "inner switch cost (ceil)", math.ceil, i3["outer"]["inner_cost"]),
        ("Int3.outer1", "single distant coefficient (floor)", math.floor, i3["outer"]["single"]),
        ("Int3.cut", "trial cut cost (ceil)", math.ceil, s3["trial_charge_rounded"]),
    ]:
        for eng in ("own", "mpmath"):
            lo_, hi_ = pair(sc[cid][eng + "_lhs"])
            vals = {fn(lo_ * S3), fn(hi_ * S3)}
            integer(
                f"Int3: {label}, Fable {eng}",
                target,
                vals.pop() if len(vals) == 1 else sorted(vals),
            )
    # Int3 ledger
    f3 = fab["int3"]["summary"]
    a3 = i3["summary"]
    for name, a, b in [
        ("lower bound 18 electrons", a3["lower_N_minus_2"], f3["L18"]),
        ("lower bound 19 electrons", a3["lower_N_minus_1"], f3["L19"]),
        ("inner lower bound 20 electrons (after switch)", a3["inner_lower_N"], f3["L20_inner"]),
        ("upper bound 19 electrons", a3["upper_N_minus_1"], f3["U19"]),
        ("upper bound 21 electrons", a3["upper_N_plus_1"], f3["U21"]),
        ("reserve prior", a3["reserves"]["prior"], f3["charge_gap"]),
        ("reserve inner", a3["reserves"]["inner"], f3["inner_gap"]),
        ("reserve pair", a3["reserves"]["pair"], f3["pair_gap"]),
        (
            "single distant coefficient",
            a3["reserves"]["single_coefficient"],
            f3["one_outer_coefficient"],
        ),
        ("reserve multiple distant", a3["reserves"]["multiple"], f3["multi_outer_gap"]),
        ("inner switch cost", i3["outer"]["inner_cost"], f3["inner_switch_cost"]),
        (
            "multiple distant cost",
            i3["outer"]["multiple_cost"],
            f3["charge_gap"] - f3["multi_outer_gap"],
        ),
        (
            "minimizing occupation 20",
            a3["minimizing_occupations"]["20"],
            f3["worst_inner_pattern"].replace(" ", ""),
        ),
        ("cases", len(i3["cases"]), f3["cases"]),
        ("group rows", len(i3["groups"]), f3["group_rows"]),
        ("hole rows", len(i3["holes"]), f3["hole_rows"]),
        ("minimum over hole rows", min(v for _, _, v in i3["holes"]), f3["empty_min"]),
    ]:
        integer("Int3: " + name, a, b)
    fh_ = fab["int3"]["hole_rows"]
    ah_ = {f"{k},{holes}": v for k, holes, v in i3["holes"]}
    integer(
        "Int3: hole rows differing (of 36)",
        sum(1 for k in set(fh_) | set(ah_) if fh_.get(k) != ah_.get(k)),
        0,
    )
    hsh = hashlib.sha256()
    for k, t, near, occ, v in i3["cases"]:
        hsh.update(f"{k},{t},{near},{occ},{v}\n".encode())
    integer(
        "Int3: Fable cases_sha256 rebuilt from Arb's 270,062 cases",
        hsh.hexdigest(),
        fab["int3"]["cases_sha256"],
    )
    fgroups = {}
    with (source / "int3_groups.csv").open() as fh:
        for r in csv.DictReader(fh):
            group_key = tuple(int(r[name]) for name in ("k", "t", "near", "s"))
            require(group_key not in fgroups, "duplicate Int3 group")
            fgroups[group_key] = (
                int(r["lower_nHa"]),
                r["arg_min"].replace(" ", ""),
                int(r["count"]),
            )
    agroups = {(k, t, near, ex): (v, occ, cnt) for k, t, near, ex, v, occ, cnt in i3["groups"]}
    integer("Int3: group keys identical", len(set(agroups) ^ set(fgroups)), 0)
    integer(
        "Int3: group minima differing (of 155)",
        sum(1 for k in agroups if agroups[k][0] != fgroups.get(k, (None,))[0]),
        0,
    )
    integer(
        "Int3: group counts differing (of 155)",
        sum(1 for k in agroups if agroups[k][2] != fgroups.get(k, (None, None, None))[2]),
        0,
    )
    integer(
        "Int3: group minimizers differing (of 155)",
        sum(1 for k in agroups if agroups[k][1] != fgroups.get(k, (None, None))[1]),
        0,
    )
    integer(
        "Int3: Fable engines identical tables (384-bit vs mpmath.iv)",
        [
            fab["int3"]["engines_identical_tables"],
            fab["int3"]["table_entries_differing_between_engines"],
        ],
        [True, 0],
    )
    # Astra's own group table against Astra's own cases
    best = {}
    for k, t, near, occ, v in i3["cases"]:
        key = (k, t, near, k - t - (12 - occ.count("1")))
        if key not in best or v < best[key]:
            best[key] = v
    integer(
        "Int3: Astra groups equal minima of Astra cases",
        sum(1 for k in agroups if best.get(k) != agroups[k][0]) + len(set(best) ^ set(agroups)),
        0,
    )
    require(len(arows) == len(frows) == 10686, "I9 row census")
    require(
        len(ah_) == len(fh_) == 36 and len(fgroups) == len(agroups) == 155,
        "Int3 group and hole census",
    )
    require(sum(r[2] for r in agroups.values()) == len(i3["cases"]) == 270062, "Int3 case census")
    counts = len(compared), len(matched), len(transfers)
    require(counts == (41, 64, 16), f"cross-check counts {counts}")
    print(
        f"PASS  {counts[0]} scalar overlaps, {counts[1]} exact comparisons, "
        f"{counts[2]} directed transfers"
    )
    print("PASS  10,686 I9 rows, Int3 digest of 270,062 cases, 36 hole rows, 155 groups")


def compact(tex):
    for mark in (r"\,", r"\(", r"\)", r"\addlinespace"):
        tex = tex.replace(mark, "")
    return "".join(tex.split())


def table(tex, name, nrows, width):
    """Extract the cells of one booktabs table, stripping only TeX spacing."""
    raw = tex.split(r"\label{tab:" + name + "}", 1)[1].split(r"\end{tabular*}", 1)[0]
    rows = [
        compact(line).removesuffix(r"\\").split("&") for line in raw.splitlines() if "&" in line
    ]
    require(
        len(rows) == nrows + 1 and all(len(row) == width for row in rows),
        f"{name} table dimensions",
    )
    return rows[1:]


def equation(tex, name):
    return compact(tex.split(r"\label{eq:" + name + "}", 1)[1].split(r"\end{equation}", 1)[0])


def decimal(text):
    return Q(re.sub(r"\\cdot10\^\{(-?\d+)\}", r"e\1", text))


def geometry(tex, i9, i3):
    scales = table(tex, "scales", 9, 3)
    for name, cert, col, spacing, radius, site, trial, tau in (
        ("I9", i9, 1, Q("83.8"), 263, (19, 38), (30, 41), 24),
        ("Int3", i3, 2, Q(146), 457, (24, 46), (40, 60), 23),
    ):
        thm = tex.split(r"\label{thm:" + name + "}", 1)[1].split(r"\end{theorem}", 1)[0]
        coords = re.findall(r"\((-?\d+),(-?\d+),(-?\d+)\)", thm)
        points = [list(map(int, p)) for p in coords]
        require(points == cert["points"] and len(points) == cert["protons"], name + " site order")
        distances = [sum((x - y) ** 2 for x, y in zip(a, b)) for a, b in combinations(points, 2)]
        minimum = min(distances)
        require(
            minimum >= spacing**2 and 2 * max(site[1], trial[1]) < spacing, name + " disjoint balls"
        )
        require(all(sum(x * x for x in p) <= radius**2 for p in points), name + " maximum radius")
        cells = [row[col] for row in scales]
        require(
            cells[0] == f"{len(points)},{cert['missing']}"
            and int(cells[1]) == minimum
            and Q(cells[2]) == spacing
            and int(cells[3]) == radius
            and tuple(map(int, cells[4].split(","))) == site
            and tuple(map(int, cells[5].split(","))) == trial
            and int(cells[6]) == cert["outer"]["D"]
            and int(cells[7]) == tau
            and 10 ** int(cells[8].removeprefix("10^").strip("{}")) == cert["scale"],
            name + " parameter table",
        )
    print("PASS  Theorem coordinates, 102 distances, 21 radii and geometry table")


def point_charge(tex, i9, i3, affinity):
    """Certify each illustrated minimizer with integers and both interval libraries."""
    from flint import arb, ctx
    from mpmath import iv

    ctx.prec = 192
    iv.prec = 256
    picture = tex.split(r"\begin{tikzpicture}", 1)[1].split(r"\end{tikzpicture}", 1)[0]
    parsed = re.findall(r"(\d+)/(-?\d+)/(-?\d+)(?=,|\})", picture.split(r"\idx/\xc/\yc in", 1)[1])
    require(
        [[int(i), int(x), int(y), 0] for i, x, y in parsed]
        == [[i, *p] for i, p in enumerate(i9["points"])],
        "Figure 1 coordinates",
    )
    panels = re.findall(r"/(\d+)/(\d+)/(\d+)/(bound|unbound)", picture)
    require(
        panels
        == [("14", "31", "5", "bound"), ("15", "287", "6", "unbound"), ("16", "508", "7", "bound")],
        "Figure 1 panels",
    )
    f = 10**15
    for data, targets in ((i9, {5: 31, 6: 287, 7: 508}), (i3, {7: 127, 9: 4088})):
        points = data["points"]
        sites = range(len(points))
        d2 = {
            (i, j): sum((x - y) ** 2 for x, y in zip(points[i], points[j]))
            for i, j in combinations(sites, 2)
        }
        weights = {
            key: (math.isqrt(f * f // d), 1 / arb(d).sqrt(), 1 / iv.sqrt(d))
            for key, d in d2.items()
        }
        if data is i9:
            require(
                {k for k, v in d2.items() if v == 7033} == {(2, 5), (3, 6)}, "I9 shortest pairs"
            )
            for i, j in ((2, 5), (3, 6)):
                a, b = [",".join(map(str, points[u][:2])) for u in (i, j)]
                require(f"({a})--({b})" in picture, "Figure 1 highlighted edge")
        winners = {}
        for k, mask in targets.items():
            sums = {}
            for subset in combinations(sites, k):
                edges = [weights[pair] for pair in combinations(subset, 2)]
                sums[sum(1 << i for i in subset)] = tuple(map(sum, zip(*edges)))
            x, a, m = sums[mask]
            y = x + math.comb(k, 2)
            for j, (u, b, n) in sums.items():
                if j != mask:
                    require(y < u and a < b and m < n, f"mask {mask} versus {j}")
            winners[k] = (Q(x, f), Q(y, f), a, m)
        if data is i9:
            lo, hi = affinity
            for i, j in ((6, 5), (5, 7)):
                # E_i - E_j = V_i - V_j + (j-i) A. Take the adverse endpoint.
                offset = (j - i) * (lo if j > i else hi)
                lower, _, a, m = winners[i]
                _, upper, b, n = winners[j]
                require(
                    lower - upper + offset > 0
                    and (a - b) * offset.denominator + offset.numerator > 0
                    and (m - n) * offset.denominator + offset.numerator > 0,
                    f"E_{i} > E_{j}",
                )
    print("PASS  Figure 1, I9 masks 31/287/508 and point-charge order, Int3 trial masks 127/4088")


def atom_tables(tex, atom):
    """Use the unrounded enclosures for each check against a paper bound."""
    a = atom["A_expanded_divided_differences"]
    b = atom["B_divergence_poles"]
    eq = equation(tex, "affinity")
    numbers = list(map(decimal, re.findall(r"-?\d+\.\d+(?:\\cdot10\^\{-?\d+\})?", eq)))
    require(len(numbers) == 9, "short enclosures")
    mu0, mu1, j0, j1, r, eps, error, lo, hi = numbers
    require(lo == Q("0.0277510165") and hi == Q("0.027751071"), "affinity endpoints")
    require(mu0 < Q(atom["mu_exact"]) < mu1, "exact quotient")
    for path in (a, b):
        for name, left, right in (
            ("energy", mu0, mu1),
            ("weighted", j0, j1),
            ("R_star", 0, r),
            ("leakage_upper", 0, eps),
            ("energy_error", 0, error),
            ("affinity_lower", lo, hi),
            ("affinity_upper", lo, hi),
        ):
            lower, upper = ball(path[name])
            require(left < lower <= upper < right, name + " in the affinity display")
        require(eps < Q("2e-6"), "transfer threshold")
    t = table(tex, "moments", 9, 3)
    for row, key, transferred in zip(
        t,
        (
            "past_19",
            "past_24",
            "past_30",
            "past_38",
            "past_40",
            "past_38_r2",
            "s2",
            "s4",
            "dipole2",
        ),
        (
            ("count_19",),
            ("count_24",),
            ("count_30",),
            (),
            ("count_40",),
            (),
            ("clipped_s2_38", "clipped_s2_46"),
            ("clipped_s4_38",),
            ("clipped_dipole2_38",),
        ),
        strict=True,
    ):
        require(max(ball(x[key])[1] for x in (a, b)) < decimal(row[1]), key + " trial bound")
        for target in transferred:
            ceiling = Q(re.match(r"[\d.]+", row[2]).group())
            for branch in ("transfers_A", "transfers_B"):
                cert = atom[branch][target]
                require(
                    ball(cert["upper_estimate"])[1] < ceiling == Q(cert["ceiling"]),
                    target + " transferred limit",
                )
    post = compact(tex.split(r"\label{tab:moments}", 1)[1].split(r"\section{", 1)[0])
    for key, ceiling in (
        ("count_19", "0.000422078"),
        ("count_30", "0.0000114882"),
        ("clipped_dipole2_38", "23.4830"),
    ):
        require(
            ceiling in post
            and all(
                ball(atom[k][key]["upper_estimate"])[1] < Q(ceiling)
                for k in ("transfers_A", "transfers_B")
            ),
            key + " example",
        )
    print("PASS  Atomic quotient, residual, leakage, affinity, trial and transferred moment bounds")
    return lo, hi


def ledger_tables(tex, i9, i3):
    cases = table(tex, "cases", 6, 5)
    bounds = table(tex, "reserves", 8, 3)
    mev = table(tex, "mev", 5, 3)
    text = compact(tex)
    outer_text = text.split(r"\label{sec:outercases}", 1)[1].split(r"\label{sec:conclusion}", 1)[0]
    for name, data, col in (("I9", i9, 1), ("Int3", i3, 2)):
        scale = data["scale"]
        s = data["summary"]
        g = s["reserves"]
        outer = data["outer"]
        for field in ("cases", "holes", "groups"):
            if field not in data:
                continue
            body = json.dumps(sorted(data[field]), separators=(",", ":")).encode("ascii")
            require(
                hashlib.sha256(body).hexdigest() == data[field + "_sha256"],
                name + " " + field + " digest",
            )
        rows = [row for row in cases if row[0] == name]
        n = data["missing"]
        require(len(rows) == 3, name + " case table")
        for j, row in enumerate(rows):
            k = n - data["protons"] - 2 + j
            vals = [r[-1] for r in data["cases"] if r[0] == k]
            holes = [r[-1] for r in data["holes"] if r[0] == k]
            require(
                list(map(int, row[1:])) == [k, len(vals), min(vals), min(holes)], name + f" k={k}"
            )
            require(
                len(vals) == data["counts_by_k"][j] and len(holes) == data["protons"],
                name + " counts",
            )
            low = min(min(vals), min(holes))
            require(
                low
                == [
                    s["lower_N_minus_2"],
                    s["lower_N_minus_1"],
                    s["inner_lower_N"] + outer["inner_cost"],
                ][j],
                name + " ledger minimum",
            )
        keys = (
            "lower_N_minus_2",
            "upper_N_minus_1",
            "lower_N_minus_1",
            "inner_lower_N",
            "upper_N_plus_1",
        )
        x, y, z, u, v = [s[k] for k in keys]
        require(
            [int(row[col]) for row in bounds] == [x, y, z, u, v, x - y, u - y, z - v],
            name + " energy table",
        )
        require(
            [g[k] for k in ("prior", "inner", "pair", "single_coefficient", "multiple")]
            == [x - y, u - y, z - v, outer["single"], x - y - outer["multiple_cost"]]
            and min(g.values()) > 0,
            name + " reserve arithmetic",
        )
        occ = s["minimizing_occupations"][str(n)]
        require(
            occ in text
            and any(
                k == n - data["protons"] and t == 0 and o == occ and val == u + outer["inner_cost"]
                for k, t, _, o, val in data["cases"]
            ),
            name + " occupation",
        )
        for value in (outer["multiple_cost"], g["multiple"]):
            require(str(value) in outer_text, name + " multiple escape")
        require(f"{outer['inner_cost']}/S" in text, name + " inner debit")
        for row, key in zip(mev, ("prior", "inner", "pair", "single", "multiple"), strict=True):
            if key == "single":
                a = row[col].removesuffix("/T")
                require(
                    row[col] == data["rounded_display"]["single_Ha"]
                    and Q(a) * scale == g["single_coefficient"]
                    and r"\gamma=" + a in outer_text,
                    name + " singleton",
                )
            else:
                q = Q(g[key], scale) * Q("27211.386245981")
                require(
                    abs(Q(row[col]) - q) < Q("5e-7")
                    and row[col] == data["rounded_display"][key + "_meV"],
                    name + " meV " + key,
                )
    print("PASS  Six case minima, six hole minima, signed energy bounds, ten reserves and displays")


def rounding_checks(tex, i9, i3):
    """Selected margins in the text and the complete Int3 rounding lists."""
    text = compact(tex).replace("\\ ", "")
    a, b = i9["scalars"], i3["scalars"]
    scalar_tests = (
        (a["saving_gain"], "0.00348670", a["shell"]),
        (a["touch_gain"], "0.0182381", a["touch_deficit"]),
        (b["touch_gain"], "0.0137344", b["touch_deficit"]),
    )
    for plus, bound, minus in scalar_tests:
        require(
            bound in text and ball(plus)[0] > Q(bound) > ball(minus)[1], "strict saving " + bound
        )
    for key, value in (
        (a["mixed_coefficient_squared_upper"], "0.770932"),
        (b["shell_exact"], "0.002549"),
        (b["touch_price"], "0.001214"),
        (i9["outer"]["K"], "993.952"),
        (i3["outer"]["K"], "1323.624"),
    ):
        require(value in text and ball(key)[1] < Q(value), "upper bound " + value)
    for field, literal in (("near", "0.000946"), ("far", "0.00003766")):
        require(
            literal in text
            and min(ball(e)[0] for e in b[field + "_endpoints"]) >= Q(literal)
            and Q(literal) * i3["scale"] == b[field],
            field + " endpoints",
        )
    for data in (i9, i3):
        s = data["scalars"]
        check = s["trial_patterns"]
        require(
            all(str(x) in text for x in check.values()) and check["minimum_difference_units"] > 0,
            "trial patterns",
        )
        require(",".join(map(str, s["trial_masks"])) in text, "trial mask list")
        require(
            data["outer"]["K_ceiling_units"]
            == math.ceil(ball(data["outer"]["K"])[1] * data["scale"]),
            "scaled K",
        )
    rounding = text.split(r"\label{sec:round}", 1)[1].split(r"\label{sec:comparisons}", 1)[0]
    # compact() removes spaces but leaves control-space commands as a backslash.
    rounding = rounding.replace(",\\", ",")

    def joined(values):
        return ",".join(map(str, values))

    for keys in (
        ("shell", "touch", "near", "far", "trial_charge_rounded"),
        ("hole_H", "hole_B1", "hole_B0"),
    ):
        require(joined(b[key] for key in keys) in rounding, "rounding list " + str(keys))
    for row in [*b["site_shell"].values(), *b["neutral_exterior"]]:
        require("(" + joined(row) + ")" in rounding, "integer rounding tuple " + str(row))
    for key in ("low", "high", "empty_charge", "touched_gap_charge"):
        require(str(b[key]) in rounding, "Int3 " + key)
    require(r"96\lev<2000" in text and b["radial_bins_per_center"] == 2000 - 96, "radial bin count")
    hydrogen, hydride = (
        tex.split(r"\label{sec:fields}", 1)[1]
        .split(r"\end{tabular}", 1)[0]
        .split(r"\midrule", 1)[1]
        .split(r"\bottomrule", 1)[0]
        .strip()
        .splitlines()
    )
    require(
        compact(hydrogen) == r"1&3&22.5&3\\" and compact(hydride) == r"2&50&3200&24\\",
        "field bounds table",
    )
    print(
        "PASS  Shell, mixed, screening and outer bounds, trial diagnostics and Int3 rounding lists"
    )


def hydride(tex, atom, radial):
    spec = atom["spectral_complement"]
    require(
        spec["bins"] == spec["trace_sign_checks"] == 14336 and "trace_on_square" not in spec,
        "per-bin check count or ambiguous trace field",
    )
    names = (
        "hs_squared_on_square",
        "hs_squared_tail_bound",
        "trace_on_square_upper",
        "trace_tail_bound",
        "hs_upper_bound",
        "exchange_upper_bound",
    )
    t = table(tex, "radial", 6, 2)
    for row, key in zip(t, names, strict=True):
        value = spec[key] if key != names[0] else spec[key][1]
        require(ball(value)[1] < Q(row[1]), "radial table " + key)
    s = compact(tex.split(r"\label{eq:A5}", 1)[1].split(r"\label{sec:repro}", 1)[0])
    require(ball(spec["sum_upper_bound"])[1] < Q("0.903") and "0.903" in s, "Arb spectral bound")
    direct = spec["direct_kernels"]
    require(
        direct["ordered_bin_pairs"] == 1606528
        and all(x in s for x in ("1606528", "14336", "0.745", "0.178"))
        and ball(direct["hs_upper_bound"])[1] < Q("0.745")
        and ball(direct["exchange_upper_bound"])[1] < Q("0.178"),
        "direct Arb enclosure",
    )
    require(
        radial["checks_passed"] == radial["checks_total"] == len(radial["checks"]) == 20
        and radial["PASS"]
        and all(c["pass"] for c in radial["checks"]),
        "full independent Appendix A",
    )
    require(
        radial["precision_bits"] == 256
        and radial["window_exponents"] == [-16, 12]
        and [e["bins"] for e in radial["method_S"]] == [14336, 114688, 458752]
        and radial["method_D"]["pairs"] == 1606528
        and radial["method_S_wide_window"]["window_exponents"] == [-24, 14],
        "independent grids",
    )
    require(
        Q(radial["method_S"][-1]["sum_upper"]) < Q("0.847152") and "0.847152" in s,
        "independent fine grid",
    )
    for key, k in (("hs_squared_tail_bound", "square_tail"), ("trace_tail_bound", "trace_tail")):
        common(ball(spec[key]), pair(radial[k]))
    for e in [*radial["method_S"], radial["method_D"], radial["method_S_wide_window"]]:
        require(Q(e["sum_upper"]) < 1, "radial test")
    print("PASS  Appendix A table, 14,336 signs, both direct grids and 20 independent tests")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    labels = re.findall(r"\\label\{([^{}]+)\}", tex)
    require(len(labels) == len(set(labels)), "duplicate TeX label")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--recorded",
        action="store_true",
        help="use the archived independent results instead of fresh wrapper output",
    )
    recorded = parser.parse_args().recorded
    if recorded:
        source = ROOT / "evidence" / "independent"
        print("Comparing archived results only. No interval replay is performed by this command.")
    else:
        source = SECOND
        print("Comparing verifier outputs in verifiers/ against the manuscript.")
    inputs = [
        source / n
        for n in (
            "independent_certificate.json",
            "appendix_a_check.json",
            "i9_rows.csv",
            "int3_groups.csv",
        )
    ]
    if not all(p.is_file() for p in inputs):
        if recorded:
            raise SystemExit("The independent snapshot under evidence/ is incomplete.")
        raise SystemExit("Run sh verifiers/independent/run.sh to completion first.")
    atom, i9, i3 = [
        json.loads((ARB / "data" / f"cert_{name}.json").read_bytes())
        for name in ("atom", "I9", "Int3")
    ]
    fab, radial = [json.loads(p.read_bytes()) for p in inputs[:2]]
    digest = hashlib.sha256((ARB / "data" / "trial.json").read_bytes()).hexdigest()
    require(
        digest == atom["witness_sha256"] == fab["witness_sha256"] and digest in tex,
        "witness digest",
    )
    require(
        fab["script_sha256"]
        == hashlib.sha256((SECOND.parent / "verify_independent.py").read_bytes()).hexdigest(),
        "independent source",
    )
    compare(atom, i9, i3, fab, source)
    geometry(tex, i9, i3)
    affinity = atom_tables(tex, atom)
    ledger_tables(tex, i9, i3)
    rounding_checks(tex, i9, i3)
    hydride(tex, atom, radial)
    point_charge(tex, i9, i3, affinity)
    print("PASS  Release cross-checks complete")


if __name__ == "__main__":
    main()
