#!/usr/bin/env python3
"""Gate 2 Stage 1 (Fable): clean-room, 100% interval-certified verifier.

Inputs (and nothing else):
  * the raw integers of the 810-term H^- witness, gate1/astra/data/trial.json;
  * the exact integer proton coordinates of I9 and Int3 (typed in below).

No Astra code is imported. No FLINT/Arb. No floating point decides anything.
No numerical quadrature is used anywhere.

How each number is certified
  G1 (atom)   exact integers and exact rationals (fractions.Fraction) for every
              polynomial integral. The Hardy-weighted integral J is an EXACT
              finite sum  rational + sum_P c_P log(P)  (P integer). The tails
              are EXACT finite sums  sum_P c_P exp(-P t/100).  The logs, exps,
              sines and pi are enclosed by integer series with explicit
              remainders (own kernel below).
  Scalars     every lemma inequality is evaluated twice: with the own integer
              interval kernel (class FI) and with mpmath.iv. Both must pass.
  Ledgers     I9 (10,686 rows) and Int3 (270,062 cases + 36 hole rows) are
              rebuilt with BOTH interval engines. The integer tables must be
              identical. Lower energies are floored, adverse costs are ceiled.

Usage:  python verify_independent.py [--witness PATH] [--out DIR] [--skip-ledgers]
"""
import hashlib
import json
import os
import platform
import sys
import time
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, isqrt, lcm

HERE = os.path.dirname(os.path.abspath(__file__))
FACT = [factorial(n) for n in range(80)]


def cdiv(a, b):
    """Ceiling of a/b for integers, b > 0 or b < 0."""
    return -((-a) // b)


# =============================================================================
# 1. Own certified kernel: integer series with explicit remainders
# =============================================================================

def icbrt(n):
    """Floor of the cube root of an integer n >= 0."""
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 2) // 3)
    while True:
        y = (2 * x + n // (x * x)) // 3
        if y >= x:
            break
        x = y
    while x * x * x > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x


def atan_inv_bounds(n, P):
    """(lo, hi) with lo/2^P <= atan(1/n) <= hi/2^P, integer n >= 2.
    Alternating series with decreasing terms: |S - S_K| <= a_K."""
    one = 1 << P
    n2 = n * n
    pw_lo, pw_hi = one // n, cdiv(one, n)
    L = U = 0
    k = 0
    while True:
        t_lo, t_hi = pw_lo // (2 * k + 1), cdiv(pw_hi, 2 * k + 1)
        if t_hi <= 1:
            return L - t_hi, U + t_hi
        if k % 2 == 0:
            L += t_lo
            U += t_hi
        else:
            L -= t_hi
            U -= t_lo
        pw_lo, pw_hi = pw_lo // n2, cdiv(pw_hi, n2)
        k += 1


def pi_bounds(P):
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a, b = atan_inv_bounds(5, P + 8), atan_inv_bounds(239, P + 8)
    return (16 * a[0] - 4 * b[1]) >> 8, cdiv(16 * a[1] - 4 * b[0], 256)


def atanh_bounds(a, b, P):
    """(lo, hi) for atanh(a/b), integers 0 <= 3a <= b. Positive series.
    Remainder after the terms kept: <= z^(2j+1)/((2j+1)(1-z^2)) <= (9/8) t_j."""
    if a == 0:
        return 0, 0
    assert 0 < 3 * a <= b
    one = 1 << P
    a2, b2 = a * a, b * b
    z_lo, z_hi = (one * a) // b, cdiv(one * a, b)
    L = U = 0
    j = 0
    while True:
        t_lo, t_hi = z_lo // (2 * j + 1), cdiv(z_hi, 2 * j + 1)
        if t_hi <= 1:
            return L, U + 2
        L += t_lo
        U += t_hi
        z_lo, z_hi = (z_lo * a2) // b2, cdiv(z_hi * a2, b2)
        j += 1


_LOG2 = {}


def log_int_bounds(n, P):
    """(lo, hi) for log(n), integer n >= 1: n = 2^k m, log m = 2 atanh((m-1)/(m+1))."""
    assert n >= 1
    if P not in _LOG2:
        lo, hi = atanh_bounds(1, 3, P)
        _LOG2[P] = (2 * lo, 2 * hi)
    k = n.bit_length() - 1
    lo, hi = atanh_bounds(n - (1 << k), n + (1 << k), P)
    return k * _LOG2[P][0] + 2 * lo, k * _LOG2[P][1] + 2 * hi


def exp_neg_bounds(q, rel_bits):
    """(lo, hi, P) with lo/2^P <= exp(-q) <= hi/2^P for a Fraction q >= 0.
    Alternating Taylor series at x = q/2^s <= 1/2, then s outward squarings."""
    q = Q(q)
    assert q >= 0
    s = 0
    while q > Q(1 << s, 2):
        s += 1
    P = rel_bits + int(q * Q(1443, 1000)) + 2 * s + 48
    one = 1 << P
    if q == 0:
        return one, one, P
    x = q / (1 << s)
    a, b = x.numerator, x.denominator
    t_lo = t_hi = one
    L = U = one
    k = 1
    while True:
        t_lo, t_hi = (t_lo * a) // (b * k), cdiv(t_hi * a, b * k)
        if t_hi <= 1:
            L -= t_hi
            U += t_hi
            break
        if k % 2:
            L -= t_hi
            U -= t_lo
        else:
            L += t_lo
            U += t_hi
        k += 1
    assert L > 0
    for _ in range(s):
        L, U = (L * L) >> P, cdiv(U * U, one)
    assert L > 0
    return L, U, P


def sin_bounds(q, P):
    """(lo, hi) for sin(q), Fraction 0 < q < 2 (terms decrease since q^2 < 6)."""
    q = Q(q)
    assert 0 < q < 2
    a, b = q.numerator, q.denominator
    one = 1 << P
    a2, b2 = a * a, b * b
    t_lo, t_hi = (one * a) // b, cdiv(one * a, b)
    L, U = t_lo, t_hi
    k = 1
    while True:
        den = b2 * (2 * k) * (2 * k + 1)
        t_lo, t_hi = (t_lo * a2) // den, cdiv(t_hi * a2, den)
        if t_hi <= 1:
            return L - t_hi, U + t_hi
        if k % 2:
            L -= t_hi
            U -= t_lo
        else:
            L += t_lo
            U += t_hi
        k += 1


class FI:
    """Closed interval [lo, hi] / 2^P on Python integers. Every operation rounds outward."""
    __slots__ = ("lo", "hi")
    P = 384

    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo = lo
        self.hi = hi

    @classmethod
    def of(cls, x):
        if isinstance(x, FI):
            return x
        if isinstance(x, int):
            return cls(x << cls.P, x << cls.P)
        assert not isinstance(x, float), "floats are not allowed"
        q = Q(x)
        n = q.numerator << cls.P
        return cls(n // q.denominator, cdiv(n, q.denominator))

    def __neg__(self):
        return FI(-self.hi, -self.lo)

    def __add__(self, o):
        o = FI.of(o)
        return FI(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __sub__(self, o):
        o = FI.of(o)
        return FI(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return FI.of(o) - self

    def __mul__(self, o):
        if isinstance(o, int):
            a, b = self.lo * o, self.hi * o
            return FI(a, b) if o >= 0 else FI(b, a)
        o = FI.of(o)
        P = FI.P
        if self.lo >= 0 and o.lo >= 0:
            return FI((self.lo * o.lo) >> P, -((-(self.hi * o.hi)) >> P))
        ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return FI(min(ps) >> P, -((-max(ps)) >> P))

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, int):
            assert o != 0
            if o > 0:
                return FI(self.lo // o, cdiv(self.hi, o))
            return FI(self.hi // o, cdiv(self.lo, o))
        o = FI.of(o)
        assert o.lo > 0 or o.hi < 0, "division by an interval that contains zero"
        P = FI.P
        lo = min((a << P) // b for a in (self.lo, self.hi) for b in (o.lo, o.hi))
        hi = max(cdiv(a << P, b) for a in (self.lo, self.hi) for b in (o.lo, o.hi))
        return FI(lo, hi)

    def __rtruediv__(self, o):
        return FI.of(o) / self

    def sqrt(self):
        assert self.lo >= 0
        P = FI.P
        lo = isqrt(self.lo << P)
        h = self.hi << P
        r = isqrt(h)
        return FI(lo, r if r * r == h else r + 1)


def q_of_mpf(t):
    """Exact Fraction of a raw mpmath mpf tuple (sign, man, exp, bc)."""
    s, m, e, _ = t
    m = int(m)
    v = Q(m << e) if e >= 0 else Q(m, 1 << (-e))
    return -v if s else v


class OwnBackend:
    """Interval engine 1: own fixed-point integers and own series."""
    name = "own-integer-kernel"

    def __init__(self, bits=384):
        FI.P = bits
        self.bits = bits
        self._pi = None

    c = staticmethod(FI.of)

    def span(self, qlo, qhi):
        return FI(FI.of(qlo).lo, FI.of(qhi).hi)

    def sqrt(self, x):
        return FI.of(x).sqrt()

    def pi(self):
        if self._pi is None:
            self._pi = FI(*pi_bounds(FI.P))
        return self._pi

    def sin(self, q):
        return FI(*sin_bounds(q, FI.P))

    def exp_neg(self, q):
        lo, hi, P = exp_neg_bounds(q, FI.P)
        return self.span(Q(lo, 1 << P), Q(hi, 1 << P))

    def log_int(self, n):
        return FI(*log_int_bounds(n, FI.P))

    def pow23(self, q):
        """q^(2/3) for a positive Fraction q, by integer cube roots."""
        q = Q(q)
        num, den = q.numerator ** 2 << (3 * FI.P), q.denominator ** 2
        lo = icbrt(num // den)
        up = cdiv(num, den)
        hi = icbrt(up)
        if hi ** 3 != up:
            hi += 1
        return FI(lo, hi)

    def min(self, a, b):
        a, b = FI.of(a), FI.of(b)
        return FI(min(a.lo, b.lo), min(a.hi, b.hi))

    def max(self, a, b):
        a, b = FI.of(a), FI.of(b)
        return FI(max(a.lo, b.lo), max(a.hi, b.hi))

    def lo_pt(self, x):
        return FI(x.lo, x.lo)

    def hi_pt(self, x):
        return FI(x.hi, x.hi)

    def lo_q(self, x):
        return Q(FI.of(x).lo, 1 << FI.P)

    def hi_q(self, x):
        return Q(FI.of(x).hi, 1 << FI.P)

    def fl(self, x, unit):
        return (x.lo * unit) >> FI.P

    def fl_hi(self, x, unit):
        return (x.hi * unit) >> FI.P

    def ce(self, x, unit):
        return cdiv(x.hi * unit, 1 << FI.P)

    def gt0(self, x):
        return x.lo > 0

    def lt0(self, x):
        return x.hi < 0

    def less(self, a, b):
        return FI.of(a).hi < FI.of(b).lo


class MpBackend:
    """Interval engine 2: mpmath.iv. Every constant enters as an exact rational and is audited."""
    name = "mpmath.iv"

    def __init__(self, bits=256):
        import mpmath
        self.iv = mpmath.iv
        self.iv.prec = bits
        self.bits = bits
        self.version = mpmath.__version__
        self.cls = type(self.iv.mpf(1))
        self.audited = 0

    def c(self, x):
        if isinstance(x, self.cls):
            return x
        assert not isinstance(x, float), "floats are not allowed"
        q = Q(x)
        v = self.iv.mpf(q.numerator)
        if q.denominator != 1:
            v = v / self.iv.mpf(q.denominator)
        a, b = v._mpi_
        assert q_of_mpf(a) <= q <= q_of_mpf(b), "mpmath constant does not enclose the exact value"
        self.audited += 1
        return v

    def span(self, qlo, qhi):
        a, b = self.c(qlo), self.c(qhi)
        return self.iv.make_mpf((a._mpi_[0], b._mpi_[1]))

    def sqrt(self, x):
        return self.iv.sqrt(self.c(x))

    def pi(self):
        return self.iv.pi + 0

    def sin(self, q):
        return self.iv.sin(self.c(q))

    def exp_neg(self, q):
        return self.iv.exp(-self.c(q))

    def log_int(self, n):
        return self.iv.log(self.c(n))

    def pow23(self, q):
        return self.iv.exp(self.iv.log(self.c(q)) * 2 / 3)

    def min(self, a, b):
        a, b = self.c(a)._mpi_, self.c(b)._mpi_
        return self.iv.make_mpf((min(a[0], b[0], key=q_of_mpf), min(a[1], b[1], key=q_of_mpf)))

    def max(self, a, b):
        a, b = self.c(a)._mpi_, self.c(b)._mpi_
        return self.iv.make_mpf((max(a[0], b[0], key=q_of_mpf), max(a[1], b[1], key=q_of_mpf)))

    def lo_pt(self, x):
        a = x._mpi_[0]
        return self.iv.make_mpf((a, a))

    def hi_pt(self, x):
        b = x._mpi_[1]
        return self.iv.make_mpf((b, b))

    def lo_q(self, x):
        return q_of_mpf(self.c(x)._mpi_[0])

    def hi_q(self, x):
        return q_of_mpf(self.c(x)._mpi_[1])

    def fl(self, x, unit):
        v = self.lo_q(x) * unit
        return v.numerator // v.denominator

    def fl_hi(self, x, unit):
        v = self.hi_q(x) * unit
        return v.numerator // v.denominator

    def ce(self, x, unit):
        v = self.hi_q(x) * unit
        return cdiv(v.numerator, v.denominator)

    def gt0(self, x):
        return self.lo_q(x) > 0

    def lt0(self, x):
        return self.hi_q(x) < 0

    def less(self, a, b):
        return self.hi_q(a) < self.lo_q(b)


def fmt(q, sig=26, up=False):
    """Decimal string of a Fraction with `sig` significant digits, rounded down (or up)."""
    q = Q(q)
    if q == 0:
        return "0"
    neg = q < 0
    a = -q if neg else q
    e = len(str(a.numerator)) - len(str(a.denominator))
    while a >= Q(10) ** (e + 1):
        e += 1
    while a < Q(10) ** e:
        e -= 1
    scaled = a * Q(10) ** (sig - 1 - e)
    toward_inf = up != neg          # magnitude rounds up iff (up and positive) or (down and negative)
    m = cdiv(scaled.numerator, scaled.denominator) if toward_inf else scaled.numerator // scaled.denominator
    if m == 10 ** sig:              # exact carry: 10^sig * 10^(e-sig+1) = 10^(sig-1) * 10^(e+1-sig+1)
        m = 10 ** (sig - 1)
        e += 1
    s = str(m)
    return ("-" if neg else "") + s[0] + "." + s[1:] + "e" + str(e)


# =============================================================================
# 2. Exact polynomial algebra (integer coefficients, packed exponents)
# =============================================================================

def key(i, j, k):
    return i | (j << 6) | (k << 12)


def unkey(e):
    return e & 63, (e >> 6) & 63, e >> 12


def p_add(a, b, c=1):
    """a += c*b in place."""
    for e, v in b.items():
        nv = a.get(e, 0) + c * v
        if nv:
            a[e] = nv
        else:
            a.pop(e, None)
    return a


def p_mul(a, b):
    out = {}
    get = out.get
    for ea, va in a.items():
        for eb, vb in b.items():
            e = ea + eb
            out[e] = get(e, 0) + va * vb
    return {e: v for e, v in out.items() if v}


def p_scale(a, c):
    return {e: v * c for e, v in a.items()} if c else {}


def p_der(a, var):
    sh = 6 * var
    out = {}
    for e, v in a.items():
        n = (e >> sh) & 63
        if n:
            out[e - (1 << sh)] = v * n
    return out


def p_shift(a, i, j, k):
    d = key(i, j, k)
    return {e + d: v for e, v in a.items()}


def p_deg(a):
    return max((sum(unkey(e)) for e in a), default=0)


def p_subst(a, f1, f2, f3):
    """a(v1, v2, v3) with v_l replaced by the polynomials f_l."""
    deg = p_deg(a)
    tabs = []
    for f in (f1, f2, f3):
        t = [{0: 1}]
        for _ in range(deg):
            t.append(p_mul(t[-1], f))
        tabs.append(t)
    out = {}
    c12 = {}
    for e, v in a.items():
        i, j, k = unkey(e)
        m = c12.get((i, j))
        if m is None:
            m = c12[(i, j)] = p_mul(tabs[0][i], tabs[1][j])
        p_add(out, p_mul(m, tabs[2][k]), v)
    return out


V1, V2, V3 = key(1, 0, 0), key(0, 1, 0), key(0, 0, 1)
# perimetric: x=(s+u-r)/2, y=(r+u-s)/2, z=(r+s-u)/2 ; r=y+z, s=x+z, u=x+y
TWO_X = {V2: 1, V3: 1, V1: -1}      # in (r,s,u)
TWO_Y = {V1: 1, V3: 1, V2: -1}
TWO_Z = {V1: 1, V2: 1, V3: -1}
R_XYZ = {V2: 1, V3: 1}              # in (x,y,z)
S_XYZ = {V1: 1, V3: 1}
U_XYZ = {V1: 1, V2: 1}
W_XYZ = p_mul(p_mul(R_XYZ, S_XYZ), U_XYZ)       # r s u
SHIFT_B = Q(527751016544377, 10 ** 15)          # trial shift b (a free parameter of the bound)


def load_blocks(w):
    """Witness -> blocks. Each block: polynomial (integer coefficients) times exp(-a r - b s - c u),
    rates in hundredths. Order in the file: ascending total degree, then i, then j."""
    coeffs = iter(w["integer_coefficients"])
    D = max(deg for _, deg in w["sets"])
    blocks = []
    for (a, b, c), deg in w["sets"]:
        d = {}
        for n in range(deg + 1):
            for i in range(n + 1):
                for j in range(n - i + 1):
                    d[(i, j, n - i - j)] = int(next(coeffs))
        ex = {(j, i, k): v for (i, j, k), v in d.items()}     # exchange of the two electrons: x <-> y
        for src, abc in ((d, (a, b, c)), (ex, (b, a, c))):
            scaled = {key(i, j, k): v << (D - i - j - k) for (i, j, k), v in src.items() if v}
            q = p_subst(scaled, TWO_X, TWO_Y, TWO_Z)           # 2^D p, as a polynomial in (r,s,u)
            psi = {key(i, j, k): v << D for (i, j, k), v in src.items() if v}   # 2^D p in (x,y,z)
            assert p_subst(q, R_XYZ, S_XYZ, U_XYZ) == psi, "perimetric substitution self-test"
            blocks.append(dict(rsu=q, abc=abc, psi=psi, rates=(abc[1] + abc[2], abc[0] + abc[2], abc[0] + abc[1])))
    assert next(coeffs, None) is None
    return blocks, D


def apply_rsuH(q, abc):
    """20000 * r s u * H applied to q(r,s,u) exp(-(a r + b s + c u)/100), exponential stripped.
    H = -1/2 [d_rr + 2/r d_r + d_ss + 2/s d_s + 2 d_uu + 4/u d_u
              + (r^2-s^2+u^2)/(r u) d_r d_u + (s^2-r^2+u^2)/(s u) d_s d_u] - 1/r - 1/s + 1/u.
    With D_v = 100 d_v - rate_v (so d_v -> D_v/100 on the polynomial part)."""
    a, b, c = abc

    def D(p, var, rate):
        return p_add(p_scale(p_der(p, var), 100), p, -rate)

    qr, qs, qu = D(q, 0, a), D(q, 1, b), D(q, 2, c)
    qrr, qss, quu = D(qr, 0, a), D(qs, 1, b), D(qu, 2, c)
    qru, qsu = D(qu, 0, a), D(qu, 1, b)
    t = {}
    p_add(t, qrr)
    p_add(t, qss)
    p_add(t, quu, 2)
    out = {}
    p_add(out, p_shift(t, 1, 1, 1), -1)                    # - r s u (D_r^2 + D_s^2 + 2 D_u^2)
    p_add(out, p_shift(qr, 0, 1, 1), -200)                 # - 100 (2 s u D_r)
    p_add(out, p_shift(qs, 1, 0, 1), -200)                 # - 100 (2 r u D_s)
    p_add(out, p_shift(qu, 1, 1, 0), -400)                 # - 100 (4 r s D_u)
    p_add(out, p_shift(qru, 2, 1, 0), -1)                  # - s (r^2 - s^2 + u^2) D_r D_u
    p_add(out, p_shift(qru, 0, 3, 0), 1)
    p_add(out, p_shift(qru, 0, 1, 2), -1)
    p_add(out, p_shift(qsu, 1, 2, 0), -1)                  # - r (s^2 - r^2 + u^2) D_s D_u
    p_add(out, p_shift(qsu, 3, 0, 0), 1)
    p_add(out, p_shift(qsu, 1, 0, 2), -1)
    p_add(out, p_shift(q, 1, 1, 0), 20000)                 # + 20000 (r s - s u - r u)
    p_add(out, p_shift(q, 0, 1, 1), -20000)
    p_add(out, p_shift(q, 1, 0, 1), -20000)
    return out


def plain_integral(poly, P):
    """Exact int over the octant of poly(x,y,z) exp(-(P1 x + P2 y + P3 z)/100) dx dy dz."""
    if not poly:
        return Q(0)
    dm = [0, 0, 0]
    for e in poly:
        t = unkey(e)
        for l in range(3):
            if t[l] > dm[l]:
                dm[l] = t[l]
    pw = [[P[l] ** n for n in range(dm[l] + 1)] for l in range(3)]
    num = 0
    for e, v in poly.items():
        i, j, k = unkey(e)
        num += v * FACT[i] * FACT[j] * FACT[k] * 100 ** (i + j + k + 3) * pw[0][dm[0] - i] * pw[1][dm[1] - j] * pw[2][dm[2] - k]
    return Q(num, pw[0][dm[0]] * P[0] * pw[1][dm[1]] * P[1] * pw[2][dm[2]] * P[2])


# =============================================================================
# 3. Exact tables for the weighted moments and the tails
# =============================================================================
# M(i,j,k) = int_{octant} x^i y^j z^k exp(-P.x) / (x+y+z) d^3x        (integer rates P)
# Tangential integration by parts with the field (d_x - d_y), which kills 1/(x+y+z):
#   (P1-P2) M(i,j,k) = i M(i-1,j,k) - j M(i,j-1,k) + [i=0] M2_yz(j,k) - [j=0] M2_xz(i,k)
# The same step in two dimensions, M2(m,k) = int x^m y^k exp(-Pa x - Pb y)/(x+y):
#   (Pa-Pb) M2(m,k) = m M2(m-1,k) - k M2(m,k-1) + [m=0] (k-1)!/Pb^k - [k=0] (m-1)!/Pa^m
#   (Pa-Pb) M2(0,0) = log(Pa/Pb)                                       (Frullani)
# If P1 = P2: M(i,j,k) = i! j!/(i+j+1)! * M2(i+j+1, k; P1, P3)          (integrate x at fixed x+y)
# Sum rule, NOT used to build the tables, used to verify every entry:
#   M(i+1,j,k) + M(i,j+1,k) + M(i,j,k+1) = i! j! k! / (P1^(i+1) P2^(j+1) P3^(k+1))

def table2(Pa, Pb, n):
    """dict (m,k) -> (rational part, coefficient of log(Pa/Pb)), for m + k <= n."""
    d = Pa - Pb
    assert d != 0
    T = {(0, 0): (Q(0), Q(1, d))}
    for L in range(1, n + 1):
        for m in range(L + 1):
            k = L - m
            r = c = Q(0)
            if m:
                t = T[(m - 1, k)]
                r += m * t[0]
                c += m * t[1]
            if k:
                t = T[(m, k - 1)]
                r -= k * t[0]
                c -= k * t[1]
            if m == 0:
                r += Q(FACT[k - 1], Pb ** k)
            if k == 0:
                r -= Q(FACT[m - 1], Pa ** m)
            T[(m, k)] = (r / d, c / d)
    return T


def check_sum_rule2(T, Pa, Pb, n):
    bad = 0
    for L in range(n):
        for m in range(L + 1):
            k = L - m
            a, b = T[(m + 1, k)], T[(m, k + 1)]
            if a[0] + b[0] != Q(FACT[m] * FACT[k], Pa ** (m + 1) * Pb ** (k + 1)) or a[1] + b[1] != 0:
                bad += 1
    return bad


def table3(P, n):
    """dict (i,j,k) -> (rational, c1, c2, c3): value = rational + sum_l c_l log(P_l), for i+j+k <= n."""
    P1, P2, P3 = P
    T = {}
    if P1 == P2:
        assert P3 != P1
        T2 = table2(P1, P3, n + 1)
        assert check_sum_rule2(T2, P1, P3, n + 1) == 0
        for i in range(n + 1):
            for j in range(n + 1 - i):
                f = Q(FACT[i] * FACT[j], FACT[i + j + 1])
                for k in range(n + 1 - i - j):
                    t = T2[(i + j + 1, k)]
                    T[(i, j, k)] = (f * t[0], f * t[1], Q(0), -f * t[1])
        return T
    assert len({P1, P2, P3}) == 3
    Tyz = table2(P2, P3, n)
    Txz = table2(P1, P3, n)
    assert check_sum_rule2(Tyz, P2, P3, n) == 0 and check_sum_rule2(Txz, P1, P3, n) == 0
    d = P1 - P2
    raw = {}
    for k in range(n + 1):
        for L in range(n - k + 1):
            for i in range(L + 1):
                j = L - i
                r = cy = cx = Q(0)
                if i:
                    t = raw[(i - 1, j, k)]
                    r += i * t[0]
                    cy += i * t[1]
                    cx += i * t[2]
                if j:
                    t = raw[(i, j - 1, k)]
                    r -= j * t[0]
                    cy -= j * t[1]
                    cx -= j * t[2]
                if i == 0:
                    t = Tyz[(j, k)]
                    r += t[0]
                    cy += t[1]
                if j == 0:
                    t = Txz[(i, k)]
                    r -= t[0]
                    cx -= t[1]
                raw[(i, j, k)] = (r / d, cy / d, cx / d)
    for e, (r, cy, cx) in raw.items():          # cy multiplies log(P2/P3), cx multiplies log(P1/P3)
        T[e] = (r, cx, cy, -cx - cy)
    return T


def check_sum_rule3(T, P, n):
    P1, P2, P3 = P
    bad = 0
    for i in range(n):
        for j in range(n - i):
            for k in range(n - i - j):
                a, b, c = T[(i + 1, j, k)], T[(i, j + 1, k)], T[(i, j, k + 1)]
                if a[0] + b[0] + c[0] != Q(FACT[i] * FACT[j] * FACT[k], P1 ** (i + 1) * P2 ** (j + 1) * P3 ** (k + 1)):
                    bad += 1
                elif any(a[l] + b[l] + c[l] != 0 for l in (1, 2, 3)):
                    bad += 1
    return bad


def riemann_bracket(P, n):
    """Elementary rigorous bracket of I(n) = int_0^inf prod (t+P_l)^(-n_l) dt, by left and right
    Riemann sums of the decreasing integrand plus a power-law tail bound. Returns Fractions (lo, hi)
    for I(n) * prod P_l^(n_l)."""
    tot = sum(n)
    scale = 1 / sum(Q(nl, pl) for nl, pl in zip(n, P))          # decay length of the integrand
    h = scale / 48
    steps = 48 * 36

    def f(m):
        t = h * m
        v = FI.of(1)
        for nl, pl in zip(n, P):
            base = FI.of(1 + t / pl)
            e = nl
            while e:
                if e & 1:
                    v = v * base
                base = base * base
                e >>= 1
        return 1 / v
    vals = [f(m) for m in range(steps + 1)]
    lo = sum((v.lo for v in vals[1:]), 0)
    hi = sum((v.hi for v in vals[:-1]), 0)
    T = h * steps
    # for t >= T: f(t) <= f(T) ((T+Pmax)/(t+Pmax))^tot, so the tail is <= f(T) (T+Pmax)/(tot-1)
    tail = Q(vals[-1].hi, 1 << FI.P) * (T + max(P)) / (tot - 1)
    return Q(lo, 1 << FI.P) * h, Q(hi, 1 << FI.P) * h + tail


# T(j,k) = int int_{y+z > tau, y,z >= 0} y^j z^k exp(-a y - b z) dy dz   (a, b, tau rational)
# The field (d_y - d_z) is tangent to the line y + z = tau:
#   (a-b) T(j,k) = j T(j-1,k) - k T(j,k-1) + [j=0] G_k(b) - [k=0] G_j(a),
#   G_m(a) = int_tau^inf u^m e^(-a u) du = e^(-a tau) g_m(a),  g_m = (tau^m + m g_(m-1))/a, g_0 = 1/a
# If a = b: T(j,k) = j! k!/(j+k+1)! G_(j+k+1)(a).
# Each entry is stored as (coefficient of e^(-a tau), coefficient of e^(-b tau)).

def tail_table(a, b, tau, n):
    def g(rate, top):
        out = [1 / Q(rate)]
        for m in range(1, top + 1):
            out.append((Q(tau) ** m + m * out[-1]) / rate)
        return out
    T = {}
    if a == b:
        ga = g(a, n + 1)
        for j in range(n + 1):
            for k in range(n + 1 - j):
                T[(j, k)] = (Q(FACT[j] * FACT[k], FACT[j + k + 1]) * ga[j + k + 1], Q(0))
        return T
    ga, gb = g(a, n), g(b, n)
    d = Q(a) - Q(b)
    for L in range(n + 1):
        for j in range(L + 1):
            k = L - j
            ca = cb = Q(0)
            if j:
                t = T[(j - 1, k)]
                ca += j * t[0]
                cb += j * t[1]
            if k:
                t = T[(j, k - 1)]
                ca -= k * t[0]
                cb -= k * t[1]
            if j == 0:
                cb += gb[k]
            if k == 0:
                ca -= ga[j]
            T[(j, k)] = (ca / d, cb / d)
    return T


# =============================================================================
# 4. G1: the H^- atomic input, exact
# =============================================================================

def g1_exact(w, tail_radii=(19, 24, 30, 38, 40), log=print, spot=True):
    t0 = time.time()
    blocks, D = load_blocks(w)
    for bk in blocks:
        bk["H"] = p_subst(apply_rsuH(bk["rsu"], bk["abc"]), R_XYZ, S_XYZ, U_XYZ)       # 2e4 rsu H psi
        wp = p_mul(W_XYZ, bk["psi"])
        res = p_scale(bk["H"], 10 ** 15)
        p_add(res, wp, 20000 * SHIFT_B.numerator)                                       # 2e19 rsu (H+b) psi
        bk["res"] = res
    nb = len(blocks)
    log(f"  blocks: {nb}, max degree {D}, operator applied ({time.time() - t0:.1f} s)")

    dens, resq = {}, {}
    emat = [[None] * nb for _ in range(nb)]
    for I in range(nb):
        for J in range(nb):
            p = tuple(x + y for x, y in zip(blocks[I]["rates"], blocks[J]["rates"]))
            emat[I][J] = plain_integral(p_mul(blocks[I]["psi"], blocks[J]["H"]), p)
            if J < I:
                continue
            mult = 1 if I == J else 2
            p_add(dens.setdefault(p, {}), p_mul(blocks[I]["psi"], blocks[J]["psi"]), mult)
            p_add(resq.setdefault(p, {}), p_mul(blocks[I]["res"], blocks[J]["res"]), mult)
    asym = sum(1 for I in range(nb) for J in range(I) if emat[I][J] != emat[J][I])
    assert asym == 0, "energy matrix is not symmetric: operator or measure is wrong"
    log(f"  pair products done, {len(dens)} rate triples, energy matrix exactly symmetric ({time.time() - t0:.1f} s)")

    rr = p_mul(R_XYZ, R_XYZ)
    ss = p_mul(S_XYZ, S_XYZ)
    uu = p_mul(U_XYZ, U_XYZ)
    w_s2 = p_add(dict(rr), ss)
    w_s4 = p_add(p_mul(rr, rr), p_mul(ss, ss))
    w_d2 = p_add(p_add(p_scale(rr, 2), ss, 2), uu, -1)
    densW = {p: p_mul(q, W_XYZ) for p, q in dens.items()}
    N = sum((plain_integral(q, p) for p, q in densW.items()), Q(0))
    E = sum((emat[I][J] for I in range(nb) for J in range(nb)), Q(0)) / 20000
    mu = E / N
    mom = {name: sum((plain_integral(p_mul(q, wt), p) for p, q in densW.items()), Q(0)) / N
           for name, wt in (("s2", w_s2), ("s4", w_s4), ("D2", w_d2))}
    log(f"  norm, energy, moments exact ({time.time() - t0:.1f} s)")

    # ---- J = [ sum_p int resq_p e^(-p.x)/(x+y+z) ] / ( (2e19)^2 * 2 N ), exact as rational + logs
    rat = Q(0)
    logc = {}
    stats = dict(triples=0, merged_rate_triples=0, table_entries=0, sum_rule_identities=0, sum_rule_failures=0,
                 riemann_spot_checks=0, riemann_spot_failures=0)
    spots = []
    for p, q in sorted(resq.items()):
        n = p_deg(q)
        T = table3(p, n)
        stats["triples"] += 1
        stats["merged_rate_triples"] += int(p[0] == p[1])
        stats["table_entries"] += len(T)
        stats["sum_rule_identities"] += n * (n + 1) * (n + 2) // 6
        stats["sum_rule_failures"] += check_sum_rule3(T, p, n)
        if spot:
            for (i, j, k) in ((0, 0, 0), (n // 3, n // 3, n // 3), (n, 0, 0), (0, n // 2, n - n // 2)):
                spots.append((p, (i, j, k), T[(i, j, k)]))
        # common denominator for this triple, then integer sums
        den = 1
        for t in T.values():
            den = lcm(den, t[0].denominator, t[1].denominator, t[2].denominator, t[3].denominator)
        acc = [0, 0, 0, 0]
        for e, v in q.items():
            i, j, k = unkey(e)
            t = T[(i, j, k)]
            f = v * 100 ** (i + j + k + 2)
            for l in range(4):
                if t[l]:
                    acc[l] += f * (t[l].numerator * (den // t[l].denominator))
        rat += Q(acc[0], den)
        for l in range(3):
            if acc[l + 1]:
                logc[p[l]] = logc.get(p[l], Q(0)) + Q(acc[l + 1], den)
    assert stats["sum_rule_failures"] == 0, "sum rule failed: a weighted moment table is wrong"
    assert sum(logc.values(), Q(0)) == 0, "log coefficients must sum to zero"
    jden = Q(2 * 10 ** 19) ** 2 * 2 * N
    log(f"  weighted moment tables exact: {stats['table_entries']} entries, "
        f"{stats['sum_rule_identities']} sum-rule identities hold exactly ({time.time() - t0:.1f} s)")

    # ---- J enclosure: exact rationals, certified integer logs; raise the precision until tight
    bits = 2048
    while True:
        lo = hi = rat
        for Pv, cf in logc.items():
            l, h = log_int_bounds(Pv, bits)
            a, b = cf * Q(l, 1 << bits), cf * Q(h, 1 << bits)
            lo += min(a, b)
            hi += max(a, b)
        if lo > 0 and (hi - lo) * 2 ** 160 < lo:
            break
        bits *= 2
        assert bits <= 1 << 17, "J enclosure does not converge"
    J_lo, J_hi = lo / jden, hi / jden
    cancel_bits = (abs(rat.numerator).bit_length() - rat.denominator.bit_length()) - (lo.numerator.bit_length() - lo.denominator.bit_length())
    log(f"  J enclosed with {bits}-bit logs; cancellation about {cancel_bits} bits ({time.time() - t0:.1f} s)")

    # ---- elementary Riemann brackets for sample table entries (pins the log normalization)
    if spot:
        for p, (i, j, k), t in spots[::3][:40]:
            n3 = (i + 1, j + 1, k + 1)
            lo_b, hi_b = riemann_bracket(p, n3)
            sc = Q(FACT[i] * FACT[j] * FACT[k], p[0] ** n3[0] * p[1] ** n3[1] * p[2] ** n3[2])
            pb = 2048
            while True:
                v_lo = v_hi = t[0]
                for l in range(3):
                    if t[l + 1]:
                        a_, b_ = log_int_bounds(p[l], pb)
                        x1, x2 = t[l + 1] * Q(a_, 1 << pb), t[l + 1] * Q(b_, 1 << pb)
                        v_lo += min(x1, x2)
                        v_hi += max(x1, x2)
                if v_lo > 0 and (v_hi - v_lo) * 2 ** 40 < v_lo:
                    break
                pb *= 2
                assert pb <= 1 << 16
            ok = (sc * lo_b <= v_hi) and (v_lo <= sc * hi_b) and v_lo > 0
            stats["riemann_spot_checks"] += 1
            stats["riemann_spot_failures"] += int(not ok)
        assert stats["riemann_spot_failures"] == 0, "closed-form table entry outside its elementary bracket"
        log(f"  {stats['riemann_spot_checks']} table entries inside elementary Riemann brackets ({time.time() - t0:.1f} s)")

    # ---- tails: exact coefficients of exp(-P t/100)
    tails = {}
    tail_checks = 0
    for label, wt in (("count", {0: 1}), ("r2", rr)):
        pre = []
        for p, q0 in densW.items():
            q = p_mul(q0, wt) if label == "r2" else q0
            comp = {}
            for e, v in q.items():
                i, j, k = unkey(e)
                comp[(j, k)] = comp.get((j, k), Q(0)) + Q(v * FACT[i] * 100 ** (i + j + k + 3), p[0] ** (i + 1))
            pre.append((p, comp, max(j + k for j, k in comp)))
        for t in (0,) + (tuple(tail_radii) if label == "count" else tuple(r for r in tail_radii if r == 38)):
            coef = {}
            for p, comp, n in pre:
                T = tail_table(p[1], p[2], Q(t, 100), n)
                ca = cb = Q(0)
                for jk, v in comp.items():
                    ca += v * T[jk][0]
                    cb += v * T[jk][1]
                coef[p[1]] = coef.get(p[1], Q(0)) + ca
                coef[p[2]] = coef.get(p[2], Q(0)) + cb
            if t == 0:          # exact check of the tail machinery: the region is everything
                total = 2 * sum(coef.values(), Q(0)) / N
                assert total == (2 if label == "count" else mom["s2"]), "tail table fails its exact t = 0 check"
                tail_checks += 1
                continue
            lo = hi = Q(0)
            for Pv, cf in coef.items():
                if cf == 0:
                    continue
                l, h, pb = exp_neg_bounds(Q(Pv * t, 100), 700)
                a, b = cf * Q(l, 1 << pb), cf * Q(h, 1 << pb)
                lo += min(a, b)
                hi += max(a, b)
            tails[(label, t)] = (2 * lo / N, 2 * hi / N)
            assert 0 < tails[(label, t)][0]
            assert (tails[(label, t)][1] - tails[(label, t)][0]) * 2 ** 100 < tails[(label, t)][0]
    log(f"  tails exact, {tail_checks} exact t = 0 checks hold ({time.time() - t0:.1f} s)")
    return dict(mu=mu, N=N, mom=mom, J=(J_lo, J_hi), tails=tails, stats=stats, log_bits=bits,
                cancel_bits=cancel_bits, blocks=nb, terms=len(w["integer_coefficients"]),
                distinct_log_arguments=len(logc), seconds=round(time.time() - t0, 1))


def toy_selftest(log=print):
    """psi = exp(-r-s) (plus its exchange). Known exactly: energy -3/8, <r^2+s^2> = 6, <r^4+s^4> = 45,
    <|r1+r2|^2> = 6, count beyond t = 2 e^(-2t) (1 + 2t + 2t^2)."""
    g = g1_exact({"sets": [[[100, 100, 0], 0]], "integer_coefficients": [1]}, tail_radii=(2, 5), log=lambda *_: None)
    assert g["mu"] == Q(-3, 8), g["mu"]
    assert g["mom"]["s2"] == 6 and g["mom"]["s4"] == 45 and g["mom"]["D2"] == 6, g["mom"]
    for t in (2, 5):
        l, h, pb = exp_neg_bounds(Q(2 * t), 300)
        c = 2 * (1 + 2 * t + 2 * t * t)
        lo, hi = g["tails"][("count", t)]
        assert lo <= c * Q(h, 1 << pb) and c * Q(l, 1 << pb) <= hi, "toy tail"
    assert g["J"][0] > 0
    # second toy with two different exponents: energy of exp(-a r - b s) + exchange has a closed form
    a, b = Q(3, 2), Q(1, 2)
    g2 = g1_exact({"sets": [[[150, 50, 0], 0]], "integer_coefficients": [1]}, tail_radii=(2,), log=lambda *_: None)
    s = a + b
    norm = 2 / (a * b) ** 3 + 2 * 64 / s ** 6                                   # <psi,psi>/pi^2
    kin = (a * a + b * b) / (a * b) ** 3 + 2 * a * b * 64 / s ** 6              # kinetic
    nuc = -2 * ((a + b) / (a * b) ** 3 + 2 * 32 / s ** 5)                        # -1/r - 1/s
    rep = 2 * (a * a + 3 * a * b + b * b) / ((a * b) ** 2 * s ** 3) + 2 * 20 / s ** 5     # 1/u, direct + exchange
    assert g2["mu"] == (kin + nuc + rep) / norm, (g2["mu"], (kin + nuc + rep) / norm)
    log("  toy self-tests: exp(-r-s) gives -3/8, 6, 45, 6 and the exact tail; two-exponent energy matches its closed form")
    return True


# =============================================================================
# 5. Scalar lemma checks (run once per interval engine)
# =============================================================================

def scalar_checks(B, g):
    C = B.c
    out = []

    def rec(cid, text, lhs, rel, rhs):
        lhs, rhs = C(lhs), C(rhs)
        ok = B.less(lhs, rhs) if rel == "<" else B.less(rhs, lhs)
        out.append(dict(id=cid, claim=text, relation=rel, ok=bool(ok),
                        lhs=[fmt(B.lo_q(lhs)), fmt(B.hi_q(lhs), up=True)],
                        rhs=[fmt(B.lo_q(rhs)), fmt(B.hi_q(rhs), up=True)]))
        return lhs

    def exact(cid, text, ok):
        out.append(dict(id=cid, claim=text, relation="exact", ok=bool(ok)))

    pi = B.pi()
    pi2 = pi * pi
    half_pi = pi / 2
    mu = g["mu"]

    # ---------------- G1 atom
    J = B.span(*g["J"])
    rec("G1.mu", "mu < -1/2, so g = -1/2 - mu > 0", mu, "<", Q(-1, 2))
    rec("G1.J", "J < 4.188e-11", J, "<", Q("4.188e-11"))
    rstar = B.sqrt(24 * J) + C(abs(mu + SHIFT_B))
    rstar = rstar * rstar
    gap = C(-Q(1, 2) - mu)
    eps = 3 * rstar / (2 * gap * gap)
    rec("G1.leak", "leakage eps = 1.5 R*/g^2 < 2e-6", eps, "<", Q("2e-6"))
    e2_low = C(mu) - 3 * rstar / (2 * gap * (1 - eps))
    a_hi = C(Q(-1, 2)) - e2_low
    rec("G1.A_lo", "A >= g = -1/2 - mu > 0.0277510165", gap, ">", Q("0.0277510165"))
    rec("G1.A_hi", "A <= -1/2 - (lower bound on e_2) < 0.027751071", a_hi, "<", Q("0.027751071"))
    rec("G1.e2", "lower bound on e_2 > -0.527751071", e2_low, ">", Q("-0.527751071"))
    rec("G1.s2", "<r^2+s^2> < 24 (exact rational)", g["mom"]["s2"], "<", 24)
    rec("G1.s4", "<r^4+s^4> < 1291 (exact rational)", g["mom"]["s4"], "<", 1291)
    rec("G1.D2", "<|r1+r2|^2> < 22.46 (exact rational)", g["mom"]["D2"], "<", Q("22.46"))
    for t, bound in ((19, "0.000344"), (24, "0.00003262"), (30, "0.000001931"), (38, "4.46e-8"), (40, "0.00000001736")):
        rec(f"G1.tail{t}", f"trial count beyond {t} < {bound}", B.span(*g["tails"][("count", t)]), "<", Q(bound))
    rec("G1.tail_r2_38", "trial sum of r^2 beyond 38 < 7.2e-5", B.span(*g["tails"][("r2", 38)]), "<", Q("7.2e-5"))
    derived = dict(R_star=rstar, gap=gap, eps=eps, e2_low=e2_low, A_hi=a_hi, J=J)

    # ---------------- transfer from the witness to the true ground state (eps < 2e-6)
    amp = C(Q("0.002"))                      # sqrt(eps ||B||) with eps = 2e-6 and ||B|| = 2
    exact("X.amp", "0.002^2 = 2e-6 * 2 exactly", Q("0.002") ** 2 == Q("2e-6") * 2)

    def lifted(p):
        v = B.sqrt(C(Q(p))) + amp
        return v * v
    rec("X.count19", "(sqrt(0.000344)+0.002)^2 < 0.000423", lifted("0.000344"), "<", Q("0.000423"))
    rec("X.count30", "(sqrt(0.000001931)+0.002)^2 < 0.0000115", lifted("0.000001931"), "<", Q("0.0000115"))
    rec("X.count24", "(sqrt(0.00003262)+0.002)^2 < 0.000060", lifted("0.00003262"), "<", Q("0.000060"))
    rec("X.count40", "(sqrt(0.00000001736)+0.002)^2 < 0.0000046", lifted("0.00000001736"), "<", Q("0.0000046"))
    v = B.sqrt(C(24)) + amp * 38
    rec("X.second38", "clipped second moment, R=38: (sqrt(24)+0.002*38)^2 < 25", v * v, "<", 25)
    v = B.sqrt(C(24)) + amp * 46
    rec("X.second46", "clipped second moment, R=46: (sqrt(24)+0.002*46)^2 < 25", v * v, "<", 25)
    v = B.sqrt(C(1291)) + amp * (38 * 38)
    rec("X.fourth38", "clipped fourth moment, R=38: (sqrt(1291)+0.002*38^2)^2 < 1600", v * v, "<", 1600)
    v = B.sqrt(C(Q("22.46") + 38 * 38 * Q("4.46e-8"))) + 2 * 38 * B.sqrt(C(Q("2e-6")))
    rec("X.dipole38", "clipped dipole square, R=38: (sqrt(22.46+38^2*4.46e-8)+76 sqrt(2e-6))^2 < 24", v * v, "<", 24)
    rec("X.B_const", "0.527751 <= -e_2: 1/2 + 0.0277510165 > 0.527751", Q(1, 2) + Q("0.0277510165"), ">", Q("0.527751"))

    # ---------------- hydrogen 1s constants
    rec("H.tail19", "H count beyond 19: 761 e^-38 < 3e-14", 761 * B.exp_neg(38), "<", Q("3e-14"))
    rec("H.tail10", "H count beyond 10: 221 e^-20 < 4.6e-7", 221 * B.exp_neg(20), "<", Q("4.6e-7"))
    rec("H.tail24", "H count beyond 24: 1201 e^-48 < 1e-16", 1201 * B.exp_neg(48), "<", Q("1e-16"))

    # ---------------- I9 scalars
    w19 = pi2 / (8 * 19 * 19)
    rec("I9.w", "w = pi^2/(8*19^2) < 0.003417453048", w19, "<", Q("0.003417453048"))
    sin14 = B.sin(Q("1.4"))
    rec("I9.angle", "1.4 < pi/2 (sin^2 is increasing on the angle range)", Q("1.4"), "<", half_pi)
    shell = C(Q("0.008") * (Q("0.527751") - Q(3, 2) / 19)) * sin14 * sin14
    rec("I9.shell", "0.008 B(19) sin^2(1.4) > w", shell, ">", w19)
    exact("I9.kin", "theta*^2/(2(b-3)^2) = 1.4^2/512 = 0.003828125", Q("1.4") ** 2 / (2 * 16 * 16) == Q("0.003828125"))
    th = Q("1.4") * (Q("9.5") - 3) / 16
    s95 = B.sin(th)
    touched = C(Q("0.17") * (Q("0.527751") - Q(3, 2) / Q("9.5"))) * s95 * s95
    rec("I9.touched", "0.17 B(9.5) sin^2(theta(9.5)) > 1/19 - 2/57", touched, ">", Q(1, 19) - Q(2, 57))
    exact("I9.touched_zero", "deficit 1/19 - 1/57 - 1/(19+s) is zero at s = 9.5 and <= 0 below", Q(1, 19) - Q(1, 57) - 1 / (19 + Q("9.5")) == 0)
    exact("I9.fractions", "0.008 + 0.17 = 0.178 < 1", Q("0.008") + Q("0.17") == Q("0.178") < 1)
    t = Q(38) / Q("83.8")
    coef = Q(2, 3) + Q("0.045") * 2 * t * t / (1 - 4 * t * t)
    rec("I9.mixed", "2/3 + 0.045*2t^2/(1-4t^2) < 0.81 at t = 38/83.8 (exact rational)", coef, "<", Q("0.81"))
    exact("I9.mixed_ratio", "c/(b R^2) < 0.045 for H (22.5/(3*38^2)) and H- (3200/(50*38^2))",
          Q("22.5") / (3 * 38 ** 2) < Q("0.045") and Q(3200, 50 * 38 ** 2) < Q("0.045"))

    def a_n(n):
        return sum(Q(comb(2 * n, 2 * l), (2 * l + 1) * (2 * n - 2 * l + 1)) for l in range(1, n))
    exact("I9.a_n", "a_n = 2^(2n+1)/((2n+2)(2n+1)) - 2/(2n+1) for n = 2..60, a_2 = 2/3, a_3 = 2, a_n <= 2*4^(n-3) for n = 4..60",
          all(a_n(n) == Q(2 ** (2 * n + 1), (2 * n + 2) * (2 * n + 1)) - Q(2, 2 * n + 1) for n in range(2, 61))
          and a_n(2) == Q(2, 3) and a_n(3) == 2 and all(a_n(n) <= 2 * 4 ** (n - 3) for n in range(4, 61)))
    cut = pi2 / (8 * 121) * C(Q("0.0000115") / (1 - Q("0.0000115")))
    rec("I9.cut", "trial cut cost pi^2/(8*11^2) p/(1-p), p = 0.0000115, < 117254e-12", cut, "<", Q(117254, 10 ** 12))
    K15 = pi2 / 2 + 15 * pi2 * C((1 + Q("0.45") ** 2) / (8 * Q("0.15") ** 2))
    rec("I9.K", "K = pi^2/2 + 15 pi^2 (1+0.45^2)/(8*0.15^2) < 993.96", K15, "<", Q("993.96"))
    rec("I9.K_low", "K > 993.95", K15, ">", Q("993.95"))
    rec("I9.switch", "inner switch cost pi^2/(8*11000^2) < 10196e-12", pi2 / (8 * 11000 ** 2), "<", Q(10196, 10 ** 12))
    one = C(Q(14) / Q("1.45") - 9 / (1 - Q(263, 11000))) - K15 / 11000
    rec("I9.outer1", "14/1.45 - 9/(1-263/11000) - K/11000 > 0.344360554309 > 0", one, ">", Q("0.344360554309"))
    two = C(Q(18) / (Q("0.30") * 11000 - 263)) + K15 / (11000 ** 2)
    rec("I9.outer2", "18/(0.30*11000-263) + K/11000^2 < 0.005935116023", two, "<", Q("0.005935116023"))

    def gs(r, R):
        return 2 / (Q(r) + R) - 1 / Q(r)
    exact("I9.gains", "g*(r) = 2/(r+38) - 1/r > 0 at r = 45.8, 564, 41.9, 22263 (interval ends; only interior critical point is a maximum)",
          all(gs(r, 38) > 0 for r in (Q("45.8"), 564, Q("41.9"), 22263)))
    exact("I9.second_near", "g*(r) + 1/(2r) >= 0 needs r >= 38/3; 19 >= 38/3; third electron: 2*19 >= 38", 3 * 19 >= 38 and 2 * 19 >= 38)
    I9 = [(-93, 0), (93, 0), (-224, 136), (224, 136), (0, -235), (-212, 53), (212, 53), (0, 69), (0, -133)]
    d2 = [(a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for a, b in combinations(I9, 2)]
    exact("I9.geometry", "min distance^2 = 7033 > 83.8^2; 83.8 > 2*38; 82^2 < 7033 (trial supports disjoint); all |X| <= 263",
          min(d2) == 7033 and Q(7033) > Q("83.8") ** 2 and Q("83.8") > 76 and 82 ** 2 < 7033
          and all(x * x + y * y <= 263 ** 2 for x, y in I9))

    # ---------------- Int3 scalars
    w22 = pi2 / (8 * 22 * 22)
    rec("Int3.w", "w = pi^2/(8*22^2) < 0.002549", w22, "<", Q("0.002549"))
    rec("Int3.angle", "0.79 < pi/2", Q("0.79"), "<", half_pi)
    s79 = B.sin(Q("0.79"))
    rec("Int3.touched", "0.14 (0.527751 - 2/6) sin^2(0.79) > 1/36 - 1/70",
        C(Q("0.14") * (Q("0.527751") - Q(1, 3))) * s79 * s79, ">", Q(1, 36) - Q(1, 70))
    exact("Int3.touched_cost", "0.14*0.79^2/72 < 0.001214 and 24^2 > 12*46", Q("0.14") * Q("0.79") ** 2 / 72 < Q("0.001214") and 24 * 24 > 12 * 46)
    cut = pi2 / (8 * 400) * C(Q("0.0000046") / (1 - Q("0.0000046")))
    rec("Int3.cut", "trial cut cost pi^2/(8*20^2) p/(1-p), p = 0.0000046, < 15e-9", cut, "<", Q(15, 10 ** 9))
    exact("Int3.gains", "min(g(100), g(960)) > 0.000946 and min(g(73), g(26457)) > 0.00003766, g(r) = 2/(r+46) - 1/r",
          min(gs(100, 46), gs(960, 46)) > Q("0.000946") and min(gs(73, 46), gs(26457, 46)) > Q("0.00003766"))
    exact("Int3.second_near", "24 >= 46/3 and 2*24 >= 46", 3 * 24 >= 46 and 2 * 24 >= 46)
    K20 = pi2 / 2 + 20 * pi2 * C((1 + Q("0.45") ** 2) / (8 * Q("0.15") ** 2))
    rec("Int3.K", "B = pi^2/2 + 20 pi^2 (1+0.45^2)/(8*0.15^2) < 1324", K20, "<", 1324)
    rec("Int3.switch", "inner switch cost pi^2/(8*13000^2) < 8e-9", pi2 / (8 * 13000 ** 2), "<", Q(8, 10 ** 9))
    one = C(Q(19) / Q("1.45") - 12 / (1 - Q(457, 13000))) - K20 / 13000
    rec("Int3.outer1", "19/1.45 - 12/(1-457/13000) - B/13000 > 0.564415097 > 0", one, ">", Q("0.564415097"))
    PTS = INT3_POINTS
    d2 = [sum((x - y) ** 2 for x, y in zip(a, b)) for a, b in combinations(PTS, 2)]
    exact("Int3.geometry", "min distance^2 >= 146^2; 146 > 2*46; 2*60 < 146; all |X| <= 457",
          min(d2) >= 146 ** 2 and 146 > 92 and 120 < 146 and all(sum(v * v for v in p) <= 457 ** 2 for p in PTS))
    return out, derived


# =============================================================================
# 6. I9 ledger (9 protons, N = 15), generic in the interval engine
# =============================================================================
I9_POINTS = [(-93, 0), (93, 0), (-224, 136), (224, 136), (0, -235), (-212, 53), (212, 53), (0, 69), (0, -133)]
INT3_POINTS = [[0, -146, -13], [174, 9, 18], [-174, 9, 18], [331, -110, -35], [-331, -110, -35], [449, 4, -64],
               [-449, 4, -64], [145, -133, 0], [-145, -133, 0], [318, 33, -6], [-318, 33, -6], [0, 0, 0]]


def compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for n in range(total + 1):
        for rest in compositions(total - n, parts - 1):
            yield (n,) + rest


def i9_ledger(B, log=print):
    """Rows in units of 1e-12 Ha. Written from I9.md, CLOSE.md sections 2, 3.2, 4.1, 6, 8, 9 and ROUTE.md 4, 7."""
    t0 = time.time()
    C = B.c
    UNIT = 10 ** 12
    X = I9_POINTS
    M = 9
    R, A_IN, RMAX, DOUT = 38, 19, 263, 11000
    D0 = C(Q("83.8"))
    A_LO, A_HI = C(Q("0.0277510165")), C(Q("0.027751071"))
    pi = B.pi()
    PI2 = pi * pi
    W = PI2 / (8 * 19 * 19)
    LAM_SHELL, LAM_TOUCH = C(Q("0.008")), C(Q("0.17"))
    KIN = C(Q("1.4") ** 2 / 512)
    LIN = {1: C(1), 2: C(8)}                      # dipole bound / 3: H 3/3, H- 24/3
    HIGH = {1: C(Q("4.5")), 2: C(640)}            # m * fourth-moment bound / 5: H 22.5/5, H- 3200/5
    BMOM = {1: C(3), 2: C(50)}                    # m * second-moment bound: H 3, H- 2*25
    TAIL = {1: C(Q("3e-14")), 2: C(Q("0.000423"))}
    P10 = C(Q("0.00000046"))
    ZERO = C(0)

    dist = {}
    for i, j in combinations(range(M), 2):
        dx, dy = X[i][0] - X[j][0], X[i][1] - X[j][1]
        dist[i, j] = dist[j, i] = B.sqrt(C(dx * dx + dy * dy))
        assert B.less(D0, dist[i, j])
    assert all(px * px + py * py <= RMAX ** 2 for px, py in X)

    def pair_lower(d, n, m):
        """Pointwise lower bound of the full two-site Coulomb energy (CLOSE 9.1), populations n, m >= 1."""
        n, m = max(n, m), min(n, m)
        t = R / d
        L, U = 1 - t, 1 + t
        e = 1 - 2 * t * t
        assert B.gt0(e)

        def diag(a):
            return 1 + n * m / B.sqrt(2 * a * a - e) - (n + m) / a
        v = B.min(diag(L), diag(U))
        c = 2 - B.pow23(Q(2 * n * m, n + m))
        if B.gt0(c):
            a0 = B.sqrt(e / c)
            if not (B.less(a0, L) or B.less(U, a0)):
                v = B.min(v, diag(a0))
        else:
            assert B.lt0(c)

        def p(a):
            return n * m / (a + t) - n / a
        bstar = B.sqrt(1 + 2 * t * L - t * t)
        wv = 1 + B.min(p(L), p(U)) - m / bstar
        return B.min(v, wv) / d

    def jhigh(d):
        return 1 / (d * d * d * B.sqrt(1 - (R / d) * (R / d)))

    @lru_cache(None)
    def bond(i, j, n, m):
        """(constant counted once per unordered pair, load on the excited block of i)."""
        d = dist[i, j]
        v = pair_lower(d, n, m)
        if min(n, m) > 2:
            return v, ZERO
        if max(n, m) > 2:
            pop_ord, pop_sat = min(n, m), max(n, m)
            const = (pop_ord - 1) * (pop_sat / (d + R) - 1 / d)
            load = B.max(const - v, ZERO) if n <= 2 else ZERO
            return const, load
        const = C((n - 1) * (m - 1)) / d
        single = n * (m - 1) * R / (d * (d + R))
        if n == m:
            diag = B.max(single, (const - v) / 2)
        elif n == 1:
            diag = B.max(single, -v)
        else:
            diag = single
        k = C(Q("0.9")) * B.sqrt(BMOM[n] * BMOM[m]) / (d * d * d)
        dfield = 1 / ((d - R) * (d - R)) - 1 / (d * d)
        jj = jhigh(d - R) + jhigh(d)
        u = n * B.sqrt(LIN[m] * dfield * dfield + HIGH[m] * jj * jj)
        return const - k / 24, diag + 13 * k + u

    def g_star(r):
        return 2 / (r + R) - 1 / r

    NEAR_GAIN = B.min(g_star(D0 - R), g_star(C(2 * RMAX + R)))
    FAR_GAIN = B.min(g_star(D0 / 2), g_star(C(2 * DOUT + RMAX)))
    assert B.gt0(NEAR_GAIN) and B.gt0(FAR_GAIN)

    @lru_cache(None)
    def site(i, occ):
        n = occ[i]
        g = (A_LO - W - LAM_SHELL * (A_LO + KIN)) if n == 2 else C(Q(3, 8)) - W
        fx = fy = err = gsum = ZERO
        for j, m in enumerate(occ):
            if j == i:
                continue
            g = g - bond(i, j, n, m)[1]
            if m == 1:
                continue
            d = dist[i, j]
            d3 = d * d * d
            fx = fx + (m - 1) * (X[i][0] - X[j][0]) / d3
            fy = fy + (m - 1) * (X[i][1] - X[j][1]) / d3
            gsum = gsum + jhigh(d)
            if m > 2:
                err = err + m * (1 / ((d - R) * (d - R)) - 1 / (d * d))
                gsum = gsum + m * jhigh(d - R)
        fmag = B.sqrt(fx * fx + fy * fy) + err
        var = LIN[n] * fmag * fmag + HIGH[n] * gsum * gsum + n * W * W * TAIL[n]
        return g, B.sqrt(var)

    def two_by_two(g, b):
        gl, bu = B.lo_pt(g), B.hi_pt(b)          # the cost falls with g and rises with b
        return (B.sqrt(gl * gl + 4 * bu * bu) - gl) / 2

    NEUTRAL = {}
    for near in (0, 1):
        uu = A_IN if near else R
        l = Q(R, uu * (uu + R))
        NEUTRAL[near] = (C(l), C(Q(1, uu ** 4 - 100 * uu ** 2)))

    def cell(occ, k, t, near, variant="main"):
        h = sum(n >= 2 for n in occ)
        z = -h * A_HI
        for i, j in combinations(range(M), 2):
            z = z + bond(i, j, occ[i], occ[j])[0]
        if near:
            gain = max(h - 1, 0) * NEAR_GAIN - W - LAM_TOUCH * KIN
            z = z + B.min(gain, t * gain)
        elif k == 6:
            z = z + t * max(h - 1, 0) * FAR_GAIN
        for i, n in enumerate(occ):
            if n > 2:
                z = z - (((n - 1) * W + LAM_SHELL * KIN) if variant == "main" else n * W)
                continue
            z = z - W * TAIL[n]
            g, b = site(i, occ)
            if variant != "main" and n == 2:
                g = g - W + LAM_SHELL * (A_LO + KIN)
            if n == 1 and t:
                l, f10 = NEUTRAL[near]
                z = z - t * P10 * l
                g = g - t * l
                b = b + t * B.sqrt(f10 + P10 * l * l)
            if n == 2 and near:
                g = g - LAM_TOUCH * A_LO
            z = z - two_by_two(g, b)
        return z

    # empty-site (hole) bounds, CLOSE 6.1 with the midpoint argument of CLOSE 8
    H = None
    for i in range(M):
        sm = ZERO
        for j in range(M):
            if j != i:
                sm = sm + R / (dist[i, j] * (dist[i, j] - R))
        H = sm if H is None else B.max(H, sm)
    first = ZERO
    for pq in combinations(range(M), 2):
        first = first + B.min(pair_lower(dist[pq], 1, 1), ZERO)

    def screened(r, d):
        s = B.max(r, d - r)
        return R / (s * (s + R))
    B0 = None
    for i in range(M):
        for r in [C(A_IN)] + [dist[i, j] / 2 for j in range(M) if j != i]:
            val = 1 / r
            for j in range(M):
                if j != i:
                    val = val + screened(r, dist[i, j])
            B0 = val if B0 is None else B.max(B0, val)

    def hole_bound(k, l):
        price = B.max(A_HI + H + l / (D0 - R), B0 + (l - 1) / (D0 / 2 + R))
        return C(Q(l, 2)) + first - l * H - (k + l) * price - (M + k) * W

    rows = {}
    nonunique = 0
    for k in (4, 5, 6):
        for l in range(1, M + 1):
            v = hole_bound(k, l)
            rows[(k, l, "", "", "")] = B.fl(v, UNIT)
            nonunique += int(B.fl(v, UNIT) != B.fl_hi(v, UNIT))
        for pat in compositions(k, M + 1):
            occ = tuple(q + 1 for q in pat[:M])
            t = pat[-1]
            for near in range(2 if t else 1):
                v = cell(occ, k, t, near)
                rows[(k, 0, t, near, "".join(map(str, occ)))] = B.fl(v, UNIT)
                nonunique += int(B.fl(v, UNIT) != B.fl_hi(v, UNIT))
    counts = [sum(1 for kk in rows if kk[0] == k and kk[1] == 0) for k in (4, 5, 6)]
    trial_cost = PI2 * C(Q("0.0000115") / (8 * 121 * (1 - Q("0.0000115"))))

    def trial(mask):
        ids = [i for i in range(M) if (mask >> i) & 1]
        z = -len(ids) * A_LO + M * trial_cost
        for pq in combinations(ids, 2):
            z = z + 1 / dist[pq]
        return z
    up14, up16 = B.ce(trial(31), UNIT), B.ce(trial(508), UNIT)
    inside = B.ce(PI2 / (8 * DOUT * DOUT), UNIT)
    Kc = PI2 / 2 + 15 * PI2 * C((1 + Q("0.45") ** 2) / (8 * Q("0.15") ** 2))
    far = B.fl(C(Q(14) / Q("1.45") - 9 / (1 - Q(RMAX, DOUT))) - Kc / DOUT, UNIT)
    two = B.ce(C(Q(18) / (Q("0.30") * DOUT - RMAX)) + Kc / (DOUT * DOUT), UNIT)
    best = {k: min(v for kk, v in rows.items() if kk[0] == k) for k in (4, 5, 6)}
    arg = {k: min((v, kk[4]) for kk, v in rows.items() if kk[0] == k)[1] for k in (4, 5, 6)}
    ctrl = min(B.fl(cell(tuple(q + 1 for q in pat[:M]), 6, pat[-1], nr, "full"), UNIT)
               for pat in compositions(6, M + 1) for nr in range(2 if pat[-1] else 1))
    summ = dict(counts=counts, rows=len(rows), hole_rows=27, nonunique_floor_rows=nonunique,
                upper_14=up14, upper_16=up16, inner_cost=inside, outer_coefficient=far, two_cost=two,
                lower_13=best[4], lower_14=best[5], lower_15_inner_before_switch=best[6],
                prior=best[4] - up14, inner=best[6] - inside - up14, pair=best[5] - up16,
                outer_two=best[4] - up14 - two, min_13=arg[4], min_14=arg[5], min_15=arg[6],
                holes_min_15=min(v for kk, v in rows.items() if kk[0] == 6 and kk[1]) - inside - up14,
                saturated_min_15=min(v for kk, v in rows.items() if kk[0] == 6 and not kk[1] and max(kk[4]) > "2") - inside - up14,
                exterior_min_15=min(v for kk, v in rows.items() if kk[0] == 6 and not kk[1] and kk[2]) - inside - up14,
                near_min_15=min(v for kk, v in rows.items() if kk[0] == 6 and not kk[1] and kk[3] == 1) - inside - up14,
                inner_without_min_radius_lemma=ctrl - inside - up14,
                seconds=round(time.time() - t0, 1))
    log(f"  I9 [{B.name}]: {len(rows)} rows, inner {summ['inner']}, pair {summ['pair']} (1e-12 Ha), {summ['seconds']} s")
    return rows, summ


# =============================================================================
# 7. Int3 ledger (12 protons, N = 20)
# =============================================================================

def csqrt(n):
    return 0 if n == 0 else isqrt(n - 1) + 1


def int3_tables(B):
    """All interval-derived integer constants of the Int3 ledger, in nanohartree. From ROUTE.md 2 to 7."""
    C = B.c
    S = 10 ** 9
    PTS = INT3_POINTS
    M, R, TAU = 12, 46, 23
    d = [[None] * M for _ in range(M)]
    for i in range(M):
        assert sum(v * v for v in PTS[i]) <= 457 ** 2
        for j in range(M):
            if i != j:
                q = sum((a - b) ** 2 for a, b in zip(PTS[i], PTS[j]))
                assert q >= 146 ** 2
                d[i][j] = B.sqrt(C(q))
    pi = B.pi()
    PI2 = pi * pi
    fl = lambda x: B.fl(x, S)
    ce = lambda x: B.ce(x, S)
    ALO, AHI, IMS, BARRIER, NEAR_GAIN, FAR_GAIN, TRIAL = 27751016, 27751071, 2549000, 1214000, 946000, 37660, 15
    consts = dict(ALO=ALO, AHI=AHI, IMS=IMS, BARRIER=BARRIER, NEAR_GAIN=NEAR_GAIN, FAR_GAIN=FAR_GAIN, TRIAL=TRIAL)
    # the integer constants are safe roundings of the proved scalars
    assert Q(ALO, S) <= Q("0.0277510165") and Q(AHI, S) >= Q("0.027751071")
    assert B.less(PI2 / (8 * 22 * 22), C(Q(IMS, S)))
    assert Q(BARRIER, S) >= Q("0.001214") and Q(NEAR_GAIN, S) <= Q("0.000946") and Q(FAR_GAIN, S) <= Q("0.00003766")
    assert B.less(PI2 / (8 * 400) * C(Q("0.0000046") / (1 - Q("0.0000046"))), C(Q(TRIAL, S)))

    def four_corner(n, m, dd):
        t = R / dd
        best = None
        for p in (-1, 1):
            for q in (-1, 1):
                a, b = 1 + p * t, 1 + q * t
                v = fl((1 + n * m / B.sqrt(a * a + b * b - 1 + 2 * t * t) - n / a - m / b) / dd)
                best = v if best is None else min(best, v)
        return best

    def DK(dd):
        x = R / (dd - R)
        x = x * x
        return (1 / ((dd - R) * (dd - R)) - 1 / (dd * dd)) / (2 * R) * B.sqrt(C(Q(4, 3)) + x * (2 - x) / ((1 - x) * (1 - x)))

    def F(dd, rad=R):
        return 1 / (dd * dd * B.sqrt(1 - (rad / dd) * (rad / dd)))

    SEC = {1: 3, 2: 25}
    tab = {}
    for i in range(M):
        for j in range(M):
            if i == j:
                continue
            z = d[i][j]
            K = DK(z)
            Fz, Fzr = F(z), F(z - R)
            for n in range(1, 10):
                for l in range(1, 10):
                    V = four_corner(n, l, z)
                    c0 = c1 = c2 = c3 = 0
                    if n <= 2 and l <= 2:
                        p = C((n - 1) * (l - 1)) / z
                        c0 = fl(p)
                        b = B.sqrt(C(n * SEC[n]))
                        f = B.sqrt(C(l * SEC[l]))
                        if n == 1:
                            solo = ce((l - 1) * R / (z * (z + R)))
                            pair = max(0, -V)
                        elif l == 2:
                            solo = ce(2 * R / (z * (z + R)))
                            pair = cdiv(ce(p) - V, 2)
                        else:
                            solo = pair = 0
                        c1 = max(solo, pair) + ce(K * (b * f * C(Q(2 + TAU, 2)) + f * (n * R)))
                        c2 = ce(K * b * f / TAU)
                        c3 = ce(b / B.sqrt(C(3)) * (l - 1) * Fz)
                    elif min(n, l) <= 2:
                        mn, mx = min(n, l), max(n, l)
                        p = (mn - 1) * (mx / (z + R) - 1 / z)
                        c0 = fl(p)
                        if n <= 2:
                            c1 = max(0, ce(p) - V)
                            c3 = ce(B.sqrt(C(Q(n * SEC[n], 3))) * (Fz + l * Fzr))
                    else:
                        c0 = V
                    tab[i, j, n, l] = (c0, c1, c2, c3)
    beta = {}
    tt = C(Q("0.00000046"))
    for u in (24, 46):
        rr = C(Q(R, u * (u + R)))
        f10 = C(Q(1, u ** 4 - 100 * u ** 2))            # F_10(u)^2 = 1/(u^4 (1 - 100/u^2))
        beta[u] = (ce(rr), ce(rr * tt), ce(B.sqrt(f10 + tt * rr * rr)))
    wI = C(Q(IMS, S))
    site_im = {1: (ce(wI * C(Q("1e-16"))), ce(wI * B.sqrt(C(Q("1e-16"))))),
               2: (ce(wI * C(Q("0.00006"))), ce(wI * B.sqrt(C(2 * Q("0.00006")))))}
    touch = ce(C(Q("0.14") * Q("0.0277510165")))

    # hole rows (ROUTE 3.2): quarter-bohr bins on [24, 500], beyond 500 all distances are 500
    e = 0
    for i in range(M):
        ds = [d[i][j] for j in range(M) if j != i]
        for n in range(4 * 24, 4 * 500):
            lo = C(Q(n, 4))
            hi = C(Q(n + 1, 4))
            u = ce(1 / lo)
            for z in ds:
                alt = z - hi
                f = lo if B.less(alt, lo) else alt
                assert B.gt0(f)
                u += ce(R / (f * (f + R)))
            e = max(e, u)
    assert e > ce(C(Q(1, 500) + 11 * Q(R, 500 * 546)))
    row = max(sum(ce(R / (z * (z - R))) for z in dd if z is not None) for dd in d)
    empty = sum(min(0, four_corner(1, 1, d[i][j])) for i in range(M) for j in range(i))
    c119, c100 = ce(C(Q(1, 119))), ce(C(Q(1, 100)))
    holes = {}
    for k in (6, 7, 8):
        for h in range(1, 13):
            ext = e + (h - 1) * c119
            inter = row + h * c100 + AHI
            holes[k, h] = h * (S // 2) + empty - h * row - (k + h) * max(ext, inter) - (M + k) * IMS

    ups = {}
    for mask in (127, 4088):
        ids = [i for i in range(M) if (mask >> i) & 1]
        ups[mask] = -len(ids) * ALO + M * TRIAL + sum(ce(1 / d[i][j]) for i, j in combinations(ids, 2))
    D = 13000
    interior = ce(PI2 / (8 * D * D))
    coef = PI2 / 2 + 20 * PI2 * C((1 + Q("0.45") ** 2) / (8 * Q("0.15") ** 2))
    single = fl(C(Q(19) / Q("1.45") - 12 / (1 - Q(457, D))) - coef / D)
    multi_cost = ce(C(Q(24) / (Q("0.30") * D - 457)) + coef / (D * D))
    return dict(tab=tab, beta=beta, site_im=site_im, touch=touch, holes=holes, ups=ups, interior=interior,
                single=single, multi_cost=multi_cost, consts=consts, hole_envelope=e, hole_row=row, hole_empty=empty)


def int3_scan(tb):
    """Exact integer scan of all 270,062 occupation cases without an empty site."""
    M = 12
    tab, beta, site_im, touch = tb["tab"], tb["beta"], tb["site_im"], tb["touch"]
    c = tb["consts"]
    ALO, AHI, IMS, BARRIER, NEAR_GAIN, FAR_GAIN = c["ALO"], c["AHI"], c["IMS"], c["BARRIER"], c["NEAR_GAIN"], c["FAR_GAIN"]
    groups = {}
    total = 0
    pairs = list(combinations(range(M), 2))
    digest = hashlib.sha256()
    for n in range(9):
        for extra in combinations_with_replacement(range(M), n):
            v = [1] * M
            for q in extra:
                v[q] += 1
            h = sum(1 for q in v if q >= 2)
            base = -AHI * h
            for i, j in pairs:
                cc = tab[i, j, v[i], v[j]]
                base += cc[0] - cc[2]
            gaps, amps = [], []
            for i in range(M):
                ni = v[i]
                if ni >= 3:
                    base -= IMS * ni
                    continue
                g = (375000000 if ni == 1 else ALO) - ni * IMS
                rms = 0
                for j in range(M):
                    if j != i:
                        cc = tab[i, j, ni, v[j]]
                        g -= cc[1]
                        rms += cc[3]
                mean, sd = site_im[ni]
                base -= mean
                gaps.append((ni, g))
                amps.append(csqrt(rms * rms + sd * sd))
            nH = sum(1 for ni, _ in gaps if ni == 1)
            extras = n - h
            for k in range(max(n, 6), 9):
                t = k - n
                for near in range(2 if t else 1):
                    rb, mean, sigma = beta[24 if near else 46]
                    ans = base - nH * t * mean
                    if near:
                        u = max(0, h - 1) * NEAR_GAIN - IMS - BARRIER
                        ans += min(u, t * u)
                    elif k == 8:
                        ans += t * max(0, h - 1) * FAR_GAIN
                    for (ni, g), a in zip(gaps, amps):
                        if ni == 1:
                            g2 = g - t * rb
                            a2 = a + t * sigma
                        else:
                            g2 = g - (touch if near else 0)
                            a2 = a
                        ans -= cdiv(csqrt(g2 * g2 + 4 * a2 * a2) - g2, 2)
                    total += 1
                    digest.update(f"{k},{t},{near},{''.join(map(str, v))},{ans}\n".encode())
                    kk = (k, t, near, extras)
                    cur = groups.get(kk)
                    if cur is None:
                        groups[kk] = [ans, " ".join(map(str, v)), 1]
                    else:
                        cur[2] += 1
                        if ans < cur[0]:
                            cur[0] = ans
                            cur[1] = " ".join(map(str, v))
    return groups, total, digest.hexdigest()


def int3_summary(tb, groups, total):
    hl = tb["holes"]
    up19, up21 = tb["ups"][127], tb["ups"][4088]
    lo = {k: min([v for (kk, _), v in hl.items() if kk == k] + [g[0] for kk, g in groups.items() if kk[0] == k]) for k in (6, 7, 8)}
    sep = lo[6] - up19
    return dict(L18=lo[6], L19=lo[7], L20_inner=lo[8] - tb["interior"], U19=up19, U21=up21, charge_gap=sep,
                pair_gap=lo[7] - up21, inner_gap=lo[8] - tb["interior"] - up19, one_outer_coefficient=tb["single"],
                multi_outer_gap=sep - tb["multi_cost"], inner_switch_cost=tb["interior"], cases=total,
                group_rows=len(groups), hole_rows=len(hl), empty_min=min(hl.values()),
                worst_inner_pattern=min((g[0], g[1]) for kk, g in groups.items() if kk[0] == 8)[1])


# =============================================================================
# 8. Driver
# =============================================================================

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rows_digest(rows):
    h = hashlib.sha256()
    for kk in sorted(rows, key=lambda t: tuple(map(str, t))):
        h.update((",".join(map(str, kk)) + f",{rows[kk]}\n").encode())
    return h.hexdigest()


def kernel_audit(own, mp):
    """The two engines must give overlapping enclosures for every transcendental they both use."""
    items = []

    def both(name, f):
        a, b = f(own), f(mp)
        ok = own.lo_q(a) <= mp.hi_q(b) and mp.lo_q(b) <= own.hi_q(a)
        items.append(dict(name=name, overlap=bool(ok), own=[fmt(own.lo_q(a), 30), fmt(own.hi_q(a), 30, True)],
                          mpmath=[fmt(mp.lo_q(b), 30), fmt(mp.hi_q(b), 30, True)]))
    both("pi", lambda B: B.pi())
    for s in ("1.4", "0.79", "0.56875"):
        both(f"sin({s})", lambda B, s=s: B.sin(Q(s)))
    for n in (20, 38, 48):
        both(f"exp(-{n})", lambda B, n=n: B.exp_neg(n))
    for n in (2, 3, 48, 124, 6400):
        both(f"log({n})", lambda B, n=n: B.log_int(n))
    for q in (Q(2), Q(4, 3), Q(3)):
        both(f"({q})^(2/3)", lambda B, q=q: B.pow23(q))
    for n in (2, 3, 7033, 24, 1291):
        both(f"sqrt({n})", lambda B, n=n: B.sqrt(B.c(n)))
    # exact audit of the own square root and cube root against integer arithmetic
    x = FI.of(Q(7033)).sqrt()
    ok_sqrt = Q(x.lo, 1 << FI.P) ** 2 <= 7033 <= Q(x.hi, 1 << FI.P) ** 2
    y = own.pow23(Q(4, 3))
    ok_cbrt = Q(y.lo, 1 << FI.P) ** 3 <= Q(16, 9) <= Q(y.hi, 1 << FI.P) ** 3
    return dict(items=items, all_overlap=all(i["overlap"] for i in items), own_sqrt_exact_audit=bool(ok_sqrt),
                own_cbrt_exact_audit=bool(ok_cbrt))


def main(argv):
    t_start = time.time()
    witness = os.path.join(HERE, "..", "..", "gate1", "astra", "data", "trial.json")
    outdir = os.path.join(HERE, "out")
    if "--witness" in argv:
        witness = argv[argv.index("--witness") + 1]
    if "--out" in argv:
        outdir = argv[argv.index("--out") + 1]
    skip_ledgers = "--skip-ledgers" in argv
    os.makedirs(outdir, exist_ok=True)
    log = lambda *a: print(*a, flush=True)
    cert = dict(title="Gate 2 Stage 1 independent interval certificate (Fable)",
                script_sha256=sha256_file(os.path.abspath(__file__)),
                witness_path=os.path.relpath(witness, HERE), witness_sha256=sha256_file(witness),
                python=platform.python_version(), platform=platform.platform(),
                method=dict(quadrature="none", floating_point_decisions="none", astra_code_imported="none",
                            engines=["own integer fixed-point kernel with certified series", "mpmath.iv"]))

    own = OwnBackend(384)
    mp = MpBackend(256)
    cert["mpmath_version"] = mp.version
    cert["precision_bits"] = dict(own_fixed_point=own.bits, mpmath_iv=mp.bits)

    log("[0] kernel audit and toy self-tests")
    cert["kernel_audit"] = kernel_audit(own, mp)
    assert cert["kernel_audit"]["all_overlap"] and cert["kernel_audit"]["own_sqrt_exact_audit"] and cert["kernel_audit"]["own_cbrt_exact_audit"]
    cert["toy_selftest"] = toy_selftest(log)

    log("[1] G1 atom: exact rational integrals, no quadrature")
    with open(witness) as f:
        w = json.load(f)
    g = g1_exact(w, log=log)
    cert["g1_exact"] = dict(
        terms=g["terms"], blocks=g["blocks"], seconds=g["seconds"], stats=g["stats"], log_precision_bits=g["log_bits"],
        cancellation_bits=g["cancel_bits"], distinct_log_arguments=g["distinct_log_arguments"],
        mu=[fmt(g["mu"], 40), fmt(g["mu"], 40, True)],
        mu_exact_sha256=hashlib.sha256(f"{g['mu'].numerator}/{g['mu'].denominator}".encode()).hexdigest(),
        J=[fmt(g["J"][0], 40), fmt(g["J"][1], 40, True)],
        s2=[fmt(g["mom"]["s2"], 30), fmt(g["mom"]["s2"], 30, True)],
        s4=[fmt(g["mom"]["s4"], 30), fmt(g["mom"]["s4"], 30, True)],
        D2=[fmt(g["mom"]["D2"], 30), fmt(g["mom"]["D2"], 30, True)],
        tails={f"{lab}_{t}": [fmt(v[0], 30), fmt(v[1], 30, True)] for (lab, t), v in sorted(g["tails"].items())})

    log("[2] scalar lemma checks with both interval engines")
    checks = {}
    derived_out = {}
    for B in (own, mp):
        lst, der = scalar_checks(B, g)
        checks[B.name] = lst
        derived_out[B.name] = {k: [fmt(B.lo_q(v), 30), fmt(B.hi_q(v), 30, True)] for k, v in der.items()}
        bad = [c["id"] for c in lst if not c["ok"]]
        log(f"  {B.name}: {len(lst)} checks, {len(lst) - len(bad)} pass" + (f", FAIL: {bad}" if bad else ""))
    ids = [c["id"] for c in checks[own.name]]
    assert ids == [c["id"] for c in checks[mp.name]]
    merged = []
    for a, b in zip(checks[own.name], checks[mp.name]):
        item = dict(id=a["id"], claim=a["claim"], relation=a["relation"], ok=a["ok"] and b["ok"])
        if "lhs" in a:
            item.update(own_lhs=a["lhs"], own_rhs=a["rhs"], mpmath_lhs=b["lhs"], mpmath_rhs=b["rhs"])
        merged.append(item)
    cert["scalar_checks"] = merged
    cert["g1_derived"] = derived_out
    cert["scalar_checks_total"] = len(merged)
    cert["scalar_checks_passed"] = sum(1 for c in merged if c["ok"])
    ok_scalar = cert["scalar_checks_total"] == cert["scalar_checks_passed"]

    ok_i9 = ok_int3 = None
    if not skip_ledgers:
        log("[3] I9 ledger, both engines")
        rows_a, sum_a = i9_ledger(own, log)
        rows_b, sum_b = i9_ledger(mp, log)
        same = rows_a == rows_b
        diff = sum(1 for k in rows_a if rows_a[k] != rows_b.get(k))
        sa = {k: v for k, v in sum_a.items() if k != "seconds"}
        sb = {k: v for k, v in sum_b.items() if k != "seconds"}
        frozen = dict(prior=9901791494, inner=27147825, pair=46891293, outer_two=3966675471,
                      outer_coefficient=344360554309, upper_14=-102227570942, upper_16=-102293125307,
                      inner_cost=10196, two_cost=5935116023, counts=[935, 2717, 7007], rows=10686)
        ok_i9 = (same and sa == sb and sum_a["inner"] > 0 and sum_a["pair"] > 0 and sum_a["prior"] > 0
                 and sum_a["outer_two"] > 0 and sum_a["outer_coefficient"] > 0 and sum_a["rows"] == 10686
                 and sum_a["counts"] == [935, 2717, 7007])
        cert["i9"] = dict(unit="1e-12 Ha", summary=sa, engines_identical_rows=bool(same), rows_differing_between_engines=diff,
                          summaries_identical=sa == sb, rows_sha256=rows_digest(rows_a),
                          matches_frozen_gate1_5_values=all(sa[k] == v for k, v in frozen.items()),
                          seconds=dict(own=sum_a["seconds"], mpmath=sum_b["seconds"]),
                          mev={k: round(float(Q(sa[k] * 27211386245981, 10 ** 21)), 6) for k in ("prior", "inner", "pair", "outer_two")},
                          strict_inequalities=dict(lower13_gt_upper14=sa["prior"] > 0, inner15_gt_upper14=sa["inner"] > 0,
                                                   lower14_gt_upper16=sa["pair"] > 0, one_distant_coefficient_gt_0=sa["outer_coefficient"] > 0,
                                                   two_distant_gt_0=sa["outer_two"] > 0), ok=bool(ok_i9))
        with open(os.path.join(outdir, "i9_rows.csv"), "w") as f:
            f.write("k,holes,ext,near,numbers,lower_1e-12Ha\n")
            for kk in sorted(rows_a, key=lambda t: tuple(map(str, t))):
                f.write(",".join(map(str, kk)) + f",{rows_a[kk]}\n")

        log("[4] Int3 ledger, both engines")
        t0 = time.time()
        tb_a = int3_tables(own)
        t1 = time.time()
        tb_b = int3_tables(mp)
        t2 = time.time()
        same_tab = all(tb_a[k] == tb_b[k] for k in tb_a)
        tab_diff = sum(1 for k in tb_a["tab"] if tb_a["tab"][k] != tb_b["tab"][k])
        log(f"  Int3 tables: own {t1 - t0:.1f} s, mpmath {t2 - t1:.1f} s, identical: {same_tab}")
        groups, total, case_hash = int3_scan(tb_a)
        s3 = int3_summary(tb_a, groups, total)
        if not same_tab:
            groups_b, total_b, case_hash_b = int3_scan(tb_b)
            s3b = int3_summary(tb_b, groups_b, total_b)
        else:
            s3b, case_hash_b = s3, case_hash
        frozen3 = dict(L18=-123029484, L19=-131775072, L20_inner=-131637564, U19=-131728455, U21=-131866517,
                       one_outer_coefficient=564415097, multi_outer_gap=1720473, inner_gap=90891, pair_gap=91445,
                       cases=270062, group_rows=155, hole_rows=36)
        ok_int3 = (same_tab and s3 == s3b and s3["inner_gap"] > 0 and s3["pair_gap"] > 0 and s3["charge_gap"] > 0
                   and s3["multi_outer_gap"] > 0 and s3["one_outer_coefficient"] > 0 and total == 270062
                   and s3["group_rows"] == 155 and s3["hole_rows"] == 36)
        cert["int3"] = dict(unit="1e-9 Ha", summary=s3, engines_identical_tables=bool(same_tab),
                            table_entries=len(tb_a["tab"]), table_entries_differing_between_engines=tab_diff,
                            cases_sha256=case_hash, hole_rows={f"{k},{h}": v for (k, h), v in sorted(tb_a["holes"].items())},
                            matches_frozen_gate1_5_values=all(s3[k] == v for k, v in frozen3.items()),
                            mev={k: round(float(Q(s3[k] * 27211386245981, 10 ** 18)), 6) for k in ("charge_gap", "inner_gap", "pair_gap", "multi_outer_gap")},
                            strict_inequalities=dict(lower18_gt_upper19=s3["charge_gap"] > 0, inner20_gt_upper19=s3["inner_gap"] > 0,
                                                     lower19_gt_upper21=s3["pair_gap"] > 0, one_distant_coefficient_gt_0=s3["one_outer_coefficient"] > 0,
                                                     multi_distant_gt_0=s3["multi_outer_gap"] > 0),
                            seconds=round(time.time() - t0, 1), ok=bool(ok_int3))
        with open(os.path.join(outdir, "int3_groups.csv"), "w") as f:
            f.write("k,t,near,s,lower_nHa,arg_min,count\n")
            for kk in sorted(groups):
                f.write(",".join(map(str, kk)) + "," + ",".join(map(str, groups[kk])) + "\n")
        log(f"  Int3: {total} cases, inner {s3['inner_gap']}, pair {s3['pair_gap']} nHa")

    cert["mpmath_constants_audited"] = mp.audited
    cert["runtime_seconds"] = round(time.time() - t_start, 1)
    verdict = ok_scalar and (skip_ledgers or (ok_i9 and ok_int3))
    cert["ledgers_run"] = not skip_ledgers
    cert["PASS"] = bool(verdict)
    name = "independent_certificate.json" if not skip_ledgers else "independent_certificate_g1_only.json"
    with open(os.path.join(outdir, name), "w") as f:
        json.dump(cert, f, indent=1)
    log(f"RESULT: {'PASS' if verdict else 'FAIL'}  ({cert['scalar_checks_passed']}/{cert['scalar_checks_total']} scalar checks"
        + ("" if skip_ledgers else f", I9 {'ok' if ok_i9 else 'FAIL'}, Int3 {'ok' if ok_int3 else 'FAIL'}") + f")  {cert['runtime_seconds']} s")
    log(f"certificate: {os.path.join(outdir, name)}")
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
