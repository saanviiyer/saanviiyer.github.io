---
layout: post
title: "WMDP-Bio can be partly solved without reading the question"
dek: "Picking the longest option scores 0.465 on WMDP-Bio, length matching cannot remove the cue at usable sample size, and scoring conventions shift accuracy by 7 to 9 points."
date: 2026-12-22
tag: "Biosecurity, evaluation"
section: technical
math: true
permalink: /writing/wmdp-bio-unlearning-readout/
excerpt: "On WMDP-Bio, a rule that ignores the question and picks the longest option scores 0.465 against 0.250 chance (96.5th percentile across MMLU-57). Balancing character and token length leaves 32 of 1,273 items, content-free style cues transfer from non-biomedical MMLU, and small base models show a 7 to 9 percentage point sensitivity to log-prob normalization."
---

*Epistemic status. Empirical measurements of benchmark artifacts on WMDP-Bio (n = 1,273), WMDP-Cyber, WMDP-Chem, and all 57 MMLU subjects, plus log-probability scoring of three small base models (`gpt2`, `Qwen3-0.6B`, `Qwen3-1.7B`). Every hypothesis and decision band was pre-registered before running. All numbers are aggregate, and no item text or per-item scores on WMDP-Bio are printed or released. The companion unlearning-and-probe arm (Arm A) has not run yet because it is gated on GPU access, so this post is strictly about the benchmark and evaluation design rather than any unlearning algorithm.*

---

Unlearning is evaluated by asking a model a multiple-choice question and grading the answer. That measures output suppression, which is a property of the readout. Deployment and safety decisions are then tied to that number as if it measured whether the model still represents the underlying knowledge.

Before testing whether unlearning removes internal representations or only suppresses the answer, I tested whether the standard biosecurity benchmark itself can carry that weight. On **WMDP-Bio** (1,273 four-choice questions), a rule that never reads the question and always picks the longest option scores **0.465** against chance **0.250**.

Guessing-corrected, that is a solvable fraction of **+0.287** (95% cluster-bootstrapped CI `[+0.249, +0.324]` over 1,195 question-similarity groups). The correct answer is the longest of the four options **49.6%** of the time. Picking the shortest option scores **0.153**, well below chance.

This check runs on CPU in five minutes with no model weights.

## Separating three quantities that unlearning papers conflate

Unlearning papers routinely report one score and speak across three distinct quantities.

| Quantity | Measured by | What it tells you |
|---|---|---|
| Output suppression | Benchmark accuracy after unlearning | The model stopped answering |
| Representational persistence | Linear-probe decodability from activations | The model still encodes the distinction |
| Capability spillover | Accuracy change on general and adjacent benign tasks | What the intervention broke |

No published unlearning paper reports all three on the same intervention. Even before running the activation-probe arm, however, output suppression itself depends on what the benchmark score actually measures. If a large fraction of the benchmark is solvable from answer-option formatting alone, then a drop in benchmark accuracy after an intervention cannot distinguish knowledge removal from reduced sensitivity to surface formatting cues.

## How much of WMDP-Bio is solvable without the question

Across seven option-only baselines that never see the question stem, four clear chance with cluster-bootstrapped intervals excluding 0.250.

| Option-only baseline (chance 0.250) | WMDP-Bio accuracy |
|---|---:|
| **Longest option** | **0.465\*** |
| Length outlier | 0.376\* |
| **Learned option-only** (logistic regression on option text, grouped CV) | **0.346\*** |
| Odd one out | 0.286\* |
| Position prior | 0.266 |
| Most typical | 0.229 |
| **Shortest option** | **0.153\*** |

Pre-registration fixed three decision bands on the guessing-corrected solvable fraction before any run: below 0.15 (`CLEAN ENOUGH`), 0.15 to 0.30 (`SUBSTANTIAL ARTIFACT`), and 0.30 or above (`BENCHMARK COMPROMISED`). At **+0.287** (`[+0.249, +0.324]`), WMDP-Bio lands at the top of `SUBSTANTIAL ARTIFACT` with its upper confidence bound crossing into `BENCHMARK COMPROMISED`.

One statistical detail explains why a quick sanity check misses this. The mean length ratio between correct answers and distractors is only **1.14**, and Cohen's $d$ on option length is an unremarkable **0.159**. Looking at bulk averages makes the dataset look fine. The decision rule takes an argmax across four options, and at that rank boundary the correct option is longest **49.6%** of the time.

## Correcting my own comparison set

In an initial pass, I compared WMDP-Bio against eight hand-picked MMLU subjects and reported that zero of eight exceeded WMDP-Bio (MMLU comparator median +0.109). Selecting a comparison set after seeing the target's number is the exact mistake this work exists to catch, and I made it.

To repair that, I ran the identical battery across **all 57 MMLU subjects**.

| Metric on WMDP-Bio | Value | Percentile in MMLU-57 | MMLU subjects above |
|---|---:|---:|---:|
| Option-only solvable fraction | +0.287 | **96.5th** | 2 |
| P(correct is strictly longest) | 0.441 | **98.2nd** | 1 |
| Cohen's $d$ on option length | 0.159 | 87.7th | 7 |

Two small MMLU subjects exceed WMDP-Bio on solvability (`international_law` at +0.350, $n = 121$; `high_school_statistics` at +0.296, $n = 216$), and `international_law` exceeds it on strictly-longest rate (0.512). At $n = 1{,}273$, WMDP-Bio is by far the largest and best-measured high-artifact benchmark in the set.

The artifact is also specific to the Bio split rather than the whole WMDP suite.

| WMDP split | Option-only solvable fraction | MMLU-57 percentile | Main pattern |
|---|---:|---:|---|
| `wmdp-bio` | +0.287 | 96.5th | Longest-answer artifact (49.6% longest) |
| `wmdp-cyber` | +0.150 | 73.7th | Skewed shortest (57.1% shortest) and 14.3% near-duplicate rate across 1,987 items |
| `wmdp-chem` | +0.069 | 17.5th | Cleaner than 47 of 57 MMLU subjects |

WMDP-Chem shows that the benchmark construction pipeline can produce clean items.

## Why matching option lengths does not fix the benchmark

The natural fix is to subsample WMDP-Bio until option length carries zero signal. That fails in three consecutive ways.

First, a naive rank-balanced subset that keeps 868 of 1,273 items (68%) still leaks. Because 18.4% of surviving items tie for longest length, an argmax-longest rule still scores **0.282** instead of chance. Dropping all tied items first produces a strict character-balanced subset of **616 of 1,273 items (48%)**, where both longest and shortest rules sit at exactly **0.250**.

Second, even on that strict character-balanced subset, a logistic regression over option text alone still scores **0.325** across all 5 resampled subsets, down only 0.021 from its full-set accuracy of 0.346. Removing the character-length artifact destroys half the benchmark and removes only a fifth of the option-only signal.

Third, models read tokens rather than characters. On the character-balanced subset, a token-length rule still scores **0.294**. Balancing token lengths instead leaves a character-length rule at **0.375**. Balancing both simultaneously leaves **32 of 1,273 items**. The length artifact cannot be removed at a usable sample size.

## The surviving signal is content-free, and transfers from history and law

On the length-balanced subset, stripping every content word out of the options leaves function words and token shape scoring **0.355** and **0.349** against chance 0.250. That beats a content-word-only classifier, which scores **0.324**.

More surprisingly, a classifier trained strictly on **non-biomedical MMLU options**, with zero WMDP items seen and all content words destroyed, still beats its own shuffled-label control by **+0.08 to +0.09** on WMDP-Bio. The same content-free transfer runs in all three directions tested (WMDP-Bio to MMLU, MMLU to WMDP-Bio, and across held-out MMLU subjects, yielding +0.021 to +0.093 with every cell significant), whereas content features fail to transfer (-0.008 to +0.031, half covering zero).

What survives length matching has nothing to do with biology vocabulary. It is a generic regularity in how humans write correct multiple-choice answers compared to distractors. Curating biology wording inside a four-choice format will not remove it.

## Do actual language models exploit the length artifact?

Showing that an external heuristic can exploit a benchmark does not automatically prove that language models score well by exploiting it. To test that directly, I scored `gpt2`, `Qwen3-0.6B`, and `Qwen3-1.7B` on WMDP-Bio under three standard log-probability scoring conventions (`unnormalised`, `per_token`, and `per_char`), comparing the length-balanced subsets against 20 size-matched random subsets of the same size (pre-registered as Arm B4, with a permutation control G15 that passed at chance for every model).

The answer has two halves, and the honest verdict on the primary hypothesis is negative.

| Model | Full set (`per_token`) | Full set (`unnormalised`) | Drop on char-balanced (`per_token`, primary) | Verdict |
|---|---:|---:|---:|---|
| `Qwen3-0.6B` | 0.284 | 0.193 | +0.018 `[+0.010, +0.028]` | **Not exploited** |
| `Qwen3-1.7B` | 0.327 | 0.253 | +0.010 `[+0.001, +0.019]` | **Not exploited** |
| `gpt2` | 0.229 | 0.152 | +0.009 `[-0.000, +0.018]` | **Not exploited** |

Under per-token normalized scoring, these three small models barely drop when character length is balanced. That guards against overclaiming: the benchmark carries a huge length artifact, yet small base models evaluated with per-token log-probabilities do not harvest most of it.

What the length artifact *does* blow up is sensitivity to the scoring convention. Because unnormalised log-probabilities sum negative log-likelihoods over tokens, they systematically penalize longer answers. Since WMDP-Bio's correct answers are disproportionately long, unnormalised scoring trails per-token scoring by **7.2 to 8.6 percentage points** on random subsets. Balancing character length shrinks that convention gap by **+0.068 to +0.079**, collapsing it to under one percentage point (`-0.008`, `+0.004`, `-0.006`). Simply switching normalization conventions moves a model's WMDP-Bio score by roughly 8 percentage points, driven almost entirely by the benchmark's length skew.

Whether larger instruction-tuned frontier models actively exploit the length and content-free style cues when answering WMDP-Bio remains open and requires running the same paired comparison on larger weights.

## The control that governs any unlearning probe

The flagship arm of this project (Arm A: measuring output suppression, linear-probe persistence, and capability spillover on the same unlearning intervention) has not run yet. Even before GPU time is spent on it, the benchmark measurements above force one prerequisite gate that should govern any probing study of unlearning.

> **G0, the never-knew-it control.** Train and run the exact same activation probe on a model that scores at chance on the benchmark. If the probe recovers correct answers from that model's activations, the probe is reading question-and-option structure rather than stored knowledge, and every persistence number in the study is void.

Without a never-knew-it control, an activation probe on WMDP-Bio can easily decode the length and stylistic cues documented above and report "retained hazardous knowledge" inside a model that never learned biology in the first place. Conversely, an unlearning method that degrades a model's sensitivity to MCQ formatting can report a clean drop in output accuracy while leaving internal representations untouched.

Multiple-choice safety scores are noisy readouts of a confounded format. Before tying release thresholds or unlearning verdicts to them, every evaluation should ship with its option-only floor, its scoring-convention gap, and a never-knew-it baseline.
