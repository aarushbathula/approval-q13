---
qualia: writeup
---

# Why the SOME deletions stop

For six voters, six candidates and three seats, the complete predecessor downset of the profile below has a greatest EVERY-only JR correspondence that violates SOME. Its greatest correspondence satisfying both clauses remains nonempty. The four SOME deletions do not cause further EVERY deletions. [[claim:C-ce9d74e9311b]] This note explains the four deletions and gives a separate obstruction to obtaining an impossibility from any one of three nearby downsets. It does not resolve unrestricted Q13.

## Setup

Write a profile as six labelled ballots and let $$q=\lceil n/k\rceil=2$$. A committee satisfies justified representation (JR) if no pair of voters with a common approved candidate are both unrepresented. A support event changes one ballot from $$B$$ to $$B\cup X$$, where $$X$$ is nonempty and may overlap $$B$$. SOME requires a target winner containing $$X$$ whenever a source winner contains $$X$$; EVERY requires every target winner to contain $$X$$ whenever every source winner does.

A complete predecessor downset under a top profile $$T$$ contains every profile obtained by independently deleting approvals from each ballot of $$T$$. The example has

$$
T=(b,ad,bd,d,cd,def),\qquad W=def,
$$

where adjacent letters denote sets of candidates. The top profile's greatest EVERY-only output is $$\{abd,bcd,bde,bdf\}$$. [[claim:C-6f9111331e33]]

## The exact repair and its stopping reason

The four affected source profiles have the same first five ballots as $$T$$ and sixth ballot $$S\in\{\varnothing,e,f,ef\}$$. Their EVERY-only winners are exactly

$$
\{abc,abd,acd,bcd,ade,bde,cde,adf,bdf,cdf,def\}.
$$

Changing the sixth ballot to $$def$$ using support $$X=def$$ is a book support event at each of these profiles. The source winner $$def$$ contains $$X$$, while no top-profile EVERY-only winner does, so SOME removes $$def$$ at all four profiles. The recorded trace identifies precisely these deletions, and no others are needed after the EVERY-only sweep. [[claim:C-4ad0a11c5ce5]] [[claim:C-48904a8997c1]]

The lack of propagation has a short certificate. At each of the four source profiles, the intersection of the ten remaining winners is empty, just as it was before removing $$def$$. Consequently no new EVERY antecedent is created there. The only subsets of $$def$$ that were supported by $$def$$ alone are $$ef$$ and $$def$$. Therefore a further SOME deletion could only arise from an event targeting one of the four altered profiles with one of these two support sets. No affected target ballot contains $$def$$. Only the sixth ballot of the fourth profile contains $$ef$$; the source of any nonidentity support event into that ballot has sixth ballot $$\varnothing$$, $$e$$ or $$f$$. Each such source is one of the other three altered profiles, and its sole $$ef$$-containing winner has already been deleted. No new SOME failure is created. This proves the stated ten-winner restriction is itself a fixed point once the displayed EVERY-only winner sets have been checked. [[claim:C-4ad0a11c5ce5]] [[claim:C-48904a8997c1]]

The fixed-point test independently replays every book support event against the resulting JR correspondence. It agrees with both an independently implemented deletion schedule from all JR committees and the reverse event order. Counts of EVERY deletions depend on the starting correspondence and schedule: the prior run's 492 EVERY deletions included the construction of the EVERY-only restriction from all JR committees; there are zero additional EVERY deletions when starting from that restriction. [[claim:C-67e9d4d61455]] [[claim:C-48904a8997c1]]

## A constant-rule barrier for complete downsets

**Proposition.** Let $$T$$ be an arbitrary top profile, $$q=\lceil n/k\rceil$$, and call a candidate heavy if at least $$q$$ voters approve that candidate in $$T$$. A fixed size-$$k$$ committee $$W$$ satisfies JR at every profile in the complete predecessor downset of $$T$$ if and only if $$W$$ contains every heavy candidate. Hence a constant JR rule satisfying both support clauses exists on that downset exactly when there are at most $$k$$ heavy candidates.

**Proof.** If $$W$$ contains every heavy candidate, a JR violation would require $$q$$ unrepresented voters to share an approved candidate $$c$$. They also approve $$c$$ in $$T$$, making $$c$$ heavy and thus a member of $$W$$, a contradiction. Conversely, if a heavy candidate $$c$$ is outside $$W$$, replace every top ballot containing $$c$$ by $$\{c\}$$ and every other ballot by the empty ballot. This is a downset profile with at least $$q$$ unrepresented common $$c$$-approvers, so $$W$$ violates JR. A constant correspondence satisfies SOME and EVERY automatically, since its source and target outputs are identical. A size-$$k$$ committee can contain all heavy candidates precisely when their number is at most $$k$$. □

In the original top profile, only $$b,d$$ are heavy; the constant committee $$abd$$ therefore gives a direct nonemptiness certificate for the entire downset. This certificate also shows why no contradiction can be extracted from any subgraph of that downset alone. [[claim:C-2a37917d1672]] The constant rule does not explain the exact greatest-rule deletions above, and it does not extend to the full domain. [[claim:C-48904a8997c1]]

## Perturbations without a constant JR rule

Three selected top profiles were formed by adding two approvals to different voters of $$T$$: add $$e$$ to voter 1 and $$c$$ to voter 6; add $$e$$ to voter 4 and $$c$$ to voter 6; or add $$e$$ to voter 1 and $$f$$ to voter 4. Each has four heavy candidates and three seats, so the proposition excludes a constant JR committee on its complete predecessor downset. On each of these three downsets, the full deletion fixed point nevertheless remained nonempty and passed every support event. [[claim:C-fd96b9ff744d]]

Each perturbed domain has 8,192 labelled profiles. The three cases required four, eight and four SOME deletions respectively after the EVERY-only sweep and no further EVERY deletions. These are selected examples, not an exhaustive search over perturbations or a result for the full domain. [[claim:C-2bb4a0e5798e]]

## Reproduction

From the workspace root, run with a single CPU thread:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python s5/creative/cascade/trace_cascade.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python s5/creative/cascade/glue_cases.py
```

The first script uses literal two-voter group JR, enumerates every subset predecessor and all book support sets of size at most three, checks standard and reverse deletion orders, and tests existing exhaustive artificial and SAT controls. The second applies the same methods to the three selected two-approval expansions. Trace and per-case records are saved alongside the scripts. These checks establish compatibility only on the specified finite downsets; no full-domain impossibility or novelty is claimed.
