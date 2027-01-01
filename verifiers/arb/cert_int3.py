"""Twelve fixed protons. Outward-rounded nanohartree tables, then Python integers."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import comb, isqrt

from bounds import (
    A_HI,
    A_LO,
    H_TAIL,
    check_counts,
    check_trial_patterns,
    cut_price,
    digest,
    down,
    geometry,
    ledger,
    outer,
    placements,
    summarize,
    trial_ids,
)
from flint import arb as B
from flint import ctx, fmpq

POINTS = (
    (0, -146, -13),
    (174, 9, 18),
    (-174, 9, 18),
    (331, -110, -35),
    (-331, -110, -35),
    (449, 4, -64),
    (-449, 4, -64),
    (145, -133, 0),
    (-145, -133, 0),
    (318, 33, -6),
    (-318, 33, -6),
    (0, 0, 0),
)
M, N, SCALE = 12, 20, 10**9
A, R, RADIUS, D, SPACING = 24, 46, 457, 13000, 146
SITES = range(M)
PAIRS = tuple(combinations(SITES, 2))
LO, HI, SHELL, TOUCH, NEAR, FAR, CUT = 27751016, 27751071, 2549000, 1214000, 946000, 37660, 15
TAU = 23


def floor(x):
    return down(x, SCALE)


def ceil(x):
    # The audited convention takes the upper endpoint first. An exact
    # integer enclosed on both sides can therefore cost one extra unit.
    v = x * SCALE
    assert v.is_finite() and v.rad() < B("1e-30")
    return int(v.upper().ceil().unique_fmpz())


def root_up(x):
    root = isqrt(x)
    return root + (root * root < x)


def corners(d, n, m):
    t = R / d
    for s, h in product((-1, 1), repeat=2):
        x, y = 1 + s * t, 1 + h * t
        yield (1 + n * m / (x * x + y * y - 1 + 2 * t * t).sqrt() - n / x - m / y) / d


def derivative(d):
    x = (R / (d - R)) ** 2
    return ((d - R) ** (-2) - d ** (-2)) / (2 * R) * (B(4) / 3 + x * (2 - x) / (1 - x) ** 2).sqrt()


def field(d, r):
    return d ** (-2) / (1 - (r / d) ** 2).sqrt()


def constants(d):
    assert LO <= SCALE * A_LO < LO + 1 and SCALE * A_HI == HI
    assert A_LO + fmpq(1, 2) > fmpq(527751, 10**6)
    assert 2 * A > R and A * A > 12 * R and 2 * R < SPACING
    raw_ims = B.pi() ** 2 / (8 * (R - A) ** 2)
    cut = cut_price(".0000046", 20)
    charge = B(".14") * B(".79") ** 2 / 72
    gain = B(".14") * (B(".527751") - B(2) / 6) * B(".79").sin() ** 2
    deficit = B(1) / 36 - B(1) / 70
    assert gain > B(".0137344") > deficit and charge * SCALE < TOUCH
    assert B(".79") < B.pi() / 2 and raw_ims * SCALE < SHELL and ceil(cut) == CUT

    def repulsion(r):
        return 2 / (r + R) - 1 / r

    near = [repulsion(B(x)) for x in (SPACING - R, 2 * RADIUS + R)]
    far = [repulsion(B(x)) for x in (SPACING // 2, 2 * D + RADIUS)]
    assert all(v * SCALE > NEAR for v in near) and all(v * SCALE > FAR for v in far)
    # Sharpness example: outward axial displacements on the 898-bohr pair.
    values = list(corners(d[5, 6], 2, 2))
    assert d[5, 6] == 898 and all(values[-1] < other for other in values[:-1])
    axial = B(1) / 898 + B(4) / (898 + 2 * R) - B(4) / (898 + R)
    assert values[-1].overlaps(axial)
    return {
        "low": LO,
        "high": HI,
        "shell": SHELL,
        "shell_exact": raw_ims.str(32),
        "touch": TOUCH,
        "touch_price": charge.str(32),
        "touch_gain": gain.str(32),
        "touch_deficit": deficit.str(32),
        "near": NEAR,
        "far": FAR,
        "near_endpoints": [v.str(32) for v in near],
        "far_endpoints": [v.str(32) for v in far],
        "trial_charge": cut.str(32),
        "trial_charge_rounded": CUT,
        "trial_masks": [127, 4088],
        "axial_example": axial.str(32),
    }


def empty_ledger(d):
    # For a bin [u,u+1/4], every other center has distance at least
    # max(u,d_ij-u-1/4). Each summand is rounded up separately.
    envelope = 0
    for i in SITES:
        neighbors = [d[i, j] for j in SITES if j != i]
        for v in range(4 * A, 4 * 500):
            left = B(v) / 4
            partial = (4 * SCALE + v - 1) // v
            for distance in neighbors:
                lower = left.max(distance - left - B(1) / 4)
                partial += ceil(R / (lower * (lower + R)))
            envelope = max(envelope, partial)
    assert envelope > ceil(B(1) / 500 + (M - 1) * B(R) / (500 * (500 + R)))
    h = max(sum(ceil(R / (d[i, j] * (d[i, j] - R))) for j in SITES if j != i) for i in SITES)
    base = sum(min(0, *(floor(v) for v in corners(d[ij], 1, 1))) for ij in PAIRS)
    assert SPACING - R == 100 and SPACING // 2 + R == 119
    # 1/100 is exactly 10,000,000 units. Preserve the historical
    # upper-endpoint convention, including its extra nanohartree.
    empty_charge = ceil(B(1) / 100)
    assert empty_charge == 10000001
    rows = []
    for k in (6, 7, 8):
        for empty in range(1, M + 1):
            ext = envelope + (empty - 1) * ((SCALE + 118) // 119)
            inner = HI + h + empty * empty_charge
            value = (
                empty * (SCALE // 2)
                + base
                - empty * h
                - (k + empty) * max(inner, ext)
                - (M + k) * SHELL
            )
            rows.append([k, empty, value])
    return rows, {
        "hole_H": h,
        "hole_B1": base,
        "hole_B0": envelope,
        "radial_bins_per_center": 4 * (500 - A),
        "empty_charge": empty_charge,
    }


def bonds(d):
    root = {1: B(3).sqrt(), 2: B(50).sqrt()}

    @cache
    def bond(i, j, n, m):
        """Return pair baseline, two diagonal charges and two field bounds."""
        r = d[i, j]
        v = min(floor(x) for x in corners(r, n, m))
        if min(n, m) >= 3:
            return v, 0, 0, 0, 0
        if max(n, m) >= 3:
            count, ordinary = max(n, m), min(n, m)
            p = (ordinary - 1) * (count / (r + R) - 1 / r)
            loss = max(0, ceil(p) - v)
            source = ceil(root[ordinary] / B(3).sqrt() * (field(r, R) + count * field(r - R, R)))
            if n <= 2:
                return floor(p), loss, 0, source, 0
            return floor(p), 0, loss, 0, source

        p = (n - 1) * (m - 1) / r
        dk = derivative(r)
        k = root[n] * root[m] * dk

        def oriented(a, b):
            single = ceil(a * (b - 1) * R / (r * (r + R)))
            if a == 1:
                both = max(0, -v)
            elif b == 2:
                both = (ceil(p) - v + 1) // 2
            else:
                both = 0
            diagonal = max(single, both) + ceil((1 + B(TAU) / 2) * k + a * R * root[b] * dk)
            source = ceil(root[a] / B(3).sqrt() * (b - 1) * field(r, R))
            return diagonal, source

        di, fi = oriented(n, m)
        dj, fj = oriented(m, n)
        return floor(p) - ceil(k / TAU), di, dj, fi, fj

    return bond


def group_minima(rows):
    counts = Counter()
    best = {}
    for k, t, near, digits, value in rows:
        h = M - digits.count("1")
        excess = k - t - h
        key = (k, t, near, excess)
        counts[key] += 1
        if key not in best or value < best[key][0]:
            best[key] = value, digits
    groups = []
    for key in sorted(best):
        k, t, near, excess = key
        n, h = k - t, k - t - excess
        expected = comb(M, h) * comb(n - 1, h - 1) if n else 1
        assert counts[key] == expected
        groups.append([*key, *best[key], counts[key]])
    assert len(groups) == 155 and sum(row[-1] for row in groups) == 270062
    return groups


def certify():
    ctx.prec = 224
    d, minimum = geometry(POINTS, SPACING, RADIUS, 60)
    scalars = constants(d)
    scalars["minimum_distance_squared"] = minimum
    holes, empty_constants = empty_ledger(d)
    scalars.update(empty_constants)
    bond = bonds(d)
    shell_cost = {}
    for m, p in [(1, B("1e-16")), (2, B(".000060"))]:
        shell_cost[m] = ceil(B(SHELL) / SCALE * p), ceil(B(SHELL) / SCALE * (m * p).sqrt())
    ext = []
    for u in (B(R), B(A)):
        loss = R / (u * (u + R))
        ext.append(
            (ceil(loss), ceil(loss * H_TAIL), ceil((field(u, 10) ** 2 + H_TAIL * loss**2).sqrt()))
        )
    assert ext[0][1] == 6  # Upper endpoint of the ball around exactly 5 units.
    touched = ceil(B(".14") * A_LO)
    scalars.update(site_shell=shell_cost, neutral_exterior=ext, touched_gap_charge=touched)

    def upper(mask, n):
        ids = trial_ids(mask, M, n)
        return -len(ids) * LO + M * CUT + sum(ceil(1 / d[p]) for p in combinations(ids, 2))

    u19, u21 = upper(127, 19), upper(4088, 21)

    def prepare(occ):
        charged = sum(m >= 2 for m in occ)
        value = -HI * charged
        losses, fields = [0] * M, [0] * M
        for i, j in PAIRS:
            baseline, di, dj, fi, fj = bond(i, j, occ[i], occ[j])
            value += baseline
            losses[i] += di
            losses[j] += dj
            fields[i] += fi
            fields[j] += fj
        sites = []
        for i, m in enumerate(occ):
            if m >= 3:
                value -= m * SHELL
                continue
            mean, rms = shell_cost[m]
            value -= mean
            g = (375000000 if m == 1 else LO) - m * SHELL - losses[i]
            b = root_up(fields[i] ** 2 + rms**2)
            sites.append((m, g, b))
        return value, max(0, charged - 1), sites

    def evaluate(state, k, t, near):
        value, other, sites = state
        if near:
            contribution = other * NEAR - SHELL - TOUCH
            value += min(contribution, t * contribution)
        elif k == 8:
            value += t * other * FAR
        loss, mean, sigma = ext[near]
        for m, g, b in sites:
            if m == 1:
                value -= t * mean
                g -= t * loss
                b += t * sigma
            elif near:
                g -= touched
            value -= (root_up(g * g + 4 * b * b) - g + 1) // 2
        return value

    cases = []
    for internal in range(9):
        for occ in placements(M, internal):
            state = prepare(occ)
            digits = "".join(map(str, occ))
            for k in range(max(internal, 6), 9):
                t = k - internal
                for flag in range(1 + int(t > 0)):
                    cases.append([k, t, flag, digits, evaluate(state, k, t, flag)])
    counts = check_counts(cases, M, (6, 7, 8), [24752, 68952, 176358])
    assert len(holes) == 36 and len(cases) == 270062
    scalars["trial_patterns"] = check_trial_patterns(
        cases, M, (6, 7, 8), d, cut_price(".0000046", 20), SCALE
    )
    groups = group_minima(cases)
    switch = outer(M, N, D, RADIUS, SCALE)
    assert switch["K_ceiling_units"] < 1323624 * SCALE // 1000
    result = summarize(M, N, cases, holes, u19, u21, switch)
    assert result["reserves"] == {
        "prior": 8698971,
        "inner": 90891,
        "pair": 91445,
        "single_coefficient": 564415097,
        "multiple": 1720473,
    }
    assert result["minimizing_occupations"][20] == "222222211211"
    cert = ledger(M, N, POINTS, SCALE, ctx.prec, scalars, switch, cases, holes, counts, result)
    cert.update(
        groups=groups,
        groups_sha256=digest(groups),
        group_fields=["k", "exterior", "near", "excess", "lower", "occupations", "count"],
    )
    assert (
        cert["cases_sha256"] == "c3e016072d5a339e4b19de20b1897fbc45570c2c75cac27fdc7c24f464ed7636"
    )
    assert (
        cert["groups_sha256"] == "e2bdf9de96eb2a4122773391f8f94c1625b81bca0aa626a9e2c9dabddb4cc3c2"
    )
    assert (
        cert["holes_sha256"] == "795307d9ca3778c00af12ce85b24f36f519a3818b1c757f087c292e6bb580cb4"
    )
    return cert
