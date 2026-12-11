# Programs for "When Punishments Need Memory in Controlled Stochastic Games"

The theorems of the paper rest on the written proofs. The programs in this folder check, in exact arithmetic,
the numbers of the four examples of Section 6 of the paper: the two-state game G1, the four-state polynomial
game G2, the hidden-label game G3 and the two-tester game G4. Section 8 of the paper describes them as well.

- `check_example_caps.js`: exact checks for G1, G3 and G2 (JavaScript, BigInt fractions and exact
  polynomials); its data are written in the program and also stored in `fixtures.json`.
- `check_shared_punishment.js`: exact coefficient identities for G4 (JavaScript, BigInt).
- `check_examples_independently.py`: a second computation, written separately, that rebuilds the four games
  from the text and computes the tester's best responses exactly (Python, fractions).
- `check_examples_closed_forms.py`: a third computation (Python, fractions) that checks the closed forms of
  Section 6 against the one-step optimality equations and the remaining identities at points and on grids.
- `fixtures.json`: the data of `check_example_caps.js`.
- `outputs/`: the output of each command below; the first line of each file is the command.

## Requirements

- Node.js v26.15.0 was used for the saved outputs of the JavaScript programs (any version with BigInt, 18
  or later, should do); Python 3.11.0 for the Python programs (any Python 3.8 or later should do). No packages
  are needed: the JavaScript programs use only the built-in `node:assert` module, the Python programs only
  the standard library (`fractions`, `itertools`).
- No program reads the network or writes a file; everything is printed to the screen. No program uses
  random numbers.
- Run every command from this folder. Every check is exact and is an assertion: a failed check stops the
  program with an error message. The run times below are those of one core of a personal computer.

## check_example_caps.js

Command: `node check_example_caps.js` (output `outputs/check_example_caps.txt`, 0.4 s). With
`node check_example_caps.js --fixtures` it prints its data as JSON (output
`outputs/check_example_caps_fixtures.txt`, byte-identical to `fixtures.json`).

- G1 (Proposition 6.1), 19 checks. The vector w = (-1/2, -1) is an INPUT, not computed. The program checks
  that at w, Stop forces opponent stop probability 0 at both states; that the vector (-1/2, -3/4) with
  opponent stop probabilities (0, 1/8) satisfies every one-step comparison, with equality for Stop; that the
  comparison of Continue at B is -25/32; that Continue at B is tight at -1 and stays at B; that Fast and
  Slow at A are strict and leak to B; and the peeling of the adaptive test (B cannot be peeled from its
  level, A can). The comparisons at A are checked only as inequalities "at most -1/2"; their values -3/4 and
  -5/8 are computed by `check_examples_independently.py`. The data contain a third state S (Stop pays -1/2,
  Continue moves to A) that is NOT in the paper; it only tests the order of peeling inside the level -1/2
  (A first, then S).
- G3 (Proposition 6.3), 16 checks: for each public difference d the three label pairs leave the first label
  uniform and let each opponent infer it; the identity Q + 2W = 1 + 5z as a polynomial identity (in the
  program's variables X = both stop, Y = exactly one stops); the correlated row with both-stop probability
  1/3 gives Q = W = 1/3; the formulas Q = 1 + s - 4y and W = 2s - 3y for independent rows; the identities
  (a+b)^2 - 4ab = (a-b)^2 and 4t - 3t^2 - 1 = (1-t)(3t-1); and alpha + (1 - alpha)/3 at alpha = 0, 1/4,
  1/2, 1 (values 1/3, 1/2, 2/3, 1).
- G2 (Proposition 6.2), 8 checks: the transition row x, x - x^2, (1-x)^2 sums to 1; the stop probability
  x/4 at B gives -1 + x/2; the one-step value at A is -x^2 with leakage x, and the adaptive bound is
  -x^2/2; x delta - x^2 = delta^2/4 at x = delta/2; a stop probability q at B gives -1 + 2q, and at B Stop
  exceeds Continue by 2q^2.

The printed line gives the number of exact checks per example (19, 16, 8). Its other fields (for example
`"BInfimum":"-1 (unattained)"`, `"noStationaryA":true`, the lists of coefficients) are text written into the
program; they repeat the data and are not computed.

Expected output: `{"exactChecks":{"finite":19,"hidden":16,"compact":8},...}` (one line).

## check_shared_punishment.js

Command: `node check_shared_punishment.js` (output `outputs/check_shared_punishment.txt`, 0.4 s).

G4 (Proposition 6.4): with enforcer probabilities (l1, l2, q) at G, the lower bounds of the two testers are
l1 + q and l2 + q; the program checks, as identities between coefficient vectors, that their sum is 1 + q when
l1 + l2 + q = 1, and evaluates them at fair routing (1/2, 1/2, 0), where both are 1/2, and at one-sided
routing, where the bound of the tester sent to the other H is 0. It checks only these lower bounds, not
that the best deviation at fair routing gives exactly 1/2 (see the next program).

Expected output: `Shared-routing coefficient identities and exact witnesses passed.`

## check_examples_independently.py

Command: `python3 check_examples_independently.py` (output `outputs/check_examples_independently.txt`,
about 5 to 25 s, depending on the load of the computer).

Written separately from the two JavaScript programs and with a different method: the four games are rebuilt
from the words of the paper, and against each stationary opposing policy the tester's best response is
computed exactly by enumerating the tester's pure stationary policies and solving the linear equations of
each (Never pays 0), followed by a check that no one-step deviation improves. It finds:

- G1: the best response at B is -1 + 2q for every q > 0 on a grid of 64ths and 0 at q = 0 (so -1 is not
  attained by a stationary q); with q = 1/8 the values are (-1/2, -3/4) and the comparisons at A are
  -1/2, -3/4, -5/8; every stop probability p > 0 at A on the grid gives the tester more than -1/2; the
  adaptive test, run with opponent rows on the grid, keeps A and removes B.
- G2: caps 1 and 0 at C and D; the row x, x - x^2, (1-x)^2, the bound -x^2/2, slack x^2 and leakage x on a
  grid of 120ths; every stationary pair (p at A, q > 0 at B) on the grid leaves the tester a positive payoff
  at A.
- G3: the tester's posterior by enumeration of the nine label pairs; both responses give 1/3;
  Q = 1 - 2y + z and W = y + 2z with max(Q, W) >= (1 + 5z)/3 on a grid of joint laws (40ths);
  max(Q, W) >= 1 for independent rows on a grid of 60ths (minimum 1 at a = b = 0); the erasure values.
- G4: individual caps 0; tester i gets exactly l_i + q under every stationary routing on a grid of 24ths;
  the larger of the two is at least 1/2; fair routing gives 1/2 to each.

Expected last line: `PASS: 26748 exact checks`.

State names: the program calls the start state M of G4 "S", and the termination with payment 0 after both
continue at s_d in G3 "t" (also "sink" in `fixtures.json`).

## check_examples_closed_forms.py

Command: `python3 check_examples_closed_forms.py` (output `outputs/check_examples_closed_forms.txt`,
about 5 to 10 s).

A third computation with a third method: the closed forms of Section 6 are checked as fixed points of the
one-step optimality equations against stationary opposing rows, and the other identities at points and on
grids. It checks:

- G1 (Proposition 6.1): -1 + 2q at B for q in hundredths; for q = 1/8 the values (-1/2, -3/4), the
  comparisons -1/2, -3/4, -5/8 at A and -25/32 at B; at w = (-1/2, -1) with the row p = 0, the slacks 1/2
  (Fast) and 1/4 (Slow), computed, and the ratio c = 1/2, computed with the leakages 1 and 1/2 written into
  the program; every p > 0 in hundredths lets Stop gain.
- G2 (Proposition 6.2): the row x, x - x^2, (1-x)^2 sums to 1 (polynomial identity checked at 8 points) and
  is nonnegative on a grid of thousandths; the bound -x^2/2 and L = -x^2 (identities at 8 points);
  delta = 2q and delta^2/4 > 0 for q in hundredths; delta = 1 at q = 0, where the value 0 of continuing
  forever is checked as a fixed point.
- G3 (Proposition 6.3): both responses give 1/3 for each d; max(Q, W) >= (1 + 5z)/3 >= 1/3 on a grid of
  joint laws (60ths); max(Q, W) >= 1 for independent rows (80ths); 2/sqrt(3) > 2/3, by comparing squares;
  the erasure values.
- G4 (Proposition 6.4): individual caps 0; the best pure stationary deviation gives exactly l_i + q on a grid
  of 48ths; the larger of the two is at least (1 + q)/2 >= 1/2; fair routing gives 1/2.

Expected last line: `ALL PASSED: 11311 checks`.

## What the programs do not show

- They do not prove Theorems 1 and 2, Corollary 3, Theorem 3.5 (common closure) or Proposition 4.7
  (decidability), and no program implements the decision procedure of Proposition 4.7.
- The caps used by the JavaScript programs are inputs; only `check_examples_independently.py` recomputes the
  example values from the rules of the games. `check_examples_closed_forms.py` checks the closed forms of the
  text; the leakages 1 and 1/2 of G1 are written into it.
- Of the inequality a1 + a2 - 2 a1 a2 >= 2/sqrt(3) - 2/3 (Proposition 6.3(i)) the programs check the identity
  (a + b)^2 - 4ab = (a - b)^2 and the sign of the right-hand side, not the inequality itself.
- The programs treat stationary opposing policies only, and finite grids of parameters: the facts about all
  lawful or all tape policies (that -1 is not attained at B by any policy, the caps 1/3 and
  alpha + (1 - alpha)/3 of G3 against all tape policies, the attainment by the adaptive policies of G2 and
  G4) rest on the written proofs of Section 6 of the paper.
