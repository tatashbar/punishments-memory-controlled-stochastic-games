# When Punishments Need Memory in Controlled Stochastic Games

Tohid Atashbar. Version v1.0, 11 December 2026. Not yet peer reviewed.

Archived on Zenodo: https://doi.org/10.5281/zenodo.25106040 (all versions). Version 1.0: https://doi.org/10.5281/zenodo.25106041 .

## What this is

A paper (`paper/punish.pdf`, with its LaTeX source `paper/punish.tex`) and the programs that check its four
examples, with their saved outputs.

- `paper/`: the paper and its source. The reference list is written out in the source; run
  `pdflatex punish.tex` three times to build it.
- `code/`: two JavaScript programs (run with Node.js), two Python programs, the data file `fixtures.json`,
  and `README.md`, which describes every program.
- `code/outputs/`: the saved output of each program.

## Summary

One player, the tester, deviates; several opponents try to hold it to the lowest payoff they can enforce.
The game has finitely many states, compact control sets for the tester, finite action sets for the
opponents, and payments only at termination; play that never ends pays 0 (after normalization). The
opponents commit to a policy whose current actions are independent given the public record, with one row
map for all tester policies (the paper's Assumption 1); the tester knows the policy and responds. The cap at
a state is the infimum over such policies of the tester's best-response payoff, and a policy attains it if the
best response gives exactly the cap. The paper asks where the cap is attained and what memory the opponents
need.

1. The cap (Theorem 1). The cap is the unique vector in the closures of the two cones of Everett's theory of
   recursive games, for the one-step operator in which the opponents choose a product of marginals and the
   tester responds to the known row. For one opponent this is Everett's characterization; for several
   opponents the paper proves that the two closures meet (Theorem 3.5), by an induction on the number of
   states.
2. Where the cap is attained (Theorem 2). A finite test removes, repeatedly, states at which every row of the
   opponents lets the tester gain or leak at no cost to a removed state, and sets of states of one negative
   value in which the tester can keep play alive forever at no cost. No policy of this kind attains the cap at a
   removed state. If the executed tester control is public, one adaptive policy attains it at every remaining state.
   One stationary product policy attains the cap on a set I if and only if, on some set X containing I, the
   opponents have rows under which the slack of every tester control is at least a fixed multiple c > 0 of
   its probability of leaving X, and the controls without slack make progress at negative values. With
   finitely many tester controls this holds on the whole remaining set.
3. Finite memory (Corollary 3). A policy with finitely many public modes and private registers, whose
   posterior over the registers stays a product from every product prior, attains the cap at no more states
   than one stationary product policy.
4. Examples. In a four-state game with polynomial data the slack of the control x is x^2 and its leakage is
   x: the cap is attained by an adaptive policy and by no stationary policy. In a finite game outside
   Assumption 1, where a public state reveals only the difference of two hidden labels, the opponents hold
   the tester to 1/3, while with recorded labels the cap is 1. In a game with two possible deviators, all
   controls public, each individual cap is attained, but every stationary common punishment leaves one
   deviator at least 1/2; an adaptive one punishes both.
5. For semialgebraic data the tests are decidable (Proposition 4.7).

Limits. The results rest on Assumption 1; they do not cover hidden opposing labels, correlated private
signals or hidden tester controls that interact with hidden labels. Adaptive attainment also uses a recorded
tester control. The adaptive policy has unbounded memory, and Corollary 3 covers one finite architecture
only. Proposition 4.7 is a decidability statement, without an algorithm or running time. One deviator is
treated at a time, and the opponents' incentives to punish are not studied. The results have not yet been
peer reviewed.

Earlier work. For two players, finitely many controls and payoffs of reachability type, the characterization
of the states with an optimal strategy and the sufficiency of one positional strategy are due to Bordais,
Bouyer and Le Roux (CSL 2022) and Kiefer, Mayr, Shirmohammadi and Totzke (2024), who also show that an
optimal strategy may need memory when the opponent has infinitely many actions. Product strategies of a team
in concurrent reachability games are studied by Brice, Henzinger, Montaseri, Shafiee and Thejaswini (2026).
In quitting games, the punishment value against independent opponents and the failure of a shared
punishment are in the public notes of E. Gershuni (repository elazarg/UniformEquilibrium, files
`Quitting/Stationary/MinMax.lean` and `SharedPunishmentThreePlayer.lean`, commit 22f6ed1 of 22 September
2026). Secret correlation through private information is known for repeated games (Gossner and Tomala 2007;
Goldberg 2007; Gossner and Hörner 2010). What the paper adds is the treatment of terminal payoffs of both
signs with the payoff of Never in between, of several independently randomizing opponents, and of compact
tester controls with the exact slack-to-leakage criterion, together with the examples.

## How to run

The JavaScript programs need Node.js with BigInt support and no packages; the Python programs need Python 3.8
or later and use only the standard library. Run every command from the folder `code/`:

- `node check_example_caps.js` checks the examples G1, G3 and G2 (with `--fixtures` it prints its data, the
  same as `fixtures.json`).
- `node check_shared_punishment.js` checks the lower bounds of the two-tester example.
- `python3 check_examples_independently.py` rebuilds the four examples and computes the tester's best
  responses against stationary opposing policies exactly.
- `python3 check_examples_closed_forms.py` checks the closed forms of the four examples against the one-step
  optimality equations and the remaining identities of Section 6 exactly.

All arithmetic is exact. The saved outputs are in `code/outputs/`; `code/README.md` gives the command, the
statement supported and the expected last line of each program, and what the programs do not show.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Claude Fable 5.2
(Anthropic) and Astra 6.2 (OpenAI), inside his own AI modeling tool, Economic Modeling Studio ("The Studio"),
https://github.com/tatashbar/Economic-Modeling-Studio, under the author's direction and step-by-step guidance;
see the section of that name in the paper. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to separate AI-assisted checks of the arguments, with corrections where needed. The author is responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

> This repository is part of my **experiments** with [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio), using different AI models ([summary of all repositories](https://github.com/tatashbar/tatashbar/blob/main/REPOSITORIES.md)). I choose each problem, suggest how to attack it, and guide the work step by step. I follow the main reasoning, and accept it, reject it, or suggest another way. I usually do not read every line of the texts or the code, except in specific cases. So if you ask me later about a specific line, I will most probably need to go back and read it to refresh my memory. Any errors are mine. The results are not yet peer reviewed.
