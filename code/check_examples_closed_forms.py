"""Exact check of the numbers of the four examples of
"When Punishments Need Memory in Controlled Stochastic Games" (Section 6, "Examples").

Standard library only; exact arithmetic with fractions.Fraction; no file access, no network.
Method differs from the other programs of this folder: the closed forms of the text are checked
as fixed points of the tester's one-step optimality equations against stationary opposing rows,
and polynomial identities are checked at enough points (degree at most 2, eight points).

Every check is an assert; the program prints what it checked and ends with an ALL PASSED line.
"""
from fractions import Fraction as F
from itertools import product

n_checks = 0


def ok(c, m):
    global n_checks
    assert c, m
    n_checks += 1


# ---------------- G1 -------------------------------------------------------------------
# one-step optimality operator of the tester against stationary rows (p at A, q at B);
# Never pays 0. The closed forms of the text are checked below as fixed points of it.
def g1_ops(p, q, V):
    A, B = V
    stopA = (1 - p) * F(-1, 2)
    fastA = (1 - p) * B
    slowA = (1 - p) * (F(1, 2) * A + F(1, 2) * B)
    stopB = (1 - q) * (-1) + q * 1
    contB = q * (-1) + (1 - q) * B
    return (stopA, fastA, slowA), (stopB, contB)


def g1_value(p, q):
    # closed form of the text, checked as a fixed point of the one-step optimality equations
    if q > 0:
        vB = -1 + 2 * q
    else:
        vB = F(0)  # continue forever (Never 0) beats stopping (-1)
    a_opts = [(1 - p) * F(-1, 2), (1 - p) * vB]
    # Slow repeated: x = (1-p)/2 x + (1-p)/2 vB  -> x = (1-p)vB/2 / (1-(1-p)/2)
    if p < 1:
        slow_fix = ((1 - p) * vB / 2) / (1 - (1 - p) / 2)
        a_opts.append(slow_fix)
    vA = max(a_opts)
    (sa, fa, sl), (sb, cb) = g1_ops(p, q, (vA, vB))
    ok(vA == max(sa, fa, sl) and vB == max(sb, cb), "G1 Bellman fixed point")
    return vA, vB


for k in range(1, 101):
    q = F(k, 100)
    ok(g1_value(F(0), q)[1] == -1 + 2 * q, "G1 -1+2q")
vA, vB = g1_value(F(0), F(1, 8))
ok((vA, vB) == (F(-1, 2), F(-3, 4)), "G1 (-1/2,-3/4)")
(sa, fa, sl), (sb, cb) = g1_ops(F(0), F(1, 8), (vA, vB))
ok((sa, fa, sl) == (F(-1, 2), F(-3, 4), F(-5, 8)), "G1 comparisons at A")
ok(sb == F(-3, 4) and cb == F(-25, 32), "G1 comparisons at B, -25/32")
# slack and leakage at A against w = (-1/2, -1), row p = 0
w = (F(-1, 2), F(-1))
(sa, fa, sl), (sb, cb) = g1_ops(F(0), F(0), w)
ok(sa == w[0], "Stop tight")
dFast, dSlow = w[0] - fa, w[0] - sl
ok((dFast, dSlow) == (F(1, 2), F(1, 4)), "slacks 1/2, 1/4")
lFast, lSlow = F(1), F(1, 2)
ok(dFast / lFast == F(1, 2) and dSlow / lSlow == F(1, 2), "ratio c = 1/2")
# any p > 0 at A: Stop gains
for k in range(1, 101):
    p = F(k, 100)
    ok((1 - p) * F(-1, 2) > F(-1, 2), "p>0 lets Stop gain")
print("G1: -1+2q (q in 1/100..1), values (-1/2,-3/4), comparisons -1/2,-3/4,-5/8, B continue -25/32,"
      " slacks 1/2,1/4, leakages 1,1/2, ratio 1/2")

# ---------------- G2 -------------------------------------------------------------------
def poly_eq(f, g, pts):
    return all(f(x) == g(x) for x in pts)


pts = [F(k, 7) for k in range(8)]
ok(poly_eq(lambda x: x + (x - x * x) + (1 - x) ** 2, lambda x: F(1), pts), "G2 row sums to 1")
for k in range(0, 1001):
    x = F(k, 1000)
    ok(min(x, x - x * x, (1 - x) ** 2) >= 0, "G2 row nonnegative")
# adaptive: q = x/4 at B gives -1+x/2 (G1 formula), bound
ok(poly_eq(lambda x: x * (-1 + 2 * (x / 4)) + (x - x * x) * 1, lambda x: -x * x / 2, pts), "G2 -x^2/2")
# Bellman at A for row continue, w = (0,-1,1,0)
ok(poly_eq(lambda x: x * (-1) + (x - x * x) * 1 + (1 - x) ** 2 * 0, lambda x: -x * x, pts), "G2 L = -x^2")
# stationary: B leaves -1+delta; x = delta/2 gives delta^2/4
for k in range(1, 101):
    qB = F(k, 100)
    delta = g1_value(F(0), qB)[1] + 1
    ok(delta == 2 * qB, "delta = 2q")
    x = delta / 2
    ok(x <= 1 and x * (-1 + delta) + (x - x * x) == delta * delta / 4 > 0, "delta^2/4")
ok(g1_value(F(0), F(0))[1] + 1 == 1, "delta = 1 at q = 0")
x = F(1, 2)
ok(x * (-1 + 1) + (x - x * x) == F(1, 4), "q = 0: x = 1/2 gives 1/4")
print("G2: row sums 1 and nonnegative, -x^2/2, L = -x^2, delta = 2q (q>0) or 1 (q=0), delta^2/4 > 0")

# ---------------- G3 -------------------------------------------------------------------
cashS = {"none": F(1), "both": F(-1), "one": F(2)}
cashC = {"none": F(0), "both": F(1), "one": F(2)}
for d in range(3):
    pairs = [(j1, (j1 + d) % 3) for j1 in range(3)]
    cats = []
    for j1, j2 in pairs:
        ok((j2 - j1) % 3 == d, "difference")
        inf2 = (j2 - d) % 3
        s1, s2 = j1 == 0, inf2 == 0
        cats.append("both" if s1 and s2 else ("one" if s1 != s2 else "none"))
    Qv = sum(cashS[c] for c in cats) / 3
    Wv = sum(cashC[c] for c in cats) / 3
    ok(Qv == Wv == F(1, 3), "G3 1/3")
# joint-law bound and product bound
for i in range(0, 61):
    for j in range(0, 61 - i):
        y, z = F(i, 60), F(j, 60)
        Q = 1 - 2 * y + z
        W = y + 2 * z
        ok(max(Q, W) >= (1 + 5 * z) / 3 >= F(1, 3), "G3 general bound")
for i in range(0, 81):
    for j in range(0, 81):
        a1, a2 = F(i, 80), F(j, 80)
        y = a1 * a2
        z = a1 * (1 - a2) + a2 * (1 - a1)
        ok(max(1 - 2 * y + z, y + 2 * z) >= 1, "G3 product bound")
# non-lawfulness: a1 a2 = 1/3 implies a1 + a2 - 2/3 >= 2/sqrt(3) - 2/3 > 0
ok(F(4, 3) > F(4, 9), "(2/sqrt3)^2 > (2/3)^2")
for al, t in [(F(0), F(1, 3)), (F(1, 4), F(1, 2)), (F(1, 2), F(2, 3)), (F(1), F(1))]:
    ok(al + (1 - al) / 3 == t, "erasure")
print("G3: posterior uniform, both responses 1/3, general and product bounds, erasure values")

# ---------------- G4 -------------------------------------------------------------------
# tester i deviates; other tester Plain at M, Continue elsewhere; enforcer Continue at M, H;
# at G: stop q, L1 l1, L2 l2. Enumerate tester's pure stationary choices with own evaluation.
def g4_best(i, l1, l2, q):
    lown, loth = (l1, l2) if i == 1 else (l2, l1)
    best = None
    for m_act, g_act, h_act in product(["Stop", "Plain", "Probe"], ["Stop", "Continue"], ["Stop", "Continue"]):
        if m_act == "Stop":
            v = F(0)
        elif m_act == "Plain":
            v = F(0)  # Never
        else:
            if g_act == "Stop":
                v = F(0)
            else:
                v = q * 1 + lown * (F(1) if h_act == "Stop" else F(0)) + loth * 0
        best = v if best is None or v > best else best
    return best


ok(g4_best(1, F(0), F(1), F(0)) == 0 and g4_best(2, F(1), F(0), F(0)) == 0, "individual caps 0")
worst = None
for i in range(0, 49):
    for j in range(0, 49 - i):
        l1, l2 = F(i, 48), F(j, 48)
        q = 1 - l1 - l2
        v1, v2 = g4_best(1, l1, l2, q), g4_best(2, l1, l2, q)
        ok(v1 == l1 + q and v2 == l2 + q and max(v1, v2) >= (1 + q) / 2 >= F(1, 2), "G4")
        m = max(v1, v2)
        worst = m if worst is None or m < worst else worst
ok(worst == F(1, 2), "G4 min max = 1/2")
ok(g4_best(1, F(1, 2), F(1, 2), F(0)) == F(1, 2) == g4_best(2, F(1, 2), F(1, 2), F(0)), "fair")
print("G4: caps 0, l_i + q on a grid of 48ths, max >= (1+q)/2 >= 1/2, fair routing 1/2")
print(f"ALL PASSED: {n_checks} checks")
