"""Two independent algebraic evaluations of the integer hydride witness.

A: packed Z[t] arithmetic, expanded radial derivatives, divided differences,
   and integration by parts across the slanted tail boundary.
B: Z[x,y,z], a divergence-form Gram matrix, exact rational kinetic forms,
   and exact Laurent coefficients for both residual and density tails.
"""

import json
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement, product
from math import comb, factorial
from pathlib import Path

from bounds import A_HI, A_LO
from flint import arb, ctx, fmpq, fmpz_mpoly_ctx, fmpz_poly
from spectrum import radial_bounds

WITNESS = Path(__file__).resolve().parent / "data" / "trial.json"
WITNESS_HASH = "9caf03a96d23214344f2fa84ba8c614b10e2a94363096c55c065243d648a6dfd"
SCALE = 10**15
SHIFT = 527751016544377
RADII = (19, 24, 30, 38, 40)
FIELDS = (
    "norm",
    "energy",
    "weighted",
    "s2",
    "s4",
    "dipole2",
    *(f"past_{t}" for t in RADII),
    "past_38_r2",
)
BASE = 32
STRIDES = (1, BASE, BASE**2)
assert 2 * 11 + 7 < BASE
assert SCALE % 20000 == SCALE % 160000 == 0


@dataclass
class Block:
    rates: tuple
    p: object
    h: object
    residual: object


def packed_terms(p):
    """Kronecker substitution. Every product has total degree at most 29."""
    for n, value in enumerate(p.coeffs()):
        if value:
            k, rem = divmod(n, BASE**2)
            j, i = divmod(rem, BASE)
            assert i + j + k < BASE
            yield (i, j, k), value


def packed_derivative(p, axis, rate):
    # One hundred times the radial derivative after removing the exponential.
    result = [0] * len(p)
    for powers, c in packed_terms(p):
        n = sum(i * s for i, s in zip(powers, STRIDES))
        result[n] -= rate * c
        for a, (i, step) in enumerate(zip(powers, STRIDES)):
            if i:
                result[n - step] += (50 if a != axis else -50) * i * c
    return fmpz_poly(result)


def direct_blocks(data):
    x, y, z = [fmpz_poly([0] * n + [1]) for n in STRIDES]
    r, s, u = y + z, x + z, x + y
    w, v = r * s * u, r * s - s * u - r * u
    coeff = iter(data["integer_coefficients"])
    blocks = []
    for (a, b, c), degree in data["sets"]:
        polynomials = [[0] * (degree * BASE**2 + 1) for _ in range(2)]
        for total in range(degree + 1):
            for i in range(total + 1):
                for j in range(total + 1 - i):
                    k = total - i - j
                    value = next(coeff)
                    polynomials[0][i + BASE * j + BASE**2 * k] = value
                    polynomials[1][j + BASE * i + BASE**2 * k] = value
        for raw, rates in zip(polynomials, ((a, b, c), (b, a, c))):
            p = fmpz_poly(raw)

            def diff(poly, index, rates=rates):
                return packed_derivative(poly, index, rates[index])

            dr, ds, du = (diff(p, i) for i in range(3))
            h = (
                -w * (diff(dr, 0) + diff(ds, 1) + 2 * diff(du, 2))
                - 200 * (s * u * dr + r * u * ds + 2 * r * s * du)
                + 20000 * v * p
                - s * (r * r + u * u - s * s) * diff(du, 0)
                - r * (s * s + u * u - r * r) * diff(du, 1)
            )
            a0, b0, c0 = rates
            blocks.append(
                Block((b0 + c0, a0 + c0, a0 + b0), p, h, (SCALE // 20000) * h + SHIFT * w * p)
            )
    assert next(coeff, None) is None
    return blocks, (r, s, u, w)


def direct_pair(left, right, xyz):
    """All A moments, before normalization. In particular the 1/2 in J stays."""
    r, s, u, w = xyz
    rates = tuple(a + b for a, b in zip(left.rates, right.rates))

    @cache
    def gamma(axis, n):
        p = arb(rates[axis]) / 100
        return factorial(n) / p ** (n + 1)

    def integrate(poly):
        return sum(
            v * gamma(0, i) * gamma(1, j) * gamma(2, k) for (i, j, k), v in packed_terms(poly)
        )

    # Each distinct rate occurs once. Decrement the first or the last pole.
    @cache
    def divided(poles):
        a, i = poles[0]
        b, j = poles[-1]
        if len(poles) == 1:
            assert i >= 2
            return (arb(a) / 100) ** (1 - i) / (i - 1)
        if len(poles) == 2 and i == j == 1:
            return (arb(b) / a).log() * 100 / (b - a)
        less_last = poles[:-1] + (((b, j - 1),) if j > 1 else ())
        less_first = (((a, i - 1),) if i > 1 else ()) + poles[1:]
        return (divided(less_last) - divided(less_first)) * 100 / (b - a)

    weighted = arb(0)
    for powers, value in packed_terms(left.residual * right.residual):
        poles = {}
        for rate, n in zip(rates, powers):
            poles[rate] = poles.get(rate, 0) + n + 1
            value *= factorial(n)
        weighted += value * divided(tuple(sorted(poles.items())))
    density = w * left.p * right.p
    ans = {
        "norm": integrate(density),
        "energy": integrate(left.p * right.h) / 20000,
        "weighted": weighted / (2 * SCALE**2),
        "s2": integrate(density * (r * r + s * s)),
        "s4": integrate(density * (r**4 + s**4)),
        "dipole2": integrate(density * (2 * r * r + 2 * s * s - u * u)),
    }

    # Remove x by exact monomial integration up to ball arithmetic.
    def slice_x(poly):
        yz = {}
        for (i, j, k), value in packed_terms(poly):
            yz[j, k] = yz.get((j, k), 0) + value * gamma(0, i)
        return yz

    yz, yz2 = slice_x(density), slice_x(density * r * r)
    for t in RADII:
        tail = triangle_tail(rates[1], rates[2], t)
        ans[f"past_{t}"] = 2 * sum(v * tail(j, k) for (j, k), v in yz.items())
        if t == 38:
            ans["past_38_r2"] = 2 * sum(v * tail(j, k) for (j, k), v in yz2.items())
    return ans


def triangle_tail(q100, p100, t):
    """Integral of y^j z^k exp(-qy-pz) on y+z>t, by parts."""
    q, p = arb(q100) / 100, arb(p100) / 100
    assert q100 < p100  # c = 0 and b > 0 in every block
    eq, ep = (-q * t).exp(), (-p * t).exp()

    @cache
    def beyond(j):
        return (t**j * eq + (j * beyond(j - 1) if j else 0)) / q

    @cache
    def edge(j, k):
        if k:
            return t * edge(j, k - 1) - edge(j + 1, k - 1)
        if j:
            return (j * edge(j - 1, 0) - t**j * eq) / (q - p)
        return (ep - eq) / (q - p)

    @cache
    def tail(j, k):
        return (edge(j, k) + (k * tail(j, k - 1) if k else beyond(j))) / p

    return tail


def divergence_blocks(data):
    """Build M = 8 rsu Gram(x,y,z) and 160000 rsu h in true Z[x,y,z]."""
    ring = fmpz_mpoly_ctx.get(("x", "y", "z"))
    x, y, z = ring.gens()
    r, s, u = y + z, z + x, x + y
    w, v = r * s * u, r * s - u * (r + s)
    ru, su = s * (r * r + u * u - s * s), r * (s * s + u * u - r * r)
    gram = ((2 * w, 0, ru), (0, 2 * w, su), (ru, su, 4 * w))
    transform = ((-1, 1, 1), (1, -1, 1), (1, 1, -1))
    matrix = [
        [
            sum(
                transform[i][k] * gram[k][col] * transform[j][col]
                for k, col in product(range(3), repeat=2)
            )
            for j in range(3)
        ]
        for i in range(3)
    ]
    # The co-normal flux vanishes on every face of the octant.
    for i in range(3):
        for j in range(3):
            assert matrix[i][j] == matrix[j][i]
            assert all(power[i] > 0 for power in matrix[i][j].monoms())

    blocks, offset = [], 0
    for abc, degree in data["sets"]:
        count = comb(degree + 3, 3)
        coefficients = data["integer_coefficients"][offset : offset + count]
        offset += count
        monomials = sorted(
            (m for m in product(range(degree + 1), repeat=3) if sum(m) <= degree),
            key=lambda m: (sum(m), m),
        )
        assert len(coefficients) == len(monomials) == count
        for order in ((0, 1, 2), (1, 0, 2)):
            p = ring.from_dict(
                {tuple(m[i] for i in order): value for m, value in zip(monomials, coefficients)}
            )
            rates = tuple(sum(abc) - abc[i] for i in order)

            def grad(poly, i, rates=rates):
                return 100 * poly.derivative(i) - rates[i] * poly

            derivative = [grad(p, i) for i in range(3)]
            flux = [sum(matrix[i][j] * derivative[j] for j in range(3)) for i in range(3)]
            h = 160000 * v * p - sum(grad(flux[i], i) for i in range(3))
            block = Block(rates, p, h, (SCALE // 160000) * h + SHIFT * w * p)
            blocks.append((block, derivative, flux))
    assert offset == 810
    return blocks, (r, s, u, w, v)


def pole_sum(poly, rates, eliminate_x):
    """Collect exact Laurent coefficients of the integrated polynomial.

    If eliminate_x, the last two variables carry a common Laplace rate.
    Otherwise all three do. Equal rates are combined before expansion.
    """

    @cache
    def series(delta, order, n):
        return (-1) ** n * comb(order + n - 1, n) * fmpq(100, delta) ** (order + n)

    coeff = {}
    for powers, value in poly.terms():
        poles = {}
        factor = fmpq(value)
        for axis, (p, degree) in enumerate(zip(rates, powers)):
            order = int(degree) + 1
            factor *= factorial(order - 1)
            if axis == 0 and eliminate_x:
                factor *= fmpq(100, p) ** order
            else:
                poles[p] = poles.get(p, 0) + order
        for p, order in poles.items():
            other = [(q - p, k) for q, k in poles.items() if q != p]
            assert len(other) in (1, 2)
            for n in range(order):
                if len(other) == 1:
                    term = series(*other[0], n)
                else:
                    term = sum(
                        series(*other[0], j) * series(*other[1], n - j) for j in range(n + 1)
                    )
                key = p, order - n
                coeff[key] = coeff.get(key, 0) + factor * term
    assert sum(v for (p, h), v in coeff.items() if h == 1) == 0
    return coeff


def integrate_poles(coeff):
    rational = sum(v * fmpq(100, p) ** (h - 1) / (h - 1) for (p, h), v in coeff.items() if h > 1)
    return arb(rational) - sum(
        arb(v) * (arb(p) / 100).log() for (p, h), v in coeff.items() if h == 1
    )


def invert_tail(coeff, t):
    value = arb(0)
    for p in sorted({p for p, h in coeff}):
        rate = fmpq(p, 100)
        factor = sum(
            v / rate**h * sum((rate * t) ** j / factorial(j) for j in range(h))
            for (q, h), v in coeff.items()
            if q == p
        )
        value += arb(factor) * (-arb(rate * t)).exp()
    return value


def divergence_pair(first, second, xyz):
    left, gradient, _ = first
    right, _, flux = second
    r, s, u, w, v = xyz
    rates = tuple(x + y for x, y in zip(left.rates, right.rates))

    @cache
    def factor(p, n):
        return factorial(n) * fmpq(100, p) ** (n + 1)

    def ordinary(poly):
        return sum(
            value * factor(rates[0], int(i)) * factor(rates[1], int(j)) * factor(rates[2], int(k))
            for (i, j, k), value in poly.terms()
        )

    product_p = left.p * right.p
    density = w * product_p
    form = 160000 * v * product_p + sum(g * m for g, m in zip(gradient, flux))
    energy = ordinary(form)
    assert energy == ordinary(left.p * right.h) == ordinary(right.p * left.h)
    weighted = integrate_poles(pole_sum(left.residual * right.residual, rates, False))
    tails = pole_sum(density, rates, True)
    radial_tail = pole_sum(density * r**2, rates, True)
    ans = {
        "norm": ordinary(density),
        "energy": energy / 160000,
        "weighted": weighted / (2 * SCALE**2),
        "s2": ordinary(density * (r**2 + s**2)),
        "s4": ordinary(density * (r**4 + s**4)),
        "dipole2": ordinary(density * (2 * (r**2 + s**2) - u**2)),
        "past_38_r2": 2 * invert_tail(radial_tail, 38),
    }
    for t in RADII:
        ans[f"past_{t}"] = 2 * invert_tail(tails, t)
    return ans


def estimates(sums):
    norm = sums["norm"]
    assert norm > 0
    out = {k: arb(sums[k] / norm) for k in FIELDS if k != "norm"}
    out["norm"] = arb(norm)
    mu, j = out["energy"], out["weighted"]
    gap = -arb(1) / 2 - mu
    assert gap > 0 and arb("-.527751016542192") < mu < arb("-.527751016542191")
    assert arb("4.18729459044e-11") < j < arb("4.18729459045e-11") < arb("4.188e-11")
    residual = ((24 * j).sqrt() + abs(mu + arb(SHIFT) / SCALE)) ** 2
    eps = 3 * residual / (2 * gap**2)
    assert residual < arb("1.004951e-9")
    assert 0 < eps < arb("1.957395e-6") < arb("2e-6")
    err = 3 * residual / (2 * gap * (1 - eps))
    assert err < arb("5.433e-8")
    assert gap > arb(A_LO) and gap + err < arb(A_HI)
    out.update(
        R_star=residual,
        leakage_upper=eps,
        energy_error=err,
        e2_lower=mu - err,
        affinity_lower=gap,
        affinity_upper=gap + err,
    )
    return out


def transferred(x):
    for key, bound in {
        "s2": "24",
        "s4": "1291",
        "dipole2": "22.46",
        "past_19": ".000344",
        "past_24": ".00003262",
        "past_30": ".000001931",
        "past_38": "4.46e-8",
        "past_40": ".00000001736",
        "past_38_r2": ".000072",
    }.items():
        assert 0 < x[key] < arb(bound), key
    eps = arb("2e-6")

    def transfer(trial, norm):
        return (trial.sqrt() + (eps * norm).sqrt()) ** 2

    tests = {}
    for radius, limit in [(19, ".000423"), (24, ".000060"), (30, ".0000115"), (40, ".0000046")]:
        tests[f"count_{radius}"] = (transfer(x[f"past_{radius}"], 2), limit)
    for r in (38, 46):
        tests[f"clipped_s2_{r}"] = (transfer(x["s2"], 2 * r**2), "25")
    tests["clipped_s4_38"] = (transfer(x["s4"], 2 * 38**4), "1600")
    tests["clipped_dipole2_38"] = (transfer(x["dipole2"] + 38**2 * x["past_38"], 4 * 38**2), "24")
    for t, limit in [
        (10, ".00000046"),
        (19, "3e-14"),
        (24, "1e-16"),
        (30, ".0000115"),
        (40, ".0000046"),
    ]:
        tests[f"H_count_{t}"] = (arb(-2 * t).exp() * (1 + 2 * t + 2 * t * t), limit)
    for key, (bound, target) in tests.items():
        assert 0 < bound < arb(target), key
    assert tests["clipped_dipole2_38"][0] < arb("23.4830")
    assert tests["count_19"][0] < arb(".000422078")
    assert tests["count_30"][0] < arb(".0000114882")
    return {k: {"upper_estimate": v.str(36), "ceiling": limit} for k, (v, limit) in tests.items()}


def certify():
    spectral = radial_bounds()
    ctx.prec = 640
    raw = WITNESS.read_bytes()
    assert sha256(raw).hexdigest() == WITNESS_HASH
    data = json.loads(raw, parse_float=str)
    assert data["sets"] == [
        [[100, 24, 0], 11],
        [[110, 64, 0], 10],
        [[220, 195, 0], 6],
        [[600, 550, 0], 5],
        [[1700, 1500, 0], 3],
    ]
    assert len(data["integer_coefficients"]) == 810
    assert all(type(value) is int for value in data["integer_coefficients"])
    direct, xyz_a = direct_blocks(data)
    weak, xyz_b = divergence_blocks(data)
    assert len(direct) == len(weak) == 10
    for a, (b, _, _) in zip(direct, weak):
        assert a.rates == b.rates
        assert dict(packed_terms(a.p)) == b.p.to_dict()
        assert dict(packed_terms(a.residual)) == b.residual.to_dict()
    totals_a, totals_b = ({k: 0 for k in FIELDS} for _ in range(2))
    checks = []
    for i, j in combinations_with_replacement(range(10), 2):
        a = direct_pair(direct[i], direct[j], xyz_a)
        b = divergence_pair(weak[i], weak[j], xyz_b)
        assert a.keys() == b.keys() == set(FIELDS)
        mult = 1 if i == j else 2
        for k in FIELDS:
            assert a[k].overlaps(arb(b[k])), (i, j, k)
            totals_a[k] += mult * a[k]
            totals_b[k] += mult * b[k]
        bits = min(min(a[k].rel_accuracy_bits(), arb(b[k]).rel_accuracy_bits()) for k in FIELDS)
        assert bits >= 160, (i, j, bits)
        checks.append(
            [i, j, mult, bits, a["norm"].str(30), a["energy"].str(30), a["weighted"].str(30)]
        )
    assert len(checks) == 55
    a, b = estimates(totals_a), estimates(totals_b)
    for k in a:
        assert (
            a[k].overlaps(b[k]) and min(a[k].rel_accuracy_bits(), b[k].rel_accuracy_bits()) >= 160
        )
    assert a.keys() == b.keys()
    # Check the transfers on BOTH intervals, even though their intersection suffices.
    transfers = [transferred(a), transferred(b)]
    exact_mu = totals_b["energy"] / totals_b["norm"]
    assert isinstance(exact_mu, fmpq)
    return {
        "witness_sha256": WITNESS_HASH,
        "terms_before_exchange": 810,
        "precision_bits": ctx.prec,
        "spectral_complement": spectral,
        "block_pair_fields": [
            "left",
            "right",
            "multiplicity",
            "minimum_relative_accuracy_bits",
            "norm_A",
            "energy_A",
            "weighted_A",
        ],
        "block_pairs": checks,
        "checked_fields_per_pair": FIELDS,
        "mu_exact": str(exact_mu),
        "shift": str(fmpq(SHIFT, SCALE)),
        "A_expanded_divided_differences": {k: v.str(36) for k, v in a.items()},
        "B_divergence_poles": {k: v.str(36) for k, v in b.items()},
        "transfers_A": transfers[0],
        "transfers_B": transfers[1],
    }
