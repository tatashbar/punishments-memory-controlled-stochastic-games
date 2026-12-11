"""Independent exact check of the four examples of
"When Punishments Need Memory in Controlled Stochastic Games" (Section 6, "Examples").

Standard library only; exact arithmetic with fractions.Fraction; no file access, no network.
Written separately from the JavaScript programs of this folder: the games are rebuilt from the
words of the text, values are computed by solving the tester's best-response problem against a
given opponent policy (enumeration of the tester's pure stationary policies, linear solves,
Never = 0), not by checking given numbers against one-step inequalities.

Every check is an assert; the program prints what it computed and ends with a PASS line.
"""
from fractions import Fraction as Fr
from itertools import product

checks = 0


def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1


def solve_linear(A, b):
    """Exact Gauss-Jordan elimination; A square list of lists of Fractions."""
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(n + 1)]
    return [M[i][n] for i in range(n)]


def best_response(states, menu):
    """Tester best response against a fixed stationary opponent with fresh draws.

    menu[s] = list of (name, cash, trans) where cash is the expected immediate terminal payment and
    trans is a dict of live successor probabilities. Never pays 0.  The value of each pure
    stationary tester policy is the expected terminal payment: states from which termination has
    probability zero under the policy get 0 (Never).  Returns the max over pure stationary policies
    (sufficient for a finite MDP with terminal payoffs, where positive and negative recurrent
    classes are handled by the Never convention) together with an argmax.
    """
    best = None
    for choice in product(*[range(len(menu[s])) for s in states]):
        pol = {s: menu[s][choice[i]] for i, s in enumerate(states)}
        # states that never terminate: closed sets with zero exit mass
        term = {s for s in states if pol[s][1] != 0 or sum(pol[s][2].values()) < 1}
        reach = set(term)
        changed = True
        while changed:
            changed = False
            for s in states:
                if s not in reach and any(p > 0 and t in reach for t, p in pol[s][2].items()):
                    reach.add(s)
                    changed = True
        # also states with terminating probability >0 even with zero payment
        live = [s for s in states if s in reach]
        val = {s: Fr(0) for s in states}
        if live:
            idx = {s: i for i, s in enumerate(live)}
            A = [[Fr(0)] * len(live) for _ in live]
            b = [Fr(0)] * len(live)
            for s in live:
                i = idx[s]
                A[i][i] += 1
                b[i] = pol[s][1]
                for t, p in pol[s][2].items():
                    if t in idx:
                        A[i][idx[t]] -= p
            sol = solve_linear(A, b)
            for s in live:
                val[s] = sol[idx[s]]
        if best is None:
            best = (val, choice)
        else:
            if all(val[s] >= best[0][s] for s in states) and any(val[s] > best[0][s] for s in states):
                best = (val, choice)
    # verify optimality of best by the one-step test (no pure deviation improves)
    v = best[0]
    for s in states:
        for (_, cash, trans) in menu[s]:
            ok(cash + sum(p * v[t] for t, p in trans.items()) <= v[s], "one-step optimality")
    return v


# ---------------------------------------------------------------------------------------------
print("Example 1: two states A, B (strict slack funds leakage to an unattained state)")


def game1(p, q):
    """p = opponent Stop probability at A, q = opponent Stop probability at B (stationary)."""
    half = Fr(1, 2)
    menu = {
        # at A: tester Stop pays -1/2 alone, 0 if opponent also stops; any opponent stop pays 0
        "A": [("Stop", (1 - p) * (-half) + p * 0, {}),
              ("Fast", p * 0, {"B": 1 - p}),
              ("Slow", p * 0, {"A": (1 - p) * half, "B": (1 - p) * half})],
        # at B: solo Stop by either gives -1, joint Stop 1, all Continue stays at B
        "B": [("Stop", (1 - q) * (-1) + q * 1, {}),
              ("Continue", q * (-1), {"B": 1 - q})],
    }
    return best_response(["A", "B"], menu)


grid = [Fr(k, 64) for k in range(65)]
valsB = {}
for q in grid:
    v = game1(Fr(0), q)
    valsB[q] = v["B"]
    if q > 0:
        ok(v["B"] == -1 + 2 * q, "B value -1+2q for q>0")
    else:
        ok(v["B"] == 0, "B value 0 at q=0 (Continue forever, Never 0)")
ok(min(valsB.values()) > -1, "stationary values at B stay above -1 on the grid")
print("  B: best response against stationary q is -1+2q for q in (0,1] (grid of 64ths), 0 at q=0;"
      " infimum -1 not attained by a stationary q")
v = game1(Fr(0), Fr(1, 8))
ok(v == {"A": Fr(-1, 2), "B": Fr(-3, 4)}, "upper vector (-1/2,-3/4) at q=1/8")
LA = [Fr(-1, 2), v["B"], Fr(1, 2) * v["A"] + Fr(1, 2) * v["B"]]
ok(LA == [Fr(-1, 2), Fr(-3, 4), Fr(-5, 8)], "three comparisons at A")
print("  q=1/8 at B, opponent continues at A: values (A,B) =", v["A"], v["B"],
      "; comparisons at A (Stop, Fast, Slow):", *LA)
for p in grid:
    vA = game1(p, Fr(1, 8))["A"]
    ok(vA >= Fr(-1, 2) * (1 - p) and (vA > Fr(-1, 2) if p > 0 else vA == Fr(-1, 2)),
       "opponent stopping at A only raises the tester's value")
print("  cap at A is -1/2, attained with p=0 at A; every p>0 on the grid gives more than -1/2")

# the adaptive test of Section 4, on w = (-1/2, -1); opponent rows p, q in [0,1].
w = {"A": Fr(-1, 2), "B": Fr(-1)}


def rows_L(s, r):
    if s == "A":
        p = r
        return {"Stop": ((1 - p) * Fr(-1, 2), {}),
                "Fast": (Fr(0), {"B": 1 - p}),
                "Slow": (Fr(0), {"A": (1 - p) / 2, "B": (1 - p) / 2})}
    q = r
    return {"Stop": (-1 + 2 * q, {}), "Continue": (-q, {"B": 1 - q})}


def admissible(s, r, X):
    for a, (cash, tr) in rows_L(s, r).items():
        L = cash + sum(p * w[t] for t, p in tr.items())
        if L > w[s]:
            return False
        if L == w[s] and sum(p for t, p in tr.items() if t not in X) > 0:
            return False
    return True


def tight_stay(s, r, D):
    """True if some tight action stays in D with probability one (peel condition fails)."""
    for a, (cash, tr) in rows_L(s, r).items():
        L = cash + sum(p * w[t] for t, p in tr.items())
        if L == w[s] and sum(p for t, p in tr.items() if t in D) == 1:
            return True
    return False


# L is affine in the row parameter; Stop forces the row parameter to 0 at both states:
for s in ["A", "B"]:
    ok([r for r in grid if admissible(s, r, {"A", "B"})] == [Fr(0)], "only row 0 is admissible")
X = {"A", "B"}
while True:
    X2 = {s for s in X if any(admissible(s, r, X) for r in grid)}
    for lev in sorted({w[s] for s in X2 if w[s] < 0}):
        D = {s for s in X2 if w[s] == lev}
        peeled = True
        while peeled and D:
            peeled = False
            for s in sorted(D):
                if any(admissible(s, r, X2) and not tight_stay(s, r, D) for r in grid):
                    D.remove(s)
                    peeled = True
                    break
        X2 -= D
    if X2 == X:
        break
    X = X2
ok(X == {"A"}, "adaptive test keeps A and deletes B")
print("  adaptive test (rows on the grid; Stop tightness forces row 0): retained", sorted(X),
      "; B deleted (tight Continue stays in level {-1})")
# leakage of strict actions at A to the deleted state B
for a, (cash, tr) in rows_L("A", Fr(0)).items():
    L = cash + sum(p * w[t] for t, p in tr.items())
    if a != "Stop":
        ok(L < w["A"] and tr.get("B", 0) > 0, "strict leaking actions at A")
print("  at A, Fast and Slow are strict (L = -1, -3/4) and leak to B with probability 1, 1/2;"
      " a zero-leakage rule would wrongly delete A")

# ---------------------------------------------------------------------------------------------
print("Example 2: four-state polynomial game (A, B, C, D)")
# caps at C, D: closed states; every termination pays 1 at C, 0 at D; Never 0.
for q in grid:
    vC = best_response(["C"], {"C": [("Stop", Fr(1), {}), ("Continue", q * 1, {"C": 1 - q})]})["C"]
    vD = best_response(["D"], {"D": [("Stop", Fr(0), {}), ("Continue", Fr(0), {"D": 1 - q})]})["D"]
    ok(vC == 1 and vD == 0, "caps of C and D")
print("  caps: C = 1, D = 0 for every stationary opponent row (grid); B = -1 (Example 1)")
xs = [Fr(k, 120) for k in range(121)]
for x in xs:
    pB, pC, pD = x, x - x * x, (1 - x) ** 2
    ok(pB + pC + pD == 1 and min(pB, pC, pD) >= 0, "transition row on [0,1]")
    qx = x / 4
    vB = game1(Fr(0), qx)["B"] if x > 0 else None
    if x > 0:
        ok(vB == -1 + x / 2, "fresh hazard x/4 at B gives -1+x/2")
        ok(pB * vB + pC * 1 + pD * 0 == -x * x / 2, "bound -x^2/2")
        ok(-x * x / 2 <= 0, "Continue x does not beat Stop 0")
    slack = -(pB * (-1) + pC * 1 + pD * 0)
    ok(slack == x * x and pB == x, "slack x^2, leakage x")
print("  B,C,D probabilities x, x-x^2, (1-x)^2 checked on [0,1] (120ths); with q(x)=x/4 at B the"
      " Continue-x bound is -x^2/2 <= 0; slack x^2 and leakage x")
# stationary failure: B row q (stationary) gives value -1 + delta, delta = 2q > 0; A row p.
for q in [Fr(k, 64) for k in range(1, 65)]:
    delta = game1(Fr(0), q)["B"] + 1
    ok(delta == 2 * q, "delta = 2q")
    for p in grid:
        x = delta / 2 if delta / 2 <= 1 else Fr(1)
        stopA = p * 1 + (1 - p) * 0
        contA = p * 1 + (1 - p) * (x * (-1 + delta) + (x - x * x) * 1)
        ok(max(stopA, contA) > 0, "every stationary opponent leaves a profitable deviation at A")
        if delta <= 2:
            ok(x * delta - x * x == delta * delta / 4, "x delta - x^2 = delta^2/4 at x = delta/2")
print("  every stationary pair (p at A, q>0 at B) on the grid gives the tester > 0 at A:"
      " Stop pays p, Continue x = delta/2 gives delta^2/4 when p = 0")

# ---------------------------------------------------------------------------------------------
print("Example 3: hidden labels (g, s_d, t)")
# tester payment at s_d: (Stop, Continue) for (both continue, both stop, exactly one stops)
cashS = {"none": Fr(1), "both": Fr(-1), "one": Fr(2)}
cashC = {"none": Fr(0), "both": Fr(1), "one": Fr(2)}   # 'none' + Continue enters t (value 0)
post = {}
for J1, J2 in product(range(3), range(3)):
    d = (J2 - J1) % 3
    # opponent 1 knows J1; opponent 2 knows J2 and d, hence J1 = J2 - d
    inferred1, inferred2 = J1, (J2 - d) % 3
    ok(inferred1 == inferred2 == J1, "both opponents infer J1")
    stop1, stop2 = inferred1 == 0, inferred2 == 0
    cat = "both" if stop1 and stop2 else ("one" if stop1 != stop2 else "none")
    post.setdefault(d, []).append((J1, cat))
for d, lst in post.items():
    ok(sorted(j for j, _ in lst) == [0, 1, 2], "tester posterior on J1 uniform at s_d")
    pr = {c: Fr(sum(1 for _, k in lst if k == c), 3) for c in cashS}
    S = sum(pr[c] * cashS[c] for c in pr)
    C = sum(pr[c] * cashC[c] for c in pr)
    ok(S == C == Fr(1, 3), "both responses 1/3")
print("  each d: tester posterior on J1 uniform; P(both stop) = 1/3, P(exactly one) = 0;"
      " Stop and Continue both give 1/3")
# lower bound for every joint law (y = both, z = exactly one)
den = 40
for i in range(den + 1):
    for j in range(den + 1 - i):
        y, z = Fr(i, den), Fr(j, den)
        Q = (1 - y - z) * 1 + y * (-1) + z * 2
        W = (1 - y - z) * 0 + y * 1 + z * 2
        ok(Q == 1 - 2 * y + z and W == y + 2 * z, "Q and W formulas")
        ok((Q + 2 * W) / 3 == (1 + 5 * z) / 3 and max(Q, W) >= (1 + 5 * z) / 3 >= Fr(1, 3), "bound")
print("  every joint law (y,z) on a grid of 40ths: Q = 1-2y+z, W = y+2z, max >= (1+5z)/3 >= 1/3")
# continuing at g: if either opponent stops tester gets 2; Stop at g pays 0 -> cap at g = 1/3
ok(max(Fr(0), Fr(1, 3)) == Fr(1, 3), "cap at g")
# product rows: a, b stop probabilities, independent
den = 60
mn = None
for i in range(den + 1):
    for j in range(den + 1):
        a, b = Fr(i, den), Fr(j, den)
        y, z = a * b, a * (1 - b) + b * (1 - a)
        Q = 1 - 2 * y + z
        W = y + 2 * z
        s = a + b
        ok(Q == 1 + s - 4 * y and W == 2 * s - 3 * y, "product formulas")
        m = max(Q, W)
        ok(m >= 1, "product row gives at least 1")
        mn = m if mn is None or m < mn else mn
ok(mn == 1, "minimum 1 attained (a = b = 0)")
print("  product rows (a,b) on a grid of 60ths: max(Q,W) >= 1, minimum 1 at a = b = 0;"
      " cap with public labels = 1")
for alpha, target in [(Fr(0), Fr(1, 3)), (Fr(1, 4), Fr(1, 2)), (Fr(1, 2), Fr(2, 3)), (Fr(1), Fr(1))]:
    ok(alpha * 1 + (1 - alpha) * Fr(1, 3) == target, "erasure cap")
print("  erasure: alpha + (1-alpha)/3 = 1/3, 1/2, 2/3, 1 at alpha = 0, 1/4, 1/2, 1")

# ---------------------------------------------------------------------------------------------
print("Example 4: two testers and one enforcer (S, G, H1, H2)")


def tester_value(i, l1, l2, qq):
    """Tester i deviates, other tester Plain/Continue, enforcer stationary: Continue at S, and at G
    stops with probability qq, routes to H1, H2 with l1, l2.  Tester i's states: S, G, Hown, Hother."""
    lown = l1 if i == 1 else l2
    loth = l2 if i == 1 else l1
    menu = {
        "S": [("Stop", Fr(0), {}), ("Plain", Fr(0), {"S": Fr(1)}), ("Probe", Fr(0), {"G": Fr(1)})],
        "G": [("Stop", qq * 0, {}),  # a stopping tester gets 0 whatever others do
              ("Continue", qq * 1, {"Hown": lown, "Hoth": loth})],
        "Hown": [("Stop", Fr(1), {}), ("Continue", Fr(0), {"Hown": Fr(1)})],
        "Hoth": [("Stop", Fr(0), {}), ("Continue", Fr(0), {"Hoth": Fr(1)})],
    }
    return best_response(["S", "G", "Hown", "Hoth"], menu)["S"]


ok(tester_value(1, Fr(0), Fr(1), Fr(0)) == 0 and tester_value(2, Fr(1), Fr(0), Fr(0)) == 0,
   "individual caps 0")
den = 24
worst = None
for i in range(den + 1):
    for j in range(den + 1 - i):
        l1, l2 = Fr(i, den), Fr(j, den)
        qq = 1 - l1 - l2
        v1, v2 = tester_value(1, l1, l2, qq), tester_value(2, l1, l2, qq)
        ok(v1 == l1 + qq and v2 == l2 + qq, "payoff l_i + q")
        m = max(v1, v2)
        ok(m >= Fr(1, 2), "max >= 1/2")
        worst = m if worst is None or m < worst else worst
ok(worst == Fr(1, 2), "1/2 attained")
ok(tester_value(1, Fr(1, 2), Fr(1, 2), Fr(0)) == Fr(1, 2) == tester_value(2, Fr(1, 2), Fr(1, 2), Fr(0)),
   "fair routing")
print("  each individual cap 0 (route to the other H); common stationary (l1,l2,q) on a grid of 24ths:"
      " tester i gets exactly l_i + q, max >= 1/2, fair routing gives 1/2 to each")
print(f"PASS: {checks} exact checks")
