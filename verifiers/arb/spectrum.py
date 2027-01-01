"""Form estimate for the full spatial H- operator, Appendix A of the paper.

The two positive operators on the radial derivative space are controlled by
a Hilbert-Schmidt norm and a trace. All integrands on each bin are enclosed
on the WHOLE bin. The complement of the square has analytic error bounds.
Both the prefix calculation and the direct rectangle calculation must pass.
"""
from flint import arb, ctx

if not __debug__:
    raise RuntimeError("Run with assertions enabled, including for direct spectral checks")


def mean_distance(r):
    return r + 1/r - (arb(1)/2 + 1/r) * (-2*r).exp()


def primitive(r):
    return 4 - 2*(r+2)*(-r).exp()


def hull(ball):
    """Exact dyadic endpoints of the Arb ball, without decimal conversion."""
    assert ball.is_finite()
    mid, rad = ball.mid().fmpq(), ball.rad().fmpq()
    return mid - rad, mid + rad


def check_trace_bin(s, f, b, prefix, terms, contribution):
    """Certify the upper side of the factored trace contribution (Appendix A.4).

    At offset theta in [0,1] the four columns lie in prefix + theta*terms.
    Both b = width*B(s) and terms already include their bin widths. Replacing
    each positive factor by the endpoint adverse for the signed bracket gives
    an affine lower bound. We must choose a single endpoint of b for the bin.
    This exact-rational test follows the independent referee's sign audit.
    """
    s_lo, s_hi = hull(s)
    f_lo, f_hi = hull(f)
    b_lo, b_hi = hull(b)
    assert s_lo > 0 and f_lo >= 0 and b_lo >= 0

    def minorant(columns):
        v, t, o, q = map(hull, columns)
        assert min(v[0], t[0], o[0], q[0]) >= 0
        return (s_lo*v[0] + t[0]/(3*s_hi)
                - f_hi*(s_hi*o[1] + q[1]/(3*s_lo))/5)

    left = minorant(prefix)
    right = left + minorant(terms)
    assert (left >= 0 and right >= 0) or (left <= 0 and right <= 0), (s, left, right)
    # P has a negative factor. Average the affine lower bound exactly.
    adverse = b_lo if left >= 0 and right >= 0 else b_hi
    bound = -4*adverse*(left + right)/2
    assert bound <= hull(contribution)[1], (s, bound, contribution)


def direct_kernel_check(delta, limit, square_tail, trace_tail):
    """Second enclosure using the original kernels, no prefix expansion."""
    per_octave = 64
    data = []
    for octave in range(-16, 12):
        width = arb(2)**octave / per_octave
        for index in range(per_octave, 2*per_octave):
            a, b = index*width, (index+1)*width
            r = a.union(b)
            f = primitive(a).union(primitive(b))
            # Integrate the positive measures first. D is increasing.
            w = (1+a**(-2)).log() - (1+b**(-2)).log()
            mass = 2*((a+1)*(-a).exp() - (b+1)*(-b).exp())
            weighted = mass / mean_distance(a).union(mean_distance(b))
            assert w > 0 and weighted > 0
            data.append((r, f, w, weighted))
    assert len(data) == 1792
    assert data[0][0].contains(delta) and data[-1][0].contains(limit)
    square_bound, trace = arb(0), arb(0)
    for i, (s, fs, ws, bs) in enumerate(data):
        for j in range(i+1):
            r, fr, wr, br = data[j]
            # On a diagonal bin, restrict to r <= s. Each symmetric
            # product measure gives the two triangles equal mass.
            multiplicity = 1 if i == j else 2
            kernel = r - fr*fs/5
            distance = s + r*r/(3*s)
            square_bound += multiplicity*ws*wr*kernel.abs_upper()**2
            trace -= 2*multiplicity*bs*br*distance*kernel
    norm = (square_bound.upper()+square_tail).sqrt()
    exchange = trace.upper()+trace_tail
    assert norm < arb(".745") and exchange < arb(".178")
    assert norm+exchange < arb(".923") < 1
    return {
        "bins": len(data), "bins_per_octave": per_octave,
        "ordered_bin_pairs": len(data)*(len(data)+1)//2,
        "hs_upper_bound": norm.str(25), "exchange_upper_bound": exchange.str(25),
        "sum_upper_bound": (norm+exchange).str(25),
    }


def radial_bounds():
    ctx.prec = 192
    per_octave = 512
    first, stop = -16, 12
    delta, limit = arb(2)**first, arb(2)**stop
    prefix = [arb(0)] * 7
    square, trace = arb(0), arb(0)
    bins = sign_checks = 0
    for octave in range(first, stop):
        width = arb(2)**octave / per_octave
        for index in range(per_octave, 2*per_octave):
            left, right = index*width, (index+1)*width
            r = left.union(right)
            # Both functions are increasing. The endpoint hull avoids
            # dependency loss in D(r) at small r.
            f = primitive(left).union(primitive(right))
            d = mean_distance(left).union(mean_distance(right))
            assert d > 0 and r > 0
            w = 2*width / (r*(1+r*r))
            b = 2*width*r*(-r).exp() / d
            terms = (w*r*r, w*r*f, w*f*f, b*r, b*r**3, b*f, b*r*r*f)
            # Average prefix + theta*terms over this outer bin. For the square,
            # the exact inner integral is nonnegative. For the signed trace
            # the following per-bin check justifies factoring the outer weight.
            x, y, z, v, t, o, q = [a+c/2 for a, c in zip(prefix, terms)]
            square += 2*w*(x - 2*f*y/5 + f*f*z/25)
            contribution = -4*b*(r*v + t/(3*r) - f*(r*o + q/(3*r))/5)
            check_trace_bin(r, f, b, prefix[3:], terms[3:], contribution)
            sign_checks += 1
            # Only the upper endpoint is a bound for P. Addition encloses
            # the sum of the upper endpoints. Never use the lower side.
            trace += contribution
            prefix = [a+c for a, c in zip(prefix, terms)]
            bins += 1
    assert bins == sign_checks == 14336
    square_tail = 4*arb.pi()*(delta + 1/limit)
    trace_tail = 80*(delta*(1+delta)**2 + (-limit).exp()*(limit**2 + 4*limit + 5))
    norm = (square.upper() + square_tail).sqrt()
    exchange = trace.upper() + trace_tail
    assert 0 < square < arb(".559854") and square_tail < arb(".003260")
    assert trace.upper() < arb(".150150") and trace_tail < arb(".001221")
    assert 0 < norm < arb(".750409") and 0 < exchange < arb(".151371")
    assert norm + exchange < arb(".903") < 1
    return {
        "precision_bits": ctx.prec, "bins": bins, "bins_per_octave": per_octave,
        "dyadic_exponents": [first, stop],
        "hs_squared_on_square": [square.lower().str(25), square.upper().str(25)],
        "trace_on_square_upper": trace.upper().str(25),
        "trace_sign_checks": sign_checks,
        "hs_squared_tail_bound": square_tail.str(25),
        "trace_tail_bound": trace_tail.str(25),
        "hs_upper_bound": norm.str(25), "exchange_upper_bound": exchange.str(25),
        "sum_upper_bound": (norm+exchange).str(25),
        "direct_kernels": direct_kernel_check(delta, limit, square_tail, trace_tail),
    }
