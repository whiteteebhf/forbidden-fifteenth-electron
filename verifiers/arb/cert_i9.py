"""Nine fixed protons. Direct Arb forms for each occupation and each hole bound."""

from functools import cache
from itertools import combinations

from bounds import (
    A_HI,
    A_LO,
    H_TAIL,
    check_counts,
    check_trial_patterns,
    cut_price,
    down,
    geometry,
    ledger,
    maximum,
    outer,
    placements,
    summarize,
    trial_ids,
    up,
)
from flint import arb as B
from flint import ctx, fmpq

POINTS = (
    (-93, 0, 0),
    (93, 0, 0),
    (-224, 136, 0),
    (224, 136, 0),
    (0, -235, 0),
    (-212, 53, 0),
    (212, 53, 0),
    (0, 69, 0),
    (0, -133, 0),
)
M, N, SCALE = 9, 15, 10**12
A, R, RADIUS, D = 19, 38, 263, 11000
SPACING = fmpq(419, 5)
SITES = range(M)
PAIRS = tuple(combinations(SITES, 2))
MOMENT = {1: 3, 2: 50}
LINEAR = {1: 1, 2: 8}
HIGHER = {1: fmpq(9, 2), 2: 640}
TAIL = {1: fmpq(3, 10**14), 2: fmpq(423, 10**6)}


def pair_bound(d, a, b):
    """Two scalar branches after sorting the two attractive denominators."""
    n, m = max(a, b), min(a, b)
    t = R / d
    lo, hi, e = 1 - t, 1 + t, 1 - 2 * t * t

    def equal(x):
        return 1 + n * m / (2 * x * x - e).sqrt() - (n + m) / x

    first = equal(lo).min(equal(hi))
    if (2 * n * m) ** 2 < 8 * (n + m) ** 2:
        c = 2 - (B(2 * n * m) / (n + m)) ** (B(2) / 3)
        assert c > 0
        root = (e / c).sqrt()
        if not (root < lo or root > hi):
            assert lo <= root <= hi
            first = first.min(equal(root))

    def p(x):
        return n * m / (x + t) - n / x

    second = 1 + p(lo).min(p(hi)) - m / (1 + 2 * t * lo - t * t).sqrt()
    return first.min(second) / d


def multipole(d):
    return 1 / (d**3 * (1 - (R / d) ** 2).sqrt())


def neutral_exterior(u):
    u = B(u)
    loss = R / (u * (u + R))
    sigma = (u ** (-4) / (1 - (10 / u) ** 2) + H_TAIL * loss**2).sqrt()
    return loss, H_TAIL * loss, sigma


def empty_ledger(d, shell):
    h = maximum(sum(R / (d[i, j] * (d[i, j] - R)) for j in SITES if i != j) for i in SITES)
    base = sum(pair_bound(d[ij], 1, 1).min(0) for ij in PAIRS)

    def envelope(i, r):
        total = 1 / r
        for j in SITES:
            if j != i:
                s = r.max(d[i, j] - r)
                total += R / (s * (s + R))
        return total

    b0 = maximum(
        envelope(i, r) for i in SITES for r in [B(A)] + [d[i, j] / 2 for j in SITES if j != i]
    )
    rows = []
    for k in range(4, 7):
        for empty in range(1, M + 1):
            cost = (A_HI + h + empty / (SPACING - R)).max(b0 + (empty - 1) / (SPACING / 2 + R))
            value = B(empty) / 2 + base - empty * h - (k + empty) * cost - (M + k) * shell
            rows.append([k, empty, down(value, SCALE)])
    return rows, {"hole_H": h.str(32), "hole_B1": base.str(32), "hole_B0": b0.str(32)}


def certify():
    ctx.prec = 224
    d, minimum = geometry(POINTS, SPACING, RADIUS, 41)
    assert minimum == 7033 and 2 * R < SPACING and 2 * A == R
    shell = B.pi() ** 2 / (8 * (R - A) ** 2)
    saving, touch = B(".008"), B(".17")
    angle = B("1.4")
    kin = angle**2 / 512
    assert angle < B.pi() / 2 and saving + touch < 1
    assert A_LO + fmpq(1, 2) > fmpq(527751, 10**6)

    def available(s):
        return (B(".527751") - B("1.5") / s) * (angle * (s - 3) / 16).sin() ** 2

    shell_gain = saving * available(A)
    touched_gain = touch * available(B("9.5"))
    assert shell_gain > B(".00348670") > shell
    assert B("9.5") * R == A * A
    assert touched_gain > B(".0182381") > B(1) / A - B(2) / (A + R)
    assert all(B(5) * HIGHER[m] / (MOMENT[m] * R * R) < B(".045") for m in (1, 2))
    tmax = B(R) / SPACING
    angular = B(2) / 3 + B(".045") * 2 * tmax**2 / (1 - 4 * tmax**2)
    assert angular < B(".770932") < B(".9") ** 2
    price = cut_price(".0000115", 11)
    assert up(price, SCALE) == 117254

    def screened(r):
        return 2 / (r + R) - 1 / r

    near_gain = screened(B(SPACING) - R).min(screened(B(2 * RADIUS + R)))
    far_gain = screened(B(SPACING) / 2).min(screened(B(2 * D + RADIUS)))
    assert near_gain > 0 and far_gain > 0
    scalars = {
        "minimum_distance_squared": minimum,
        "shell": shell.str(32),
        "saving_gain": shell_gain.str(32),
        "touch_gain": touched_gain.str(32),
        "touch_deficit": (B(1) / A - B(2) / (A + R)).str(32),
        "kinetic": kin.str(32),
        "mixed_coefficient_squared_upper": angular.str(32),
        "trial_charge": price.str(32),
        "near_gain": near_gain.str(32),
        "far_gain": far_gain.str(32),
        "trial_masks": [31, 508],
    }
    holes, empty_constants = empty_ledger(d, shell)
    scalars.update(empty_constants)

    def upper(mask, n):
        ids = trial_ids(mask, M, n)
        value = M * price - len(ids) * A_LO + sum(1 / d[ij] for ij in combinations(ids, 2))
        return up(value, SCALE)

    u14, u16 = upper(31, 14), upper(508, 16)

    @cache
    def bond(i, j, n, m):
        """Baseline once, then the load on the FIRST site."""
        r = d[i, j]
        v = pair_bound(r, n, m)
        if n >= 3 and m >= 3:
            return v, B(0)
        if max(n, m) >= 3:
            base = (min(n, m) - 1) * (max(n, m) / (r + R) - 1 / r)
            return base, (base - v).max(0) if n <= 2 else B(0)
        base = (n - 1) * (m - 1) / r
        loss = n * (m - 1) * R / (r * (r + R))
        if n == m:
            loss = loss.max((base - v) / 2)
        elif n == 1:
            loss = loss.max(-v)
        k = B(".9") * B(MOMENT[n] * MOMENT[m]).sqrt() / r**3
        u = (
            n
            * (
                LINEAR[m] * ((r - R) ** (-2) - r ** (-2)) ** 2
                + HIGHER[m] * (multipole(r - R) + multipole(r)) ** 2
            ).sqrt()
        )
        return base - k / 24, loss + 13 * k + u

    @cache
    def source(i, j, m):
        r = d[i, j]
        x, y = ((m - 1) * (POINTS[i][c] - POINTS[j][c]) / r**3 for c in (0, 1))
        if m == 2:
            return x, y, B(0), multipole(r)
        assert m >= 3
        return x, y, m * ((r - R) ** (-2) - r ** (-2)), multipole(r) + m * multipole(r - R)

    def prepare(occ):
        charged = sum(m >= 2 for m in occ)
        base = -charged * B(A_HI) + sum(bond(i, j, occ[i], occ[j])[0] for i, j in PAIRS)
        sites = []
        for i, n in enumerate(occ):
            if n >= 3:
                base -= (n - 1) * shell + saving * kin
                continue
            base -= shell * TAIL[n]
            g = B(3) / 8 - shell if n == 1 else B(A_LO) - shell - saving * (A_LO + kin)
            fx, fy, err, higher = B(0), B(0), B(0), B(0)
            for j, m in enumerate(occ):
                if i == j:
                    continue
                g -= bond(i, j, n, m)[1]
                if m >= 2:
                    x, y, e, h = source(i, j, m)
                    fx, fy, err, higher = fx + x, fy + y, err + e, higher + h
            field = (fx.abs_upper() ** 2 + fy.abs_upper() ** 2).sqrt() + err
            variance = LINEAR[n] * field**2 + HIGHER[n] * higher**2 + n * shell**2 * TAIL[n]
            sites.append((n, g, variance.sqrt()))
        return base, charged, sites

    exterior = [neutral_exterior(R), neutral_exterior(A)]

    def evaluate(state, k, t, near):
        result, charged, sites = state
        other = max(0, charged - 1)
        if near:
            q = other * near_gain - shell - touch * kin
            result += q.min(t * q)
        elif k == 6:
            result += t * other * far_gain
        loss, mean, add = exterior[near]
        for n, g, b in sites:
            if n == 1:
                result -= t * mean
                g -= t * loss
                b += t * add
            elif near:
                g -= touch * A_LO
            # The smaller eigenvalue is valid for either sign of g.
            result -= ((g * g + 4 * b * b).sqrt() - g) / 2
        return down(result, SCALE)

    rows = []
    for internal in range(7):
        for occ in placements(M, internal):
            state = prepare(occ)
            digits = "".join(map(str, occ))
            for k in range(max(internal, 4), 7):
                t = k - internal
                for flag in range(1 + int(t > 0)):
                    rows.append([k, t, flag, digits, evaluate(state, k, t, flag)])
    counts = check_counts(rows, M, (4, 5, 6), [935, 2717, 7007])
    assert len(holes) == 27 and len(rows) + len(holes) == 10686
    scalars["trial_patterns"] = check_trial_patterns(rows, M, (4, 5, 6), d, price, SCALE)
    switch = outer(M, N, D, RADIUS, SCALE)
    assert switch["K_ceiling_units"] < 993952 * SCALE // 1000
    result = summarize(M, N, rows, holes, u14, u16, switch)
    assert result["reserves"] == {
        "prior": 9901791494,
        "inner": 27147825,
        "pair": 46891293,
        "single_coefficient": 344360554309,
        "multiple": 3966675471,
    }
    assert result["minimizing_occupations"][15] == "112222221"
    cert = ledger(M, N, POINTS, SCALE, ctx.prec, scalars, switch, rows, holes, counts, result)
    assert (
        cert["cases_sha256"] == "54359824a3984d1301c51a220b98772abaaffc8ef55d4944d3d926c12374b5d1"
    )
    assert (
        cert["holes_sha256"] == "a92a4e880988f9fc3a8f9fd781f231ff235ea08c71a8575f87aa7c4f9f4899cb"
    )
    return cert
