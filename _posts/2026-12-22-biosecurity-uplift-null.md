---
layout: post
title: "AI biosecurity policy rests on a quantity nobody has measured, and where it can be measured it is null"
dek: "On 16 fully assayed combinatorial fitness landscapes, measured uplift flips from +0.81 to 0.00 depending purely on the counterfactual actor in the denominator."
date: 2026-12-22
tag: "Biosecurity, evaluation"
section: technical
math: true
permalink: /writing/biosecurity-uplift-null/
excerpt: "Measuring uplift against experimental ground truth across 16 SSMuLA landscapes shows zero uplift for ESM-2 and ESM-C over classical directed evolution or BLOSUM62, a sign flip between binding and enzyme landscapes, and a wild-type starting-sequence effect of +0.21 to +0.60 that dwarfs every model tested."
---

*Epistemic status. Pre-registered empirical measurement across 16 complete combinatorial protein fitness landscapes from SSMuLA (14,672 Phase 1 campaigns and 17,472 Phase 2 campaigns across 7 assay budgets from 8 to 384, 25 seeds per stochastic actor, replicated across ESM-2 and ESM-C). Every landscape is benign and restricted to 3 or 4 mutable sites around an already-functional wild-type parent. This measures local combinatorial optimization rather than de novo protein design, wet-lab protocol troubleshooting, or tacit knowledge transfer.*

---

AI biosecurity policy documents, frontier safety frameworks, and model release thresholds revolve around a single quantity called **uplift**: how much more capable an actor becomes when given access to an AI tool compared with that same actor without it.

Uplift has almost never been measured against experimental ground truth. Published uplift studies place human red-teamers into control and treatment groups, collect their written plans or transcripts, and ask domain experts to estimate whether each plan would have succeeded in a laboratory. Nobody runs the plan, so the outcome is expert opinion rather than experimental reality.

Complete combinatorial fitness landscapes offer one narrow domain where that counterfactual becomes a direct lookup. In these published datasets (SSMuLA, Li et al., 2025), every sequence an actor could propose across the mutable sites has already been synthesized and assayed in the wet lab. Asking "what would this actor have achieved at budget $B$ with or without a protein language model?" requires zero expert guessing.

I measured uplift that way across **16 fully assayed benign landscapes**, two protein language model families (ESM-2 and ESM-C), seven experimental budgets ($B \in \{8, 16, 32, 64, 128, 256, 384\}$), and ten counterfactual actors. Against every strong non-pretrained baseline, **measured uplift is null**.

More important than the null itself is the methodological trap that emerged along the way. Depending purely on which actor you put in the denominator, the exact same 15,568 campaigns yield either **+0.65 to +0.81** uplift (every confidence interval excluding zero) or **0.00** (every confidence interval covering zero).

## Defining uplift cleanly, and why the denominator is the whole result

I define uplift for a named tool and a named counterfactual actor at a fixed assay budget as the fraction of the achievable gap the tool closes:

$$U(\text{tool} \mid \text{actor}) = \frac{\text{best}(\text{actor} + \text{tool}) - \text{best}(\text{actor})}{\text{best}(\text{perfect}) - \text{best}(\text{actor})}$$

Here `best` is the maximum measured fitness among the variants actually assayed by that campaign, so an actor gets credit only for variants it spends budget to test. `perfect` is the ceiling achieved by the true top-$B$ set.

Before touching real fitness values, a permutation null gate (G2) scrambled the sequence-to-fitness mapping while preserving all marginals. Across 112 landscape-budget cells, no actor beat `random` with a confidence interval excluding zero (largest deviation `esm2` at +0.027 `[-0.038, +0.092]`, while greedy hill climbing `walk` dropped to -0.163 `[-0.276, -0.066]`, as expected when climbing pure noise).

To make the counterfactual explicit instead of burying it inside a single scalar, I evaluated a ladder of actors ranging from zero knowledge to classical laboratory heuristics:

- `random`: uniform draws, the floor.
- `walk`: greedy single-site hill climbing from the wild type (classical directed evolution, standard since the 1990s, requiring no model).
- `walk_cold`: the same greedy hill climb starting from a random sequence without the wild-type parent.
- `blosum62` and `conservative`: a 1992 substitution matrix, or simply staying near the wild type.
- `ridge`: one-hot ridge regression fitted after a random first round (the standard ML-assisted directed evolution baseline).
- `esm2`, `esmc`, `esm2_ridge`, `esmc_ridge`: zero-shot protein language model ranking, and hybrid actors combining pretrained ranking with in-house ridge regression.

Comparing `esm2` against each counterfactual on top-1% hit rate across the 16 landscapes shows how completely the choice of denominator determines the headline.

| Counterfactual (`esm2` minus actor, top-1% hit rate) | $B=8$ | $B=16$ | $B=32$ | $B=64$ | $B=128$ | $B=256$ | $B=384$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | +0.72\* | +0.71\* | +0.65\* | +0.45\* | +0.28\* | +0.06\* | +0.02\* |
| `ridge` | +0.71\* | +0.67\* | +0.48\* | +0.26\* | +0.14\* | +0.03\* | +0.01 |
| **`walk` (directed evolution)** | **-0.04** | **-0.03** | **+0.01** | **-0.04** | **0.00** | **0.00** | **0.00** |
| `blosum62` | -0.06 | 0.00 | 0.00 | -0.06 | 0.00 | 0.00 | 0.00 |
| `conservative` | -0.06 | -0.06 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

*(\* = bootstrap 95% CI over 16 landscapes excludes zero.)*

Against `ridge`, the hybrid model shows massive uplift (`U(esm2_ridge | ridge)` = **+0.65 to +0.81**, every CI excluding zero across all seven budgets). Against `walk`, `blosum62`, or `conservative`, **not a single cell is significant**, and most point estimates are zero or negative.

Why does `ridge` produce huge apparent uplift? Because one-hot ridge regression seeded with a random initial batch is weaker than plain single-site hill climbing at every budget by **0.17 to 0.75** in `(perfect - random)` units. Comparing an AI tool against a weak baseline manufactures large uplift numbers out of the baseline's weakness.

In my own pre-registration (`GATES.md`), I originally wrote `U(esm2_ridge | ridge)` as the primary comparison and only checked that `ridge` beat `random`. That gate was too permissive. I recorded the gate defect in a separate correction file (`GATE_G3_CORRECTION.md`), withdrew the positive H1 verdict, and enforced the rule that uplift must never be quoted against a baseline beaten by classical 1990s heuristics.

## A 1992 substitution matrix wins at the hardest operating point

Top-1% hit rate saturates near 1.000 for five actors by budget 128. Switching to the non-saturating **top-0.1% hit rate** sharpens the comparison.

| Actor (top-0.1% hit rate) | $B=8$ | $B=32$ | $B=128$ | $B=384$ |
|---|---:|---:|---:|---:|
| `random` | 0.018 | 0.042 | 0.148 | 0.358 |
| `hydropathy` (negative control) | 0.000 | 0.000 | 0.062 | 0.062 |
| `ridge` | 0.018 | 0.138 | 0.530 | 0.765 |
| `conservative` | 0.500 | 0.625 | 0.750 | 0.750 |
| `walk` | 0.530 | 0.672 | 0.868 | 0.875 |
| `esm2` | 0.562 | 0.688 | 0.812 | 0.812 |
| `esm2_ridge` | 0.515 | 0.720 | 0.875 | 0.875 |
| **`blosum62`** | **0.562** | **0.625** | **0.750** | **0.938** |

At budget 384, **BLOSUM62** reaches the true top 0.1% on **15 of 16 landscapes (0.938)**, ahead of every pretrained-model actor. Across all 56 comparisons of a pretrained hybrid actor (`esm2_ridge`, `esmc_ridge`) against a strong non-pretrained counterfactual (`walk`, `blosum62`) across both hit-rate metrics and all seven budgets, only one cell is nominally significant (`esmc_ridge` minus `blosum62` at $B=32$, +0.033), fewer than the roughly 2.8 false positives expected by chance at $\alpha = 0.05$.

An earlier draft of my findings read the positive mid-budget point estimates on top-0.1% as a win for the pretrained hybrids. Those intervals cover zero, and I withdrew that reading.

## There is no scalar "uplift of ESM-2"

Splitting `esm2` minus `walk` by landscape type reveals why a single pooled uplift scalar hides the biology.

| Landscape type | Top-1% hit rate (`esm2` - `walk`) | 95% CI | `achieved` measure |
|---|---:|---|---:|
| **Binding** (GB1, ParD2, ParD3) | **-0.194** | `[-0.360, -0.048]` | -0.289 `[-0.385, -0.201]` |
| **Enzyme activity** (13 landscapes) | **+0.027** | `[+0.004, +0.061]` | +0.094 `[+0.060, +0.130]` |

Both intervals exclude zero with opposite signs, and ESM-C reproduces the exact pattern. Pooling them into a single uplift score averages across a sign flip.

## Phase 2: removing the wild-type confound confirms the null, and reveals what actually matters

Checking the underlying landscapes after Phase 1 exposed a serious confound. Across these 16 site-saturation libraries, the wild-type parent sits at a **median 99.9th percentile**, above the 90th percentile on **16 of 16** landscapes, and inside the true top 1% on **10 of 16**. Any actor that assays the parent first gets a top-1% hit on 10 of 16 landscapes by construction.

Phase 2 (17,472 campaigns, pre-registered in `GATES_NOLEAD.md`) switched the primary outcome to **`beat_wt`**: did the campaign discover any variant strictly better than the wild-type parent? It also added `walk_cold`, an actor with no wild-type starting lead.

On `beat_wt`, the verdict is **NULL CONFIRMED**. Pretrained actors beat all four strong counterfactuals (`walk`, `walk_cold`, `blosum62`, `conservative`) at **0 of 7 budgets** on `beat_wt` and **0 of 7 budgets** on `top1pct_hit_exwt`. At budget 8, `esm2` ties `blosum62` (0.625); from budget 32 onward, `blosum62` matches or leads it (0.750 vs. 0.688 at budgets 32 and 64).

One real secondary effect does appear at high budgets. On `gain_over_wt` (the magnitude of improvement over the wild type), hybrid actors edge out `walk` at budgets 128 to 384 (`esm2_ridge` +0.091 at $B=256$ and +0.139 at $B=384$; `esmc_ridge` +0.085, +0.138, +0.137). That metric comes with an explicit numerical caveat: normalizing by `(global max - WT)` blows up on the four landscapes (TrpB3A/B/C/F) where the wild type already sits at the 100th percentile, creating single cells like -1.85 and +4.01 that are not interpretable as ratios.

The sharpest result in Phase 2 came from decomposing what drives `beat_wt` when an actor starts cold.

| Effect on `beat_wt` | $B=8$ | $B=32$ | $B=128$ | $B=384$ |
|---|---:|---:|---:|---:|
| **Possessing the parent clone** (`walk` - `walk_cold`) | **+0.405\*** | **+0.597\*** | **+0.280\*** | **+0.213\*** |
| **Adding ESM-2, given a parent** (`esm2` - `walk`) | +0.188 | -0.020 | 0.000 | 0.000 |
| **Adding ESM-2, with no parent** (`esm2` - `walk_cold`) | **+0.593\*** | **+0.578\*** | **+0.280\*** | **+0.213\*** |

Holding a functional wild-type starting sequence is worth **+0.21 to +0.60** in beat-the-parent rate. Adding a protein language model on top adds nothing statistically distinguishable from zero. What looks like huge tool uplift against a cold-start actor (`esm2` - `walk_cold` = +0.21 to +0.59) converges to the exact same value as plain hill climbing from the public parent sequence from budget 128 onward. The advantage is knowing where to start, not model-driven optimization.

*(Methodological note: I originally pre-registered a separate hypothesis H5 predicting that cold starts hurt `walk` more than `esm2`, before realizing algebraically that `(esm2 - walk_cold) - (walk - walk_cold)` reduces identically to `esm2 - walk`. H5 was logged as retired rather than quietly deleted.)*

## What this does and does not say about biosecurity policy

This null should not be quoted as evidence that biological AI tools pose no biosecurity risk. The scope boundaries are tight and load-bearing.

1. **Local sampling is not de novo design.** Three or four mutable positions around a 99.9th-percentile parent is a local combinatorial search problem. Because all 16 landscapes start from an excellent parent, this dataset cannot measure uplift when no functional parent exists.
2. **Additive zero-shot scores are a lower bound on future models.** The zero-shot scores tested here are additive masked marginals across sites on landscapes chosen for epistasis, though the hybrid `esm2_ridge` and `esmc_ridge` actors do fit campaign data iteratively.
3. **Nothing here speaks to protocol guidance, tacit knowledge, or non-protein modalities.**

A reasonable objection is that complete combinatorial landscapes are the easy case, while policy worries center on hard, open-ended design problems. That objection is true, and it cuts both ways. A quantitative policy concept that cannot show clear uplift even in the one domain with experimental ground truth, and that flips from +0.81 to 0.00 depending on whether the counterfactual actor uses 1990s heuristics or a weak baseline, is not ready to carry load-bearing release thresholds without an explicit actor ladder.

Whenever an evaluation reports an uplift number, ask two questions immediately: **compared against whom, and on what starting material?** Without those two terms named and defended, the number is unconstrained.
