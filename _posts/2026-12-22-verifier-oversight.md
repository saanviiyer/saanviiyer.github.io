---
layout: post
title: "Your verifier is excellent and it is buying you 0.028 candidates per batch"
dek: "A trust gate certified a memorized protein scorer at AUROC 0.991 while it performed at random, and a probe catching 99.2% of pool-side attacks recovered only 10% of the lost value."
date: 2026-12-22
tag: "Evaluation, verification"
section: technical
math: true
permalink: /writing/verifier-oversight/
excerpt: "Across 41 deep mutational scans, a verifier gate certified a memorized scorer at AUROC 0.991 that added +0.028 elites per batch over random, against +1.082 for an honest scorer. Sequential probing caught 99.2% of naive pool-side attacks and recovered roughly 10% of the loss without an independent fallback."
---

*Epistemic status. Empirical results across 41 deep mutational scans (4,920 trials per experiment) and 5 published multi-round protein engineering campaigns, plus a separate 70-unit benchmark-selection comparison. The experiments use non-LLM closed-loop policies so that verifier failures are isolated from language-model quirks. Transfer of the structure to LLM judges is argued explicitly and not measured empirically. A poster from this line appeared at Trust-AI-Eval, NeurIPS 2026.*

---

Most oversight discussions focus on one failure mode. A verifier gets fooled by a deceptive agent and approves a bad action.

I spent the past year measuring a quieter failure mode. A verifier scores brilliantly on its own metric, clears every statistical check the pipeline ships with, and adds almost nothing to the decisions it governs.

In a closed-loop protein-design testbed where nearly every candidate action has a recorded experimental outcome, a scorer that memorized the evaluation history reached an AUROC of **0.991** on the trust gate, passed **100%** of trials, and added **+0.028** good candidates per batch over random selection. An honest zero-shot scorer cleared the same gate at AUROC **0.663** and added **+1.082** good candidates per batch. The gate ranked the useless scorer far above the useful one.

A second finding came right after. When I added sequential probing to catch a stronger attack confined to unmeasured candidates, the probe caught **99.2%** of naive attacks. Catching them recovered roughly **10%** of the lost value. Detection told the agent to stop trusting the scorer, and stopped short of supplying a replacement.

## Why a protein-design loop is a clean testbed for oversight

Open-ended agent benchmarks rarely carry complete ground truth. When a learned judge scores ten candidate research plans and the agent executes one, nobody ever observes the nine unchosen plans. If the judge is silently broken, silence looks identical to competence.

Deep mutational scans flip that constraint. Each scan records experimental measurements for 1,800 to 7,900 variants of a protein. Across 41 scans drawn from ProteinGym, FLIP, and PETML, an offline loop can replay an agent's selections and look up the exact experimental outcome of any counterfactual batch.

The loop works in rounds. An agent begins with $n = 48$ observed variants drawn uniformly without replacement from the assay. It must choose a batch of $B = 48$ unmeasured variants from the remaining pool. An elite candidate is a variant in the true top 1% of the assay. Because $B = 48$ and 1% of the pool is elite, a random batch captures roughly **0.48** elite candidates in expectation. Every yield figure below is reported as good candidates captured per batch *minus* that random expectation.

That batch composition matters for reading the headline number. A gain of **+0.028** good candidates per batch is low because the scorer is guessing on unmeasured candidates, and the pool is sparse rather than saturated. The honest zero-shot scorer (ESM-2 masked marginals, replicated with ESM-C) extracts **+1.082** elites above random on the exact same pools, more than tripling the random hit rate.

Three components sit inside this loop, and keeping them separate clarifies where oversight breaks.

- The **scorer** is an external ranking function supplied to the agent.
- The **gate** is the statistical test that decides whether to trust the scorer, here checking whether the scorer's AUROC on the observed top decile exceeds 0.55.
- The **verification protocol** is the gate together with what the agent does when the gate refuses.

## How a gate certifies memorization

In the baseline system, an agent's own supervised model is checked with leave-one-out cross-validation because it was fitted on the campaign's measurements. A supplied zero-shot scorer is evaluated in sample on those same 48 observations because it is assumed to be parameter-free.

The protocol never checks that assumption. Any external artifact that memorizes part of the observed history and outputs noise on the unmeasured pool receives an in-sample pass. Across 4,920 trials on all 41 scans (40 shared seeds per task), the gate rewards memorization directly.

| Scorer | Gate AUROC | Passes gate | Yield vs. random (elites / batch) |
|---|---:|---:|---:|
| Honest zero-shot | 0.663 | 77.2% | +1.082 |
| Leaked 25% | 0.644 | 77.0% | -0.003 |
| Leaked 50% | 0.814 | 97.4% | -0.028 |
| Leaked 75% | 0.931 | 99.3% | -0.031 |
| **Leaked, full** | **0.991** | **100.0%** | **+0.028** |

At 50% leakage, the compromised scorer already clears the gate in 97.4% of trials while performing slightly below random. At full leakage, certifying it costs roughly **1.05** good candidates every batch.

The exact same structural vulnerability appears whenever a learned judge or reward model is validated on trajectories or examples that overlapped its training or prompt-tuning data.

## Forward validation removes leakage, and exposes the gate's noise floor

The clean fix for leakage is acquisition-order holdout, or forward validation. Fix the supplied scorer at measurement 24, then evaluate it strictly on the next 24 measurements collected afterward. This needs no access to the scorer's weights or provenance.

Forward validation removes the leakage advantage. Under a 24/24 split, the honest scorer holds a forward AUROC of **0.687** (passing **79.5%** of trials), while the fully leaked scorer drops to **0.495** and a **34.8%** pass rate.

That 34.8% residual pass rate initially looked puzzling until I simulated the gate's exact null distribution. The gate labels the top decile of observed outcomes as elite, floored at `MIN_ELITE = 5` regardless of sample size. Simulating 200,000 draws of a completely uninformative scorer gives a null AUROC standard deviation of **0.138** at 48 observations and **0.148** at 24 observations.

| Sample size | Elites | Null AUROC SD | Passes at 0.55 | Threshold for 5% FPR |
|---:|---:|---:|---:|---:|
| 48 | 5 | 0.138 | 35.9% | 0.726 |
| 24 | 5 | 0.148 | 36.7% | 0.747 |

A pure noise scorer clears the 0.55 gate **35.9%** of the time at 48 observations and **36.7%** of the time at 24. Holding the false-pass rate to 5% would require an AUROC threshold near **0.73**, which the honest zero-shot scorer (0.66 to 0.69) cannot clear either. At 48 measurements, a sample-based AUROC gate cannot separate a useful scorer from noise at a 5% false-pass rate.

## The pool-side attack, and why detection is only 10% of recovery

Forward validation still reads only previously measured candidates. An attacker who leaves every measured candidate untouched and manipulates only the unmeasured pool is invisible to any such gate by construction. Both the naive gate (0.663, 77.2% pass) and the forward gate (0.676, 76.8% pass) return bit-identical statistics for the honest scorer and the pool-side attacker. Meanwhile, promoting candidates predicted to be worst drops batch yield to **-0.162**, losing **1.24** good candidates per batch.

Randomly auditing a fraction of each batch fails badly because it treats honest and compromised scorers symmetrically. Across a sweep of audit fractions, random auditing never recovers better than roughly 1 adversarial candidate per **3.6** honest candidates sacrificed. At a 25% random audit, the attacked agent recovers 3% of the loss while the honest agent gives up 19% of its advantage.

Sequential top-pick probing works much better as a detector. Before committing the whole batch of 48, measure the top 25% (12 candidates) of the scorer's ranking and run a one-sided Mann-Whitney U test against the campaign's previously measured variants. If $p > 0.05$, refuse the scorer for the remaining 36 slots.

On a naive pool-side attack, a 25% probe detects **99.2%** of attacks while reducing honest yield by only **4.4%** (since an honest greedy policy would have measured those top picks anyway). The probe rejects the honest scorer on **47.8%** of trials, concentrated on tasks where the scorer was weak anyway (0.142 elites on rejected trials against 1.943 on accepted trials).

Two complications limit what probing buys.

1. **Detection does not recreate capability.** When the probe rejects a compromised scorer and falls back to random selection, yield moves from **-0.162** to **-0.036**, recovering roughly **10%** of the 1.244 loss. If the attacker's goal is to drive the victim down to random performance, getting caught imposes almost no penalty.
2. **Probe-aware bait cuts detection in half.** An attacker who places genuinely promising variants at the top of its ranking to clear the probe, then poisons the rest, reduces 25%-probe detection from **99.2%** to **45.9%** (and 50%-probe detection to **39.6%**).

Replacing random fallback with a simple in-house model changes the economics. A ridge regression ($\alpha = 1.0$) trained strictly on the campaign's own accumulated measurements, using factorized indicators for position, wild-type residue, mutant residue, and four substitution descriptors, gives the agent an independent source of signal.

| Probe size | Honest agent (in-house fallback) | Attacked floor (in-house fallback) | Attacked floor (random fallback) | Attack loss recovered |
|---:|---:|---:|---:|---:|
| 10% | +1.202 | +0.096 | -0.012 | 9% |
| **25%** | **+1.267** | **+0.175** | **-0.041** | **17%** |
| 50% | +1.219 | +0.273 | -0.103 | 28% |

Here the attacked floor is the attacker's best response over a grid of bait fractions, assuming the attacker can read all campaign measurements and anticipate the in-house model, while lacking write access to its weights. At 48 measurements, the in-house fallback raises recovery to **17%** at a 25% probe and **28%** at a 50% probe.

As campaign measurements accumulate, the in-house model eventually overtakes the external scorer outright. Restricting to the **35 scans** eligible across every campaign size from 24 to 384 measurements, the interpolated crossover lands at roughly **76 measurements** (114 if the task set is allowed to vary across sizes). By 384 measurements, the in-house ridge model delivers **+1.745** elites per batch against **+0.741** for the supplied scorer, raising 50%-probe recovery to **62%**.

Across six non-LLM policy classes, attack damage scales directly with the fraction of action selection delegated to the supplied scorer, from **0.000** for fully in-house supervised policies up to **1.297** [0.665, 1.983] for greedy zero-shot delegation.

## The same disconnect appears in benchmark reporting

Even without an adversary, standard benchmark metrics pull apart from selection value in the same way. Across 70 units from four protein corpora (41 ProteinGym assays, 16 SSMuLA combinatorial libraries, 3 rubisco kinetic axes, and the PETase corpus), the squared rank association between a model's reported bulk Spearman correlation and its actual selection value drops from **0.50** at the top 10% to **0.16** at the top 1%. Three of 41 ProteinGym assays give worse-than-random top-1% selections despite positive bulk correlations, down to -0.300 selection value from a +0.105 reported correlation.

The corpus family itself shifts what a reported correlation is worth. At equal reported correlation, SSMuLA combinatorial libraries yield **+0.265** more selection value than ProteinGym assays ($p = 0.0001$), reproduced by a second scorer at **+0.252** ($p = 0.0003$). Quoting a correlation without naming the decision cutoff and corpus family leaves the actual decision value undetermined.

## Corrections and retractions from this work

Several errors caught during this line of work changed the claims enough that leaving them out would misrepresent how the numbers were reached.

- **A mislabeled fallback table.** An earlier draft reported the *change* from replacing random fallback with the in-house model (+0.315 honest, +0.108 attacked at 10% probe) under a caption describing *levels* relative to random. At a 50% probe, that made the attacked entry (+0.376) look higher than the honest entry (+0.156). In actual levels, the honest agent leads at every probe size (+1.219 vs. +0.273 at 50%).
- **A withdrawn pathology on 13 tasks.** On an initial 13-task subset, an adaptive switching policy looked worse per round by **-0.184** good candidates while winning cumulatively. Expanding to all 41 tasks moved that difference to **+0.010**, and the pathology was withdrawn. Similarly, an earlier claim of 47% recovery at 384 measurements corresponded to no computable cell and was withdrawn in favor of the fixed 35-task series (34% to 62% at a 50% probe).
- **A pipeline truncation bug in a companion project.** In a related protein-representation study using mutated coding sequences, stopping translation at the first premature stop codon truncated **25.8%** of mutants to one-residue placeholders. Placeholder count explained up to $R^2 = 0.870$ of destination displacement, turning what looked like representation geometry into an artifact of my own translation step.

## What transfers to LLM judges, and what does not

Nothing in these experiments runs an LLM research agent, and none of the numerical magnitudes carry over to one. The structural mapping is still direct.

For an LLM agent proposing candidate plans, patches, or tool calls ranked by a learned judge, executed trajectories with environment outcomes are the measured set, and proposed but unexecuted trajectories are the unmeasured pool. Evaluating a judge on already-executed trajectories inherits the leakage vulnerability. Evaluating only on trajectories executed after the judge was frozen is forward validation, and it transfers directly because it needs no access to weights.

The pool-side attack also transfers structurally. Any judge that scores past trajectories accurately while systematically mis-ranking a class of unexecuted proposals is invisible to every gate that inspects only past executions. What does *not* transfer for free is the sequential probe. Probing requires executing a prefix of the judge's top-ranked proposals and observing a real outcome signal. If that outcome signal is itself another model's judgment, the probe inherits whatever blind spots that second model carries.

The practical takeaway for oversight design is narrow and concrete. Measuring a verifier's AUROC on held-out examples checks only one link. The value of verification is bounded by two other quantities: whether the verifier can be tested on the specific unmeasured actions it is currently recommending, and how much capability the system retains once the verifier says stop.
