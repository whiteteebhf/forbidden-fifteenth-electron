"""Shared interval primitives, geometry, counting and threshold arithmetic."""

import json
from functools import reduce
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
from math import comb

from flint import arb, fmpq

if not __debug__:
    raise RuntimeError("Run with assertions enabled, including for direct certificate imports")

A_LO = fmpq(277510165, 10**10)
A_HI = fmpq(27751071, 10**9)
H_TAIL = fmpq(46, 10**8)


def down(x, scale):
    """Require a unique mathematical floor for every ball, including negative ones."""
    scaled = x * scale
    assert scaled.is_finite()
    n = scaled.floor().unique_fmpz()
    assert n is not None, scaled
    return int(n)


def up(x, scale):
    return -down(-x, scale)


def maximum(items):
    return reduce(arb.max, items)


def digest(rows):
    return sha256(json.dumps(sorted(rows), separators=(",", ":")).encode("ascii")).hexdigest()


def geometry(points, spacing, radius, cutoff):
    assert all(sum(x * x for x in p) <= radius**2 for p in points)
    d = {}
    squared = []
    for i, j in combinations(range(len(points)), 2):
        n = sum((x - y) ** 2 for x, y in zip(points[i], points[j]))
        squared.append(n)
        d[i, j] = d[j, i] = arb(n).sqrt()
    assert min(squared) >= spacing**2 and 2 * cutoff < spacing
    return d, min(squared)


def placements(m, n):
    """Exactly n extra internal electrons. Descending lexicographic occupancies."""
    count = 0
    for indices in combinations_with_replacement(range(m), n):
        occ = [1] * m
        for site in indices:
            occ[site] += 1
        count += 1
        yield tuple(occ)
    assert count == comb(m + n - 1, n)


def check_counts(rows, m, ks, expected):
    totals = []
    for k in ks:
        count = sum(r[0] == k for r in rows)
        assert count == comb(m + k - 1, k) + 2 * comb(m + k - 1, k - 1)
        totals.append(count)
    assert totals == expected
    assert len(rows) == sum(totals)
    assert len({(k, t, near, occ) for k, t, near, occ, _ in rows}) == len(rows)
    for k, t, near, occ, _ in rows:
        assert len(occ) == m and "0" not in occ and sum(map(int, occ)) + t == m + k
        assert 0 <= t <= k and near in (0, 1) and (t or not near)
    return totals


def check_trial_patterns(rows, m, ks, distances, price, scale):
    """Diagnostic only. Compare each single/double pattern to (12) before rounding."""
    gaps = []
    for k, t, _, occ, lower in rows:
        if t or max(occ) > "2":
            continue
        ions = [i for i, a in enumerate(occ) if a == "2"]
        assert len(ions) == k
        rhs = m * price - k * A_LO + sum(1 / distances[ij] for ij in combinations(ions, 2))
        gaps.append(down(rhs, scale) - lower)
    assert len(gaps) == sum(comb(m, k) for k in ks) and min(gaps) > 0
    return {"count": len(gaps), "minimum_difference_units": min(gaps)}


def trial_ids(mask, m, n):
    ids = [i for i in range(m) if (mask >> i) & 1]
    assert mask < (1 << m) and len(ids) == n - m
    return ids


def cut_price(tail, width):
    p = arb(tail)
    return arb.pi() ** 2 * p / (8 * width**2 * (1 - p))


def outer(m, n, d, radius, units):
    a, b = arb(".30"), arb(".45")
    assert a * d > radius
    constant = arb.pi() ** 2 / 2 + n * arb.pi() ** 2 * (1 + b * b) / (8 * (b - a) ** 2)
    single = (n - 1) / (1 + b) - m / (1 - arb(radius) / d) - constant / d
    pair = 2 * m / (a * d - radius) + constant / d**2
    assert single > 0
    return {
        "D": d,
        "K": constant.str(32),
        "K_ceiling_units": up(constant, units),
        "inner_cost": up(arb.pi() ** 2 / (8 * d * d), units),
        "single": down(single, units),
        "multiple_cost": up(pair, units),
    }


def summarize(m, n, cases, holes, upper_minus, upper_plus, switch):
    low = {}
    worst = {}
    for j in (n - 2, n - 1, n):
        k = j - m
        winner = min((row for row in cases if row[0] == k), key=lambda r: r[-1])
        assert winner[-1] < min(value for key, _, value in holes if key == k)
        low[j], worst[j] = winner[-1], winner[3]
    low[n] -= switch["inner_cost"]
    prior = low[n - 2] - upper_minus
    margins = {
        "prior": prior,
        "inner": low[n] - upper_minus,
        "pair": low[n - 1] - upper_plus,
        "single_coefficient": switch["single"],
        "multiple": prior - switch["multiple_cost"],
    }
    assert min(margins.values()) > 0
    return {
        "lower_N_minus_2": low[n - 2],
        "lower_N_minus_1": low[n - 1],
        "inner_lower_N": low[n],
        "upper_N_minus_1": upper_minus,
        "upper_N_plus_1": upper_plus,
        "minimizing_occupations": worst,
        "reserves": margins,
    }


def display_reserves(margins, scale):
    """Round the optional meV display to nearest. All sign tests use integers."""

    def mev(amount):
        # 27211.386245981 meV/Ha multiplied by 10^6 for the six-place display.
        millionths = (amount * 27211386245981 + 500 * scale) // (1000 * scale)
        return f"{millionths // 10**6}.{millionths % 10**6:06d}"

    digits = len(str(scale)) - 1
    single = margins["single_coefficient"]
    assert scale == 10**digits and 0 < single < scale
    return {
        "prior_meV": mev(margins["prior"]),
        "inner_meV": mev(margins["inner"]),
        "pair_meV": mev(margins["pair"]),
        "multiple_meV": mev(margins["multiple"]),
        "single_Ha": f"0.{single:0{digits}d}/T",
    }


def ledger(m, n, points, units, precision, checks, switch, cases, holes, counts, summary):
    return {
        "protons": m,
        "missing": n,
        "points": points,
        "scale": units,
        "precision_bits": precision,
        "scalars": checks,
        "outer": switch,
        "summary": summary,
        "counts_by_k": counts,
        "rounded_display": display_reserves(summary["reserves"], units),
        "case_fields": ["k", "exterior", "near", "occupations", "lower"],
        "hole_fields": ["k", "holes", "lower"],
        "cases": cases,
        "holes": holes,
        "cases_sha256": digest(cases),
        "holes_sha256": digest(holes),
    }
