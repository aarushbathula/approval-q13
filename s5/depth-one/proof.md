# Depth-1 EVERY pilot: proofs

2026-11-30. Offline. No novelty claimed. Only JR is studied.

## Definitions (verbatim from the request)

Candidates 0..m-1, 1<k<m, committees W with |W|=k.
Integer x_D >= 0 for EVERY subset D (all 2^m, including empty). Assert each one.
n = sum of all x_D. Assert n >= 1. n is NOT bounded above.
viol(q,W): OR over c not in W of
    k * (sum of q_D over D with c in D and D disjoint from W) >= n.
JR(q) = committees W with not viol(q,W).
EVENT (B,Y): x_B >= 1, Y nonempty, Y subset of B. Predecessor a equals x except
    a_B = x_B - 1 and a_{B\Y} = x_{B\Y} + 1. Same n.
FORCED: Y is forced if every W in JR(a) contains Y. Then EVERY puts Y in every
committee the rule may choose at x. Book only: also each c in B\Y that lies in
every W in JR(a), because X = Y + those c is an allowed overlapping addition.
WITNESS: an x such that every W in JR(x) misses some forced candidate.

## Preliminary lemmas

JR(q) is nonempty for every nonnegative integral profile with n>=1. Start
with no represented voters and no candidates. While a candidate has at least
n/k unrepresented approvers, select it and mark those voters represented.
Each step represents at least n/k previously unrepresented voters. After k
steps every voter is represented; or the procedure stops earlier with no
violating candidate. Complete the set to size k arbitrarily. Adding candidates
cannot increase the number of unrepresented approvers of an outside candidate.
This proves JR, including the equality case and empty ballots.

If W is JR at a and W intersects Y, then W is JR at x for the event (B,Y).
The changed voter's approval outside Y stays fixed. For an outside candidate c
in Y the changed voter is represented at x, so contributes no new unrepresented
approval. For outside c not in Y, the voter's approval of c is unchanged and
representation cannot be lost. Thus each outside candidate's unrepresented
support does not increase. This proof uses the exact >= threshold.

## (i) A witness implies impossibility — V (written proof)

Fix a labelled electorate realizing x. For each event choose one of its voters
with ballot B and change that voter's ballot to B\Y to obtain a labelled
predecessor. A nonempty-valued JR rule must choose a nonempty subset of JR(a)
there. If every JR(a) committee contains Y, every rule output there contains Y;
EVERY therefore requires every output at x to contain Y. For book, when an
additional c in B\Y lies in every JR(a) committee, use the allowed overlapping
addition X=Y union {c}; it produces exactly the same x from the same labelled
predecessor and forces c as well. Repeat for each such c. Each JR(x) committee
misses a candidate so forced by some event. No committee can be chosen at x,
contradicting nonempty-valuedness. The conclusion concerns this fixed (n,m,k)
and the specified definition; it is not a claim about SOME or sufficiency.

## (ii) Counts suffice without anonymous rules — V (written proof)

For outside c, the voters who approve c and no member of W number precisely
the sum in viol(q,W). Hence the JR sets and forcing premises depend only on
counts. The argument in (i) fixes a single labelled x throughout; different
events can use different labelled predecessors. EVERY applies individually
to each. No identification of rule outputs across permutations of voters is
used. Every nonnegative integral count vector is realized by a finite labelled
electorate, including voters with empty ballots.

## (iii) Encoding A is equivalent — V (written proof)

All x_D are integer and explicitly nonnegative, including D=empty; n>=1 and
there is no upper bound on n. In a satisfying assignment, every true sel has
an actual voter and certifies that all committees failing to contain Y violate
JR at its predecessor. Every true f additionally certifies that all committees
missing c violate JR there, and implies sel. Thus each disjunct that excludes
a JR(x) committee certifies a forced candidate that committee misses. The
final clause for each committee gives a witness.

Conversely, at a witness set sel true for every available event forcing Y,
and f true exactly for the additionally forced c of those selected events.
Set other auxiliaries false. Their one-way implications hold. Each committee
is either non-JR at x or misses a certified forced candidate. Every final
clause holds. There are finitely many events and committees, so these are
finite assignments. No converse implication for an auxiliary is required.

## (iv) One event is never a witness — V (written proof)

For a selected event let F be Y (2019), or Y together with any/all additionally
forced candidates in B\Y (book). Nonemptiness supplies a JR(a) committee W.
Forcing implies F is contained in W. In particular W intersects Y. The second
preliminary lemma makes this same W JR at x. It contains every candidate that
this event can force, so survives every exclusion contributed by the event.
With no selected event, nonemptiness of JR(x) supplies a survivor. Consequently
Encoding A with at most one sel is UNSAT for both definitions, unrestricted n.

## (v) 2019 SAT implies book SAT — V (written proof)

Keep x and all sel assignments of a 2019 satisfying assignment and set every
book f false. Book includes precisely those same implications and final
sel disjuncts, so this is a book satisfying assignment at the same (m,k).

## (vi) Adding an unapproved candidate preserves SAT — V (written proof)

Let z be the new candidate. Keep old counts; set every ballot containing z
to zero. Keep the old witnessing events, which do not mention z. For any
old size-k committee, JR is unchanged: the additional outside candidate z
has zero unrepresented support, strictly below n/k since n>=1.

A size-k committee U containing z has an old part T of size k-1. If U is JR
at any extended profile q, every old size-k extension T union {d} is JR at
the original q, since adding an approved candidate cannot increase outside
unrepresented support. There are m-k+1>=2 possible d. Thus if an old candidate
c is in every old JR(q) committee, it must be in U: otherwise choose d!=c,
yielding an old JR committee missing c. This preserves all forcing premises
for the old events in the enlarged candidate set (apply it separately to
each forced candidate).

Finally let U be JR at the enlarged x. If z is absent, the original witness
excludes U. If z is present, extend T to an old size-k JR committee W. The
original witness supplies an event forcing an old candidate c absent from W.
Then c is absent from U as well. The preserved event excludes U. Hence the
extended profile is a witness under the same definition at (m+1,k).

## Implementation choices proved before use

Only the full integer Encoding A will be used: no candidate symmetry, lazy
constraints, rational relaxation or additional cuts. C3 adds the explicitly
requested at-most-one-sel control. Fixed-profile and mutant controls change
only flags of that code path. Checking a particular committee's elimination
uses a disjunction of its exclusion auxiliaries, without requiring all other
committees to be excluded. Artificial inadmissibility is confined to C4.

## Credit and limits

The all-JR correspondence satisfies SOME under both definitions (see
recheck/some-jr.md); the present target is EVERY only. Dong–J. Peters,
[2605.04612](https://arxiv.org/abs/2605.04612), discusses monotonicity of
proportional committees. J. Peters,
[2410.10095](https://arxiv.org/abs/2410.10095), concerns ranked ballots and
single-candidate SOME, not this EVERY question. Sánchez-Fernández–Fisteus,
[AAMAS 2019](https://aamas.csc.liv.ac.uk/Proceedings/aamas2019/pdfs/p485.pdf),
poses strong SMWOPI with PJR/EJR as open and suggests SAT solvers. These
attributions use the project's private status log; no new literature was
accessed or checked. No statement here identifies JR with PJR or EJR. None
of the proofs is a novelty claim or a formal proof-assistant verification.

## Independent encoding B

B uses fresh count variables q and directly defines, for every event, its
availability and the conjunction of all predecessor violations that certify
forcing Y. It then inserts that conjunction directly into every committee's
exclusion disjunction. For book, each additional c disjunct conjoins the
same event condition with all predecessor violations for committees missing
c. These are exactly Encoding A with its existential one-way Boolean
auxiliaries eliminated: a disjunct can be chosen true iff its implication's
right-hand side holds. Therefore B is equisatisfiable with A. B is written
separately using sets and SMT-LIB strings, sharing no encoding helpers with A.
It does not use symmetry, relaxation, or lazy constraints.

## Unexecuted depth-two proposal

For a fixed successor count vector x, introduce one predecessor a for each
available event, as in the depth-one formula. Rather than testing whether all
JR(a) committees contain a set, test whether all committees that survive the
first deletion at a contain it. A committee U survives the first deletion at
a iff it is JR(a) and no available predecessor event into a forces a candidate
outside U when tested against the full JR sets at that event's predecessor.
Those second predecessors are obtained by two explicit single-voter removals
of additions; availability must be checked at a, not at x. Counts are affine
integer expressions in x, with the same n. Conditional constraints must guard
unavailable paths; in particular, if the same ballot type is used twice its
multiplicity must suffice at that step. No new global count variables or
bounds on n are needed.

One can define Boolean expressions for each first-deletion survivor exactly,
using equivalences rather than one-way implications for these intermediate
survival values. Then define a depth-two event forcing premise by asserting
that every surviving U at a contains the required addition set. Book again
adds each forced overlapping candidate. A final clause says every JR(x)
committee is either already eliminated at depth one or excluded by one of
these strengthened event premises. Selection auxiliaries for the final
exclusions can remain one-way, as in A, provided every certificate used to
exclude a predecessor committee is exact or sound. Nested selection
variables must not permit unsupported intermediate deletions.

An empty intermediate survivor set is itself an obstruction and needs to be
reported, rather than treated only as a vacuous universal premise. Soundness
can be proved by induction: every valid rule value is contained in JR at
level zero, in the first surviving correspondence at level one, and in the
second at level two. Each level uses EVERY only and requires no anonymity.
Completeness would refer only to this specified finite number of deletion
rounds, not to existence of a global rule or the greatest fixed point.

Before any such search, separately implement exhaustive labelled-voter checks
on small fixed electorates, include controls that specifically activate a
second-round deletion, and mutate the intermediate equivalences and event
availability guards. Export the full nested formula for independent checking.
The number of second predecessors and predecessor-committee clauses grows
rapidly; cache identical affine count vectors without merging inequivalent
availability guards. This is a proposal only; no depth-two code or run is
part of the present pilot.

## Portable SMT-LIB serialization (before use)

Z3 can print a sum with one argument as (+ t), or a disjunction with one
argument as (or p). The portable serializer replaces only applications with
exactly one argument of +, *, and, or by that argument. In integer arithmetic,
the sum and product of a singleton sequence equal its member; the conjunction
and disjunction of a singleton proposition equal that proposition. By
structural induction, replacing these subterms preserves the value of every
term and every asserted formula. Declarations, quantifier-free constraints,
assertion multiplicity, and all integer domains remain unchanged. Comments
are discarded and whitespace is immaterial. The generated symbol vocabulary
has no quoted identifiers; tokenization preserves SMT-LIB string tokens.
This is serialization of the full decided constraint set, not a cut, lazy
subset, or relaxation. Encoding B independently avoids singleton applications
in its own string constructors; it imports no serializer or Encoding A code.

## External resource supervision

The later worker refactor leaves the full Encoding class text identical
(encoding_source_identity.json). The search and fixed-profile controls import
the same class from engine.py. Moving solver execution to a child process,
killing a process at a resource cap, and limiting optional cross-check time
add no mathematical constraints. A killed or unfinished solver provides no
SAT/UNSAT verdict. A previously saved Z3 UNSAT with full export remains a
single-solver result if optional validation is unfinished. Only returned UNSAT
on both cvc5 inputs upgrades its label. Resource controls are separate from
the mathematical controls. No root cause of the earlier guard failure has
been isolated.
