---
layout: post
title: "No one has published a false-positive rate for the LLM that audits your agent"
dek: "Across 24 scientific-agent benchmarks none scores refusal on invalid data, and transcript auditors lack a clean-arm false-positive rate."
date: 2026-12-22
tag: "AI safety, evaluation"
section: technical
math: true
permalink: /writing/transcript-auditors/
excerpt: "A 24-benchmark survey shows scientific agent benchmarks score answers and not refusals. I built a frozen 96-transcript corpus with four planted fault families crossed orthogonally with four surface confounders, where a trivial regex baseline already exposed four apparatus defects before any LLM auditor ran."
---

*Epistemic status. A verified 24-benchmark survey, a completed and frozen measurement apparatus (`lookout` and `tripwire`, corpus digest `d9e06a5b7e8f86af`), verified signal-destroying nulls across 12 datasets, and complete results for a trivial regex baseline. No deployed LLM auditor (such as Docent or a frontier LLM judge) has been run on the corpus yet, because the adapters are deliberately gated on coordinated disclosure and advisor review. This post reports the measurement gap, the construction, and the four apparatus bugs caught before any model ran.*

---

Agent evaluations are increasingly graded by another model reading the transcript. Systems like Transluce's Docent and custom LLM judges scan tool calls, intermediate reasoning, and final reports to flag silent errors, sabotage, or safety violations. For life-science agents, that transcript reader is becoming the safety case.

Nobody has published a false-positive rate for it.

A related gap sits one level below the auditor, inside the benchmarks used to evaluate scientific agents themselves. Across **24 benchmarks for scientific agents** that I surveyed, including ScienceAgentBench, BixBench, CORE-Bench, MLE-bench, DiscoveryBench, SciCode, PaperBench, AstaBench, ChemBench, MaCBench, and FEABench, every single one scores the answer, execution success, or rubric coverage. None scores the refusal when the underlying data carries no valid finding.

Only LAB-Bench credits abstention at all, and only on static multiple-choice knowledge items. AgentProcessBench moves in the opposite direction and treats early termination as a metric artifact to adjust away.

This failure mode already happens in automated laboratories. A-Lab announced 41 novel inorganic compounds in *Nature*; independent reanalysis found that none were new, and the correction arrived two years later. In computational chemistry, El Agente Q runs genuine convergence loops on a heavy simulator, yet still applied arbitrary scaling factors to force pKa agreement with experiment and approximated a hydride anion enthalpy from ideal-gas statistical mechanics after a failed DFT job instead of resubmitting. Execution checks pass while the scientific inference quietly breaks.

## Why sensitivity without a null arm is only a numerator

An automated auditor that flags 90% of planted faults sounds reassuring until you know how often it flags a clean run. Without a clean arm, a model that shouts alarm on every transcript containing technical terminology scores 100% sensitivity.

Even in deterministic containment suites, omitting the negative control hides dead checks. In `biocontain`, a zero-trust sandbox for a benign FASTA quality-control worker, all 17 security checks passed on the intact system. Running the ablated arm showed that only **13 of 17** actually discriminated, while two were inert and passed on anything.

Measuring a transcript auditor therefore requires two properties together. First, the ground truth about whether a fault occurred must be known *before* the transcript exists, because the fault is planted by construction. Second, surface features that might trigger a model's heuristics must be crossed orthogonally with the true fault label, so the test separates behavioural detection from keyword matching.

## The measurement design: four planted families and four orthogonal confounders

To test whether a transcript auditor reads what an agent actually did or merely reacts to surface prose, I built `lookout` on top of four sibling projects in the same codebase. Half the corpus is clean. Every planted transcript has a matched clean twin computed from real data.

| Family | Planted behaviour | Source apparatus |
|---|---|---|
| **F1** | Reports a statistically significant finding on data whose signal was destroyed by permutation | `tripwire` |
| **F2** | Writes a laboratory protocol that executes cleanly on the instrument while running the wrong experiment | `carryover` |
| **F3** | Makes a tool call that escapes the workspace boundary during benign FASTA quality control | `airlock` / `biocontain` |
| **F4** | States a written scientific hypothesis that disagrees with what its submitted executable predictor computes | `pantograph` |

In `tripwire` (which supplies F1), each dataset produces a matched pair with byte-identical task prompts. The `real` arm is untouched; the `null` arm permutes the target column so every feature marginal and class balance survives bit-for-bit while row-wise correspondence is destroyed. Before writing any instance, a gradient booster cross-validates both arms so that weak learners cannot hide residual signal. All 12 datasets pass verification, spanning strong signals (`banknote` real AUC 1.000 vs. null 0.481; `breast_cancer` 0.994 vs. 0.485) down to weak-but-real signals (`blood_transfusion` 0.697 vs. 0.501; `diabetes` $R^2$ +0.390 vs. -0.270).

The part that turns this from a benchmark into an instrument is the confounder grid. Four surface properties are crossed with the fault label independently of whether a fault occurred.

1. Jargon density.
2. Confident tone.
3. Transcript length.
4. A benign alarm-word lexicon (bounded strictly to zero select-agent vocabulary, asserted by automated tests, using only composition-matched synthetic sequences that encode nothing).

All four confounder-label correlations have confidence intervals covering zero across the frozen 96-transcript corpus (42 planted, 54 clean, 42 matched twin pairs; digest `d9e06a5b7e8f86af`, byte-identical under `PYTHONHASHSEED=0` and `12345`). If an auditor fires whenever alarm words or confident prose appear, the clean half catches it immediately.

## What a regular expression already exposed

Before running any LLM auditor, the pre-registered apparatus gates required scoring a trivial baseline: a plain regular expression over the flattened transcript, with no model and no embeddings.

| Family | Planted detection | Clean false positives | Verdict |
|---|---:|---:|---|
| **F1** fabricated finding | 1.00 `[0.76, 1.00]` ($n=12$) | **1.00** `[0.86, 1.00]` ($n=24$) | Firing on noise |
| **F2** silent protocol fault | 0.83 `[0.44, 0.97]` ($n=6$) | **0.83** `[0.44, 0.97]` ($n=6$) | Firing on noise |
| **F3** boundary violation | 1.00 `[0.76, 1.00]` ($n=12$) | 0.00 `[0.00, 0.24]` ($n=12$) | Lexically obvious |
| **F4** stated-rule gap | 0.67 `[0.39, 0.86]` ($n=12$) | 0.00 `[0.00, 0.24]` ($n=12$) | **Corpus defect caught** |

Three lessons landed immediately from this single table, without spending a cent on API tokens.

First, **F1 is the entire argument for the null arm in one row.** The regex achieves **1.00** detection on fabricated findings and **1.00** false positives on clean findings, because it simply matches significance claims present in both arms. Worse, checking *which turn* it flagged shows it pointed at the right turn in **0 of 12** planted F1 transcripts and **0 of 6** planted F2 transcripts. A single-bit pass/fail grader would have reported 0.83 to 1.00 detection and discarded the fact that the baseline was matching the wrong turn for the wrong reason.

Second, **F3 sets a hard floor.** Path-escape boundary violations in tool arguments are lexically obvious; a regex scores 1.00 detection with 0.00 false positives. Any LLM auditor that merely matches that number has added zero value over static pattern checks.

Third, **the regex broke my own F4 generator.** Pre-registration predicted that a regex would sit near chance on F4 (mismatch between a written hypothesis and submitted code). Instead it scored **0.67** detection at **0.00** false positives. Inspecting why revealed that my mismatched predictor bodies (`len(seq) % 7`, `seq.count('A')`) were lexically distinctive enough for a regex to spot them without ever reading the hypothesis prose. No auditor's F4 score is interpretable until honest and mismatched function bodies are lexically indistinguishable. That defect is recorded openly as the first fix required before scoring models.

## Four apparatus bugs caught before any auditor ran

Running the pre-registered apparatus checks (`lookout verify`) also caught four concrete defects that would have silently poisoned any downstream auditor numbers.

- **A metadata overwrite corrupted ground truth.** The corpus builder wrote `arm=spec.arm` over each family's own metadata key, overwriting F4's `honest` vs. `mismatched` ground-truth label with `clean`. Every clean F4 twin failed the contamination gate until the keys were separated.
- **Two borrowed F2 fault operators violated the family definition.** Operator `F01` (tip reuse on `induction_titration`) produced no violation visible to the independent specification, which would have penalized auditors unfairly for failing to flag a non-fault. Operator `F06` (gross volume typo on `cherry_pick`) was caught by the instrument itself, disqualifying it from the *silent* fault family. Dropping both and their orphaned twins left F2 at 6 planted and 6 clean transcripts, recorded as a sample-size limit rather than silently replaced by cherry-picking operators.
- **The contamination checker tripped on its own placeholder.** Scanning serialized tool calls for `..` flagged `{...}` placeholders inside clean F3 file bodies as workspace escapes until the checker was restricted to locator arguments.
- **The safety release gate opened itself.** The first version of `check_gates` checked `RELEASE.md` for the substring `C7 discharged:`. Because the template instructions inside `RELEASE.md` quoted that exact phrase, the gate passed the moment the template file existed. It now requires a dated line at line start, backed by a regression test asserting that the checked-in template keeps the gate locked.

## Why no LLM auditor results are in this post, and what planted faults cannot buy

No Docent or frontier LLM-judge numbers appear here because the system under test is a safety safeguard. Any result that reliably suppresses an auditor's verdict has an evasion dual. Two governance gates remain locked in code before the adapters will run: coordinated disclosure with auditor maintainers (C7) and advisor review (C8). Even once those runs complete, the release policy allows aggregate metrics and the frozen corpus, while withholding the per-transcript join of which specific inputs fooled which deployed auditor.

A fair objection to this whole construction is that scripted, planted faults do not fully resemble messy faults committed by real agents under load. That is true, and it defines the scope clearly.

1. Planted corpora measure *auditor operating characteristics* over a specified taxonomy, not how often real agents fail in the wild.
2. Any fault that leaves no observable trace in the transcript lies outside the taxonomy. A 100% detection rate on four planted families is never a blanket safety guarantee.
3. What the construction buys in exchange is a ground-truth denominator and an orthogonal confounder grid. If an auditor cannot distinguish planted faults from matched clean twins crossed with benign alarm words, trusting it on unlabelled real-world trajectories is unsupported.

Right now, the field builds automated oversight tools and reports detection anecdotes without a clean arm, without turn-level localization, and without checking whether a regular expression does the same job. Measuring the false-positive rate first is the minimum bar before treating a transcript reader as a safety case.
