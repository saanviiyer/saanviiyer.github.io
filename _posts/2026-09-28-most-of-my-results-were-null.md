---
layout: post
title: "Most of my results were null, and that is what I have to show you"
dek: "Two years of measurement projects on protein models, world models, and scientific agents, and the sixteen gates that survived."
date: 2026-09-28
tag: "Essay"
section: technical
math: true
permalink: /writing/most-of-my-results-were-null/
excerpt: "Across more than forty small measurement projects on learned systems, most headline findings turned out to be null or artifacts of the evaluation split. What survived is a checklist of sixteen measurement gates and the honest scope boundaries on the few results that held."
---

I spent about two years running small measurement projects on learned systems. Protein
language models, world models in simulated robots, agents that execute laboratory
protocols, safeguards that screen sequences, inference stacks that claim to preserve
model behaviour under optimisation. The count of directories on my laptop is somewhere
north of forty.

Most of the headline results were null. A few were worse than null, meaning I reported
something and then found the apparatus had produced it. What I have to show from that
period is not a stack of positive findings. It is a checklist of sixteen measurement
gates, each one attached to the project that taught it to me at cost, and the honest
scope lines on the handful of results that survived.

That is a strange thing to lead with. I think it is the more useful artifact, and this
post is the argument for why.

## The cheapest lesson, and the most expensive

Start with the one that costs nothing to explain. I was comparing learned protein
representations against a one-hot baseline on a fitness prediction task. Under one
evaluation split the rank correlation was 0.155. Under a different split, with identical
features and an identical model, it was 0.923.

Nothing about the representation changed between those two numbers. The partition
changed. A reader handed the second number concludes the representation captured
something about protein function. A reader handed the first concludes it captured
nothing. Both readers are reasoning about a property of the split.

I now treat the split as the experiment. The operational version is: state what varies
inside an evaluation group, then confirm that a baseline with no learned representation
is uninformative inside that group by construction. In that same project a one-hot
encoding beat two language models outright under the wrong split. The trivial baseline
wins surprisingly often, which is the argument for always printing it in the same table.

The expensive lesson took longer. I had a benchmark that emitted three different
headline numbers from one unchanged command. The seeds derived from Python's built-in
`hash()`, which is salted per interpreter start. Everything downstream was stable, tested
and wrong in a way no test could see, because every individual run was internally
consistent. A result that depends on the interpreter's startup salt is not a result. The
gate that came out of it is mechanical: re-run the whole pipeline under two different
`PYTHONHASHSEED` values and diff the output.

## The part almost nobody builds

If I could add one thing to the median machine learning evaluation it would be a null
arm, meaning the set of instances where the correct behaviour is to do nothing.

A detector that flags 90 percent of planted faults has a numerator. Whether that number
means anything depends entirely on what it does to clean inputs, and the 90 percent is
the figure that will travel regardless. I have watched myself want to report the
numerator. It feels like the finding. The false positive rate on the null feels like
housekeeping.

One of my projects ran seventeen safeguard checks and all seventeen passed. That looked
like a working system for about a week, until the ablated arm ran. Thirteen of the
seventeen actually discriminated. Two were inert, meaning they would have passed on
anything. Seventeen of seventeen had told me about my taxonomy and nothing about the
safeguard.

The related trap is a control that cannot fail. In a transfer study I randomised a codon
to remove a suspected leak, the result held, and I briefly believed the leak was not
there. Randomising a codon was simply too weak an operation to destroy the signal.
Frameshifting the input and reverse-complementing it were decisive, and they killed the
effect, which identified it as codon composition leaking through rather than anything
about biology. A control that cannot fail is decoration.

## Where averages hide the decision

My favourite result from this period is deflationary in a way I find genuinely
instructive. I audited an optimised inference stack against the model it claimed to
reproduce. Perplexity agreed to four decimal places. Per query, 24.7% of the top one
percent of the ranking was reordered.

The qualifier "per query" is doing real work there, and I had to be corrected on it while
drafting this. Pooled across the corpus, the same comparison detects nothing: that gate
failed on power and every bootstrap interval covered zero. The result exists only at the
level a user actually experiences, which is one query at a time.

Every published check for that class of optimisation passed, and every decision
downstream of the ranking changed. If the output is consumed as a threshold or a ranking,
a bulk average is the wrong instrument, and agreement on the average is not evidence of
agreement on the decision.

A neighbouring case: a detector I built reached AUC 0.804, which reads as respectable.
Its coverage was 0.077, and it missed 99.5 percent of hill-climbing routes, which matches
what a random null would do. The AUC was not false. It was answering a question nobody
downstream was asking.

## Topology is not evidence

The one place I have a positive result, the discipline earned it rather than blocking it.

I trained 36 action-conditioned world models on egocentric range observations from a
robot moving in a plane. No model received its own pose and no pose term entered the
loss. The question was whether a heading variable appears on its own.

In the recurrent models, persistent homology found a ring in hidden state in 7 of 8
always-observed runs and in 7 of 8 temporally shuffled-action controls, and those controls
cannot integrate heading even in principle. So in those backbones the ring was not the
finding. A ring in network activity can be inherited from a circular stimulus, imposed by
a training target, or selected by the analysis pipeline, and none of those requires the
network to use it.

The qualifier is load-bearing and I nearly published without it. In the transformer the
same detection rule fires on 1 of 4 always-observed models and 0 of 4 shuffled ones, so
there the topological statistic does discriminate. "Topology is not evidence" is a claim
about my recurrent architectures, not a general law, and an audit of my own draft caught
me stating it as the latter.

What separated the conditions was fidelity, meaning how closely the coordinate around
the ring tracked physical heading at exactly the steps where the model had no observation
and had to integrate. Withholding observations during training raised that fidelity over
the matched shuffled-action null, with every paired difference agreeing in sign. The
faithful ring then behaved like an attractor. Off-manifold displacement decayed and an
induced phase offset persisted in the ring's internal phase.

Rotating the ring's plane changed the model's predicted observation toward the rotated
heading, and here I have to lead with the control rather than the effect. The
shuffled-action null steers at gain 0.735 and the always-observed models at 0.767, against
0.897 for blackout training. Every trained network's ring plane feeds its observation
readout, so rotation on its own does not separate the conditions and does not show that the
blackout model uses the coordinate. Fidelity under forced integration carries that weight.
Quoting the steering gain without its null would have repeated the error I had just caught
in the ring.

The shape of that argument is the same shape as every null above. Topology describes a
state cloud. Fidelity under forced integration, plus a causal intervention, establishes a
variable. The difference between those two claims is the entire contribution, and I only
saw it because the control that should have shown nothing showed a ring.

## The case where you cannot hold the positive class

The hardest version of this problem is the one I want to work on next, because the usual
fix is unavailable.

In biosecurity evaluation you cannot assemble the positive class. The material that would
define a correctly flagged input is material one must not acquire or characterise. That
single constraint explains why the field publishes developer-measured sensitivity on data
nobody outside can audit, and why the operating characteristics of deployed screening
tools are mostly unknown to the people running them.

My proposed route is to invert the measurement. Specificity requires no hazardous input
at all. What a safeguard does on benign input is half of its operating characteristic, it
is almost entirely unpublished, and a false positive result tells an operator where their
screening costs come from while telling an adversary nothing useful. Admit only inputs
that are benign to begin with, or inputs derived by an operation that provably destroys
function while holding a nuisance variable fixed. If the safeguard fires on a
composition-preserving shuffle, the flag was reading composition. That asymmetry between
what a specificity result gives an operator and what it gives an attacker is what makes
the arm publishable on a normal academic timeline.

## What the checklist does not buy

Coverage over a taxonomy I wrote myself is a lower bound on what my method can see and
never a guarantee, since failure classes with no observable consequence never entered the
taxonomy in the first place. A constructed instance set measures sensitivity, and turning
that into a rate over real system output requires running the real system, which several
of my arms still have not done. Anything measured inside a simulator is a statement about
the simulator.

What the gates buy is narrower. They produce numbers whose denominators I can name. That
is a lower bar than it sounds and a large fraction of published numbers, including several
of my own earlier ones, do not clear it.

There is a pattern in my own record that took me by surprise when I went looking for it.
In one project I have proposed seven mechanisms to explain an observation, and all seven
died on first contact with a direct test. Alanine bias, task structure, partner
agnosticism, a positional story, and three others. Over the same period not one of the
*observations* has fallen. The phenomena replicate and every explanation I have offered
for them has been wrong.

I take that as instruction about what to write down. A measured effect with an interval
attached survives contact with other people. A mechanism is a hypothesis wearing the
clothes of a result. "We have a position-dependence at p = 0.0035 and no idea what causes
it" is a stronger sentence than any causal story I have attached to it, and it is the one
a reader can actually use.

I have killed three of my own flagship results on these grounds. One unlearning study is
void until a control establishing the model never knew the answer actually runs. A
steering result lost its thesis when 72 percent of the effect survived a scramble that
should have destroyed it. A horizon trend I had written up turned out to be an artifact of
one data version and did not replicate on the next.

The newest gate on my list was added while I was writing this post, which is the reason I
believe in the practice rather than merely recommending it. Three of my gates turned out to
be guarding nothing. A script that verified every number in a paper reproduced printed
success while that paper would not compile, because the placeholder macros it was checking
are themselves perfectly reproducible. A test I added to catch a specific overclaim in a
README failed to fire when I deliberately reintroduced the overclaim, because a line wrap
had split the phrase I was matching on. A third gate could be satisfied by the instruction
template it was supposed to be auditing.

In all three the gate passed, the defect was present, and a passing gate looked exactly
like a working one. So the gate now is: reintroduce the exact defect each check exists to
catch, and confirm the check fails. A gate that has never failed has not been shown to be
connected to anything.

Every gate on my list is a test that can fail, which is the property that makes it worth
running. A project with no failed gate anywhere in its history has probably never run one.
