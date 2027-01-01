#!/usr/bin/env python3
"""Gate 2 Stage 2 referee (Fable). Clean-room interval checker for Appendix A
of gate2/astra/PROOF.md (the two-electron bound-state count).

Rules kept by this file
-----------------------
* No Astra code is imported or copied. No python-flint. Enclosures come from
  mpmath.iv only. Every pass/fail decision is an exact rational comparison of
  interval endpoints (fractions.Fraction). No float decides anything.
* The formulas below were re-derived by the referee from the definitions in
  Appendix A (see REFEREE_REPORT.md, Section 2).

Objects
-------
  D(r) = r + 1/r - (1/2 + 1/r) exp(-2r)        mean distance to the 1s density
  F(r) = 4 - 2 (r + 2) exp(-r)                 primitive of L(t) = 2(1+t)exp(-t)
  w(r) = 2 / (r (1 + r^2))                     majorant of W = 2/r - 2/D
  B(r) = 2 r exp(-r) / D(r)
  G(r,s)  = min(r,s) - F(r) F(s) / 5           Gram kernel of e_r in L-perp
  K0(r,s) = r_> + r_<^2 / (3 r_>)              angular mean of |x - y|
  I = iint w(r) w(s) G(r,s)^2 dr ds            (A3): int W|u|^2 <= sqrt(I) |u'|^2
  P = -2 iint B(r) B(s) K0(r,s) G(r,s) dr ds   (A4): 2|J_0[u]|  <= P |u'|^2
Claim to check:  sqrt(I) + P < 1.

Two independent rigorous methods on the square [delta, Lstar]^2
----------------------------------------------------------------
Method S (separable, linear time). For r < s both kernels are finite sums of
products a(r) b(s). So for two DIFFERENT bins j < i the double integral is an
exact sum of products of one-dimensional bin integrals. Each one-dimensional
integral is enclosed as (exact mass of a positive measure) x (range of a
function on the bin). Only the diagonal triangles use a two-dimensional range
bound, and each triangle is enclosed by ONE interval product
(triangle mass) x (kernel range on the triangle). No factoring of a rectangle
part with a triangle part occurs, so no sub-distributivity question arises.

Method D (direct, quadratic time). For every ordered bin pair j <= i the
ORIGINAL kernel is enclosed on the whole pair of bins and multiplied by the
exact masses of the two positive measures.

Exact masses used (closed forms, enclosed by mpmath.iv):
  int_a^b w dr           = log(1 + a^-2) - log(1 + b^-2)
  int_a^b w r^2 dr       = log(1 + b^2)  - log(1 + a^2)
  int_a^b 2 r exp(-r) dr = 2 [(a+1) exp(-a) - (b+1) exp(-b)]

Monotonicity used (proved in the report, and re-checked here at every node):
  F' = L > 0, and 0 <= F(b) - F(a) <= 2 (b - a)
  D' >= 0 (because dK0/dr >= 0), and 0 <= D(b) - D(a) <= b - a

Tails outside the square (re-derived):
  |G| <= sqrt(r s),  int_0^inf r w dr = pi
      => I_out <= 4 pi (delta + 1/Lstar)
  B <= 2 exp(-r), K0 <= (1+r)(1+s), |G| <= (1+r)(1+s),
  int_0^inf (1+r)^2 exp(-r) dr = 5
      => |P_out| <= 80 [ delta (1+delta)^2 + exp(-Lstar)(Lstar^2 + 4 Lstar + 5) ]
"""
import argparse
import json
import sys
import time
from fractions import Fraction
from multiprocessing import Pool

from mpmath import iv
from mpmath.libmp import mpf_le

PREC = 256


# ----------------------------------------------------------------------------
# exact endpoint access
# ----------------------------------------------------------------------------
def _frac(raw):
    sign, man, exp, _ = raw
    if man == 0 and exp != 0:
        raise ArithmeticError("non-finite interval endpoint")
    v = Fraction(int(man)) * (Fraction(2) ** int(exp))
    return -v if sign else v


def lo(x):
    return _frac(x._mpi_[0])


def hi(x):
    return _frac(x._mpi_[1])


def hull(x, y):
    xa, xb = x._mpi_
    ya, yb = y._mpi_
    a = xa if mpf_le(xa, ya) else ya
    b = xb if mpf_le(yb, xb) else yb
    return iv.make_mpf((a, b))


def from_fracs(a, b):
    """Interval with outward rounded endpoints enclosing [a, b] (Fractions)."""
    x = iv.mpf(a.numerator) / iv.mpf(a.denominator)
    y = iv.mpf(b.numerator) / iv.mpf(b.denominator)
    return hull(x, y)


def dec(q, digits, up):
    """Decimal string of a Fraction, rounded toward -inf (up=False) or +inf."""
    scale = 10 ** digits
    n = q * scale
    k = n.numerator // n.denominator
    if up and k != n:
        k += 1
    sign = "-" if k < 0 else ""
    k = abs(k)
    return f"{sign}{k // scale}.{k % scale:0{digits}d}"


def show(x, digits=18):
    return [dec(lo(x), digits, False), dec(hi(x), digits, True)]


# ----------------------------------------------------------------------------
# the four elementary functions at an exact dyadic node
# ----------------------------------------------------------------------------
def D_of(t):
    return t + 1 / t - (iv.mpf(1) / 2 + 1 / t) * iv.exp(-2 * t)


def F_of(t):
    return 4 - 2 * (t + 2) * iv.exp(-t)


def nodes(per, first, stop):
    """Exact dyadic nodes of the grid: per bins on each [2^k, 2^(k+1)]."""
    assert per & (per - 1) == 0, "bins per octave must be a power of two"
    shift = per.bit_length() - 1
    out = []
    for octave in range(first, stop):
        e = octave - shift
        for index in range(per, 2 * per):
            q = Fraction(index) * Fraction(2) ** e
            out.append(q)
    out.append(Fraction(2) ** stop)
    return out


def node_data(per, first, stop):
    iv.prec = PREC
    qs = nodes(per, first, stop)
    data = []
    for q in qs:
        t = iv.mpf(q.numerator) / iv.mpf(q.denominator)
        assert lo(t) == hi(t) == q, "node is not an exact binary number"
        e = iv.exp(-t)
        data.append({
            "q": q, "t": t,
            "D": D_of(t), "F": F_of(t),
            "E": (t + 1) * e,                       # -primitive of r exp(-r)
            "L1": iv.log(1 + 1 / (t * t)),          # -primitive of w
            "L2": iv.log(1 + t * t),                # primitive of w r^2
        })
    # monotonicity and Lipschitz sanity at every node (rigorous, exact compare)
    for u, v in zip(data, data[1:]):
        h = v["q"] - u["q"]
        dF, dD = v["F"] - u["F"], v["D"] - u["D"]
        # F(b) - F(a) is below the working resolution for large r (F -> 4),
        # so the lower test allows the rounding width. D is always resolved.
        tiny = Fraction(1, 10 ** 40)
        assert lo(dF) > -tiny and hi(dF) > 0 and hi(dF) <= 2 * h + tiny, "F node check"
        assert lo(dD) > 0 and hi(dD) <= h + tiny, "D node check"
        assert lo(u["D"]) >= u["q"], "D >= r fails"
        assert hi(u["D"]) <= u["q"] + 1 / u["q"] + Fraction(1, 10 ** 40), "D <= r + 1/r fails"
        assert lo(u["F"]) > 0 and hi(u["F"]) <= 4 + tiny
    return data


def bins_from_nodes(data):
    out = []
    for u, v in zip(data, data[1:]):
        a, b = u["t"], v["t"]
        rr = iv.make_mpf((a._mpi_[0], b._mpi_[1]))            # [a, b]
        ff = iv.make_mpf((u["F"]._mpi_[0], v["F"]._mpi_[1]))  # F increasing
        dd = iv.make_mpf((u["D"]._mpi_[0], v["D"]._mpi_[1]))  # D increasing
        mw = u["L1"] - v["L1"]                                # int w
        mx = v["L2"] - u["L2"]                                # int w r^2
        mA = 2 * (u["E"] - v["E"])                            # int 2 r exp(-r)
        assert lo(mw) > 0 and lo(mx) > 0 and lo(mA) > 0
        out.append({"a": a, "b": b, "rr": rr, "ff": ff, "dd": dd,
                    "mw": mw, "mx": mx, "mA": mA, "beta": mA / dd})
    return out


# ----------------------------------------------------------------------------
# Method S
# ----------------------------------------------------------------------------
def method_s(per, first, stop):
    bins = bins_from_nodes(node_data(per, first, stop))
    zero = iv.mpf(0)
    # prefixes of inner one-dimensional integrals
    pX = pY = pZ = zero            # w r^2, w r F, w F^2
    pV = pT = pO = pQ = zero       # B r, B r^3, B F, B r^2 F
    I_off = I_tri = zero
    P_off = P_tri = zero
    for c in bins:
        rr, ff, dd, mw, mx, mA = c["rr"], c["ff"], c["dd"], c["mw"], c["mx"], c["mA"]
        inv_d = 1 / dd
        # one-dimensional integrals over this bin, each (mass) x (range)
        X = mx                                   # exact
        Y = mw * (rr * ff)                       # int w r F
        Z = mw * (ff * ff)                       # int w F^2   (F > 0)
        PHI = mw * ff                            # int w F
        V = mA * (rr * inv_d)                    # int B r
        T = mA * (rr ** 3 * inv_d)               # int B r^3
        O = mA * (ff * inv_d)                    # int B F
        Q = mA * (rr * rr * ff * inv_d)          # int B r^2 F
        S2 = mA * (inv_d / rr)                   # int B / s
        S3 = mA * (rr * ff * inv_d)              # int B s F
        S4 = mA * (ff * inv_d / rr)              # int B F / s
        # off-diagonal: exact identity with earlier bins (r in earlier bin < s)
        I_off += pX * mw - 2 * pY * PHI / 5 + pZ * Z / 25
        P_off += pV * V + pT * S2 / 3 - pO * S3 / 5 - pQ * S4 / 15
        # diagonal triangle r <= s inside this bin: one interval product each
        G = rr - ff * ff / 5                     # encloses r - F(r)F(s)/5
        K0 = rr + rr * rr / (3 * rr)             # encloses s + r^2/(3s)
        I_tri += (mw * mw / 2) * G ** 2
        P_tri += (c["beta"] * c["beta"] / 2) * (K0 * G)
        pX, pY, pZ = pX + X, pY + Y, pZ + Z
        pV, pT, pO, pQ = pV + V, pT + T, pO + O, pQ + Q
    I_sq = 2 * (I_off + I_tri)
    P_sq = -4 * (P_off + P_tri)
    return {"bins": len(bins), "per_octave": per, "I_sq": I_sq, "P_sq": P_sq
            }


# ----------------------------------------------------------------------------
# Method D
# ----------------------------------------------------------------------------
_D_BINS = None


def _d_init(per, first, stop):
    global _D_BINS
    _D_BINS = bins_from_nodes(node_data(per, first, stop))


def _d_rows(chunk):
    bins = _D_BINS
    sq = iv.mpf(0)
    tr = iv.mpf(0)
    for i in chunk:
        ci = bins[i]
        si, fi, wi, bi = ci["rr"], ci["ff"], ci["mw"], ci["beta"]
        inv3s = 1 / (3 * si)
        row_sq = iv.mpf(0)
        row_tr = iv.mpf(0)
        for j in range(i):
            cj = bins[j]
            rj = cj["rr"]
            G = rj - cj["ff"] * fi / 5
            K0 = si + rj * rj * inv3s
            row_sq += cj["mw"] * G ** 2
            row_tr += cj["beta"] * (K0 * G)
        # off-diagonal rectangles count twice (symmetry of both kernels)
        sq += 2 * wi * row_sq
        tr += 2 * bi * row_tr
        # diagonal square = two equal-mass triangles, use the bounds for r <= s
        G = si - fi * fi / 5
        K0 = si + si * si * inv3s
        sq += wi * wi * G ** 2
        tr += bi * bi * (K0 * G)
    tr = -2 * tr
    return lo(sq), hi(sq), lo(tr), hi(tr)


def method_d(per, first, stop, procs):
    n = per * (stop - first)
    # interleave rows so every worker gets a similar amount of work
    chunks = [list(range(k, n, procs * 4)) for k in range(procs * 4)]
    with Pool(procs, initializer=_d_init, initargs=(per, first, stop)) as pool:
        parts = pool.map(_d_rows, chunks)
    slo = sum(p[0] for p in parts)
    shi = sum(p[1] for p in parts)
    tlo = sum(p[2] for p in parts)
    thi = sum(p[3] for p in parts)
    return {"bins": n, "per_octave": per, "pairs": n * (n + 1) // 2,
            "I_sq": (slo, shi), "P_sq": (tlo, thi)}


# ----------------------------------------------------------------------------
# tails and the final test
# ----------------------------------------------------------------------------
def tails(first, stop):
    iv.prec = PREC
    delta = iv.mpf(1) / iv.mpf(2 ** (-first))
    limit = iv.mpf(2 ** stop)
    square_tail = 4 * iv.pi * (delta + 1 / limit)
    trace_tail = 80 * (delta * (1 + delta) ** 2
                       + iv.exp(-limit) * (limit ** 2 + 4 * limit + 5))
    return square_tail, trace_tail


def final(I_hi, P_hi, square_tail, trace_tail):
    """I_hi, P_hi are exact Fractions (upper bounds on the square)."""
    total_I = from_fracs(I_hi, I_hi) + square_tail
    assert lo(total_I) >= 0
    norm = iv.sqrt(total_I)
    exchange = from_fracs(P_hi, P_hi) + trace_tail
    return norm, exchange, norm + exchange


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=-16)
    ap.add_argument("--stop", type=int, default=12)
    ap.add_argument("--per-s", type=int, nargs="+", default=[512, 4096])
    ap.add_argument("--per-d", type=int, default=64)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--skip-d", action="store_true")
    ap.add_argument("--wide", action="store_true",
                    help="also run Method S on the wider window 2^-24 .. 2^14")
    ap.add_argument("--out", default="out/appendix_a_check.json")
    args = ap.parse_args()
    iv.prec = PREC
    t0 = time.time()
    report = {"title": "Referee clean-room check of Appendix A (Fable, mpmath.iv)",
              "precision_bits": PREC, "window_exponents": [args.first, args.stop],
              "python": sys.version.split()[0]}
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "pass": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + "  " + str(detail), flush=True)

    sq_tail, tr_tail = tails(args.first, args.stop)
    report["square_tail"] = show(sq_tail, 24)
    report["trace_tail"] = show(tr_tail, 24)
    check("square_tail < 0.003260", hi(sq_tail) < Fraction(3260, 10 ** 6), show(sq_tail, 12))
    check("trace_tail < 0.001221", hi(tr_tail) < Fraction(1221, 10 ** 6), show(tr_tail, 12))

    best = None
    report["method_S"] = []
    for per in args.per_s:
        t = time.time()
        r = method_s(per, args.first, args.stop)
        norm, exch, total = final(hi(r["I_sq"]), hi(r["P_sq"]), sq_tail, tr_tail)
        entry = {"per_octave": per, "bins": r["bins"],
                 "I_sq": show(r["I_sq"]), "P_sq": show(r["P_sq"]),
                 "norm_upper": dec(hi(norm), 18, True),
                 "exchange_upper": dec(hi(exch), 18, True),
                 "sum_upper": dec(hi(total), 18, True),
                 "seconds": round(time.time() - t, 1)}
        report["method_S"].append(entry)
        print("Method S", json.dumps(entry), flush=True)
        check(f"S[{per}] I_sq lower > 0 and P_sq lower > 0",
              lo(r["I_sq"]) > 0 and lo(r["P_sq"]) > 0, "")
        check(f"S[{per}] norm + exchange < 1", hi(total) < 1, entry["sum_upper"])
        if best is None or hi(total) < best[0]:
            best = (hi(total), r, norm, exch, per)

    _, r, norm, exch, per = best
    report["best_S_per_octave"] = per
    # Astra's table, checked against the tightest Method S run
    check("I on the square < 0.559854", hi(r["I_sq"]) < Fraction(559854, 10 ** 6), show(r["I_sq"], 9))
    check("P on the square < 0.150150", hi(r["P_sq"]) < Fraction(150150, 10 ** 6), show(r["P_sq"], 9))
    check("sqrt(I) incl. tails < 0.750409", hi(norm) < Fraction(750409, 10 ** 6), dec(hi(norm), 9, True))
    check("P incl. tails < 0.151371", hi(exch) < Fraction(151371, 10 ** 6), dec(hi(exch), 9, True))
    check("sqrt(I) + P < 0.903", hi(norm + exch) < Fraction(903, 1000), dec(hi(norm + exch), 9, True))

    if not args.skip_d:
        t = time.time()
        d = method_d(args.per_d, args.first, args.stop, args.procs)
        dn, de, dt = final(d["I_sq"][1], d["P_sq"][1], sq_tail, tr_tail)
        entry = {"per_octave": d["per_octave"], "bins": d["bins"], "pairs": d["pairs"],
                 "I_sq": [dec(d["I_sq"][0], 18, False), dec(d["I_sq"][1], 18, True)],
                 "P_sq": [dec(d["P_sq"][0], 18, False), dec(d["P_sq"][1], 18, True)],
                 "norm_upper": dec(hi(dn), 18, True),
                 "exchange_upper": dec(hi(de), 18, True),
                 "sum_upper": dec(hi(dt), 18, True),
                 "seconds": round(time.time() - t, 1)}
        report["method_D"] = entry
        print("Method D", json.dumps(entry), flush=True)
        check("D norm + exchange < 1", hi(dt) < 1, entry["sum_upper"])
        check("D norm < 0.745", hi(dn) < Fraction(745, 1000), entry["norm_upper"])
        check("D exchange < 0.178", hi(de) < Fraction(178, 1000), entry["exchange_upper"])
        check("D sum < 0.923", hi(dt) < Fraction(923, 1000), entry["sum_upper"])
        # the two methods enclose the same two numbers: the enclosures must meet
        check("S and D enclosures of I_sq intersect",
              max(lo(r["I_sq"]), d["I_sq"][0]) <= min(hi(r["I_sq"]), d["I_sq"][1]), "")
        check("S and D enclosures of P_sq intersect",
              max(lo(r["P_sq"]), d["P_sq"][0]) <= min(hi(r["P_sq"]), d["P_sq"][1]), "")

    if args.wide:
        t = time.time()
        f2, s2, per2 = -24, 14, 1024
        st2, tt2 = tails(f2, s2)
        r2 = method_s(per2, f2, s2)
        n2, e2, tot2 = final(hi(r2["I_sq"]), hi(r2["P_sq"]), st2, tt2)
        entry = {"window_exponents": [f2, s2], "per_octave": per2, "bins": r2["bins"],
                 "I_sq": show(r2["I_sq"]), "P_sq": show(r2["P_sq"]),
                 "square_tail": show(st2, 18), "trace_tail": show(tt2, 18),
                 "I_total": [dec(lo(r2["I_sq"]), 12, False), dec(hi(r2["I_sq"]) + hi(st2), 12, True)],
                 "P_total": [dec(lo(r2["P_sq"]) - hi(tt2), 12, False), dec(hi(r2["P_sq"]) + hi(tt2), 12, True)],
                 "norm_upper": dec(hi(n2), 18, True), "exchange_upper": dec(hi(e2), 18, True),
                 "sum_upper": dec(hi(tot2), 18, True), "seconds": round(time.time() - t, 1)}
        report["method_S_wide_window"] = entry
        print("Method S wide", json.dumps(entry), flush=True)
        check("wide window: norm + exchange < 1", hi(tot2) < 1, entry["sum_upper"])

    report["checks"] = checks
    report["checks_total"] = len(checks)
    report["checks_passed"] = sum(c["pass"] for c in checks)
    report["PASS"] = all(c["pass"] for c in checks)
    report["runtime_seconds"] = round(time.time() - t0, 1)
    with open(args.out, "w", encoding="ascii") as fh:
        json.dump(report, fh, indent=1)
        fh.write("\n")
    print(f"{report['checks_passed']}/{report['checks_total']} checks passed. "
          f"PASS = {report['PASS']}. {report['runtime_seconds']} s", flush=True)
    return 0 if report["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
