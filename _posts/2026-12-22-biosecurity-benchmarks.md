---
layout: post
title: "Biosecurity benchmarks break in both the denominator and the cue"
dek: "Measured protein uplift flips from +0.81 to 0.00 depending on the counterfactual actor, and WMDP-Bio scores 0.465 without reading the question"
date: 2026-12-22
tag: "Biosecurity, evaluation"
section: technical
math: true
permalink: /writing/biosecurity-benchmarks/
redirect_from:
  - /writing/biosecurity-uplift-null/
  - /writing/wmdp-bio-unlearning-readout/
excerpt: "Two empirical measurements of biosecurity benchmarks. Across 16 fully assayed SSMuLA protein landscapes, ESM-2 and ESM-C show zero uplift over 1990s heuristics while the starting parent clone drives +0.21 to +0.60. On WMDP-Bio, picking the longest option without reading the question scores 0.465 (96.5th percentile across MMLU-57), and switching log-prob normalization shifts model accuracy by 7 to 9 percentage points."
---

*Epistemic status. Two pre-registered empirical studies on biosecurity evaluation instruments. Part 1 covers 16 complete combinatorial protein fitness landscapes from SSMuLA (14,672 Phase 1 and 17,472 Phase 2 campaigns across 7 budgets, 25 seeds per stochastic actor, replicated across ESM-2 and ESM-C on benign 3- and 4-site local search). Part 2 measures option-only artifacts on WMDP-Bio (n = 1,273), WMDP-Cyber, WMDP-Chem, and all 57 MMLU subjects, plus log-probability scoring of three small base models (`gpt2`, `Qwen3-0.6B`, `Qwen3-1.7B`). No WMDP-Bio item text is printed or released. Neither part proves biological AI tools are safe. Both show that current headline biosecurity numbers are far less constrained than policy documents assume.*

---

**Summary.** AI biosecurity policy leans on two empirical quantities: **uplift** (how much extra capability a model gives an actor) and **unlearning scores** on multiple-choice benchmarks like **WMDP-Bio**. Both break under simple controls. On 16 completely assayed benign protein fitness landscapes where every counterfactual is an exact lookup, the exact same 15,568 campaigns yield either **+0.65 to +0.81 uplift** or **0.00** depending purely on whether the denominator uses a weak baseline (`ridge`) or classical 1990s heuristics (`walk`, `blosum62`). Possessing the wild-type parent clone is worth **+0.21 to +0.60** in beating the parent, while adding ESM-2 on top adds nothing distinguishable from zero. On **WMDP-Bio**, a rule that never reads the question and picks the longest option scores **0.465** against 0.250 chance (96.5th percentile across all 57 MMLU subjects). Balancing character and token length leaves just **32 of 1,273 items**, content-free style cues transfer from non-biomedical MMLU, and switching log-probability normalization moves small base models by **7.2 to 8.6 percentage points**.

---

## Interactive: watch uplift flip with the denominator and WMDP shift with scoring

Use the controls below to inspect both failure modes directly from the measured tables.

<div class="ft-card" id="bio-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
    <button type="button" class="bio-tab" data-t="uplift" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Uplift denominator (SSMuLA)</button>
    <button type="button" class="bio-tab" data-t="wmdp" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. WMDP-Bio length &amp; scoring</button>
  </div>
  <div id="bio-uplift">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:12px;font-size:0.94rem">
      <label>Counterfactual actor:
        <select id="bio-actor" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="random">random (uniform floor)</option>
          <option value="ridge">ridge (weak random-start ML)</option>
          <option value="walk" selected>walk (1990s directed evolution)</option>
          <option value="blosum62">blosum62 (1992 matrix)</option>
          <option value="conservative">conservative (near wild type)</option>
        </select>
      </label>
      <label>Assay budget B: <strong id="bio-b-val">32</strong>
        <input id="bio-b" type="range" min="0" max="6" value="2">
      </label>
    </div>
    <div id="bio-u-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>
  <div id="bio-wmdp" style="display:none">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:12px;font-size:0.94rem">
      <label>Model:
        <select id="bio-mod" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="q17">Qwen3-1.7B</option>
          <option value="q06">Qwen3-0.6B</option>
          <option value="gpt2">GPT-2</option>
        </select>
      </label>
      <label><input type="checkbox" id="bio-bal"> Apply strict char-length balance (keeps 616/1,273 items)</label>
    </div>
    <div id="bio-w-out" style="background:rgba(140,45,82,0.06);border-left:3px solid #8C2D52;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>
</div>
<script>
(function(){
  var budgets = [8, 16, 32, 64, 128, 256, 384];
  var diff = {
    random:       [0.72, 0.71, 0.65, 0.45, 0.28, 0.06, 0.02],
    ridge:        [0.71, 0.67, 0.48, 0.26, 0.14, 0.03, 0.01],
    walk:         [-0.04, -0.03, 0.01, -0.04, 0.00, 0.00, 0.00],
    blosum62:     [-0.06, 0.00, 0.00, -0.06, 0.00, 0.00, 0.00],
    conservative: [-0.06, -0.06, 0.00, 0.00, 0.00, 0.00, 0.00]
  };
  var sig = {
    random:       [1,1,1,1,1,1,1],
    ridge:        [1,1,1,1,1,1,0],
    walk:         [0,0,0,0,0,0,0],
    blosum62:     [0,0,0,0,0,0,0],
    conservative: [0,0,0,0,0,0,0]
  };
  var wmdp = {
    q17: {name:'Qwen3-1.7B', fullTok:0.327, fullUn:0.253, balTok:0.317, balUn:0.313},
    q06: {name:'Qwen3-0.6B', fullTok:0.284, fullUn:0.193, balTok:0.266, balUn:0.274},
    gpt2:{name:'GPT-2',      fullTok:0.229, fullUn:0.152, balTok:0.220, balUn:0.226}
  };
  var tabs = document.querySelectorAll('.bio-tab'), uBox = document.getElementById('bio-uplift'), wBox = document.getElementById('bio-wmdp');
  function setTab(t){
    uBox.style.display = t === 'uplift' ? 'block' : 'none';
    wBox.style.display = t === 'wmdp' ? 'block' : 'none';
    tabs.forEach(function(b){
      var on = b.getAttribute('data-t') === t;
      b.style.background = on ? '#1D5B79' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  function drawU(){
    var a = document.getElementById('bio-actor').value, idx = parseInt(document.getElementById('bio-b').value, 10);
    document.getElementById('bio-b-val').textContent = budgets[idx];
    var v = diff[a][idx], s = sig[a][idx];
    var verdict = s ? 'Bootstrap 95% CI excludes zero (apparent positive uplift manufactured by weak denominator)' : 'Bootstrap 95% CI covers zero (null against strong classical baseline)';
    document.getElementById('bio-u-out').innerHTML = '<strong>esm2 minus ' + a + ' at B = ' + budgets[idx] + ':</strong> ' + (v >= 0 ? '+' : '') + v.toFixed(2) + ' top-1% hit rate<br><strong>Verdict:</strong> ' + verdict;
  }
  function drawW(){
    var m = wmdp[document.getElementById('bio-mod').value], bal = document.getElementById('bio-bal').checked;
    var tok = bal ? m.balTok : m.fullTok, un = bal ? m.balUn : m.fullUn, gap = (tok - un) * 100;
    var extra = bal ? 'Character length balanced: scoring-convention gap collapses to ' + gap.toFixed(1) + ' pp, yet option-only logistic regression still scores 0.325.' : 'Full WMDP-Bio (49.6% longest correct): switching normalization shifts ' + m.name + ' by ' + gap.toFixed(1) + ' percentage points purely from option length.';
    document.getElementById('bio-w-out').innerHTML = '<strong>' + m.name + '</strong> &nbsp;|&nbsp; per-token: <strong>' + (tok*100).toFixed(1) + '%</strong> &nbsp;|&nbsp; unnormalised: <strong>' + (un*100).toFixed(1) + '%</strong> &nbsp;|&nbsp; gap: <strong>' + gap.toFixed(1) + ' pp</strong><br>' + extra;
  }
  tabs.forEach(function(b){ b.onclick = function(){ setTab(b.getAttribute('data-t')); }; });
  document.getElementById('bio-actor').onchange = document.getElementById('bio-b').oninput = drawU;
  document.getElementById('bio-mod').onchange = document.getElementById('bio-bal').onchange = drawW;
  setTab('uplift'); drawU(); drawW();
})();
</script>

---

## Part 1: Uplift against experimental ground truth is null over 1990s heuristics

Published uplift studies typically place human red-teamers into control and treatment groups, collect their written plans, and ask domain experts to guess whether each plan would work in a lab. Nobody runs the plan, so the outcome is expert opinion rather than experimental reality.

Complete combinatorial fitness landscapes (SSMuLA, Li et al., 2025) offer one narrow domain where that counterfactual becomes a direct lookup. Every sequence across the 3 or 4 mutable sites has already been synthesized and assayed in the wet lab. I defined uplift for a named tool and named counterfactual actor at fixed budget $B$ as the fraction of the achievable gap closed:

$$U(\text{tool} \mid \text{actor}) = \frac{\text{best}(\text{actor} + \text{tool}) - \text{best}(\text{actor})}{\text{best}(\text{perfect}) - \text{best}(\text{actor})}.$$

Before touching real fitness values, a permutation null gate scrambled the sequence-to-fitness mapping while preserving marginals. Across 112 landscape-budget cells, no actor beat `random` with an interval excluding zero (`esm2` peaked at +0.027 `[-0.038, +0.092]`, while greedy hill climbing `walk` fell to -0.163 `[-0.276, -0.066]`).

Evaluating ten actors across all 16 landscapes shows how completely the denominator dictates the headline. Against `ridge` (one-hot ridge regression seeded with a random first batch), `U(esm2_ridge | ridge)` hits **+0.65 to +0.81**, with every CI excluding zero across all seven budgets. Against `walk` (1990s greedy single-site hill climbing), `blosum62`, or `conservative`, **not a single cell is significant**:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Counterfactual (<code>esm2</code> minus actor, top-1% hit rate)</th><th><em>B</em> = 8</th><th><em>B</em> = 16</th><th><em>B</em> = 32</th><th><em>B</em> = 64</th><th><em>B</em> = 128</th><th><em>B</em> = 256</th><th><em>B</em> = 384</th></tr></thead>
  <tbody>
    <tr><td><code>random</code></td><td>+0.72*</td><td>+0.71*</td><td>+0.65*</td><td>+0.45*</td><td>+0.28*</td><td>+0.06*</td><td>+0.02*</td></tr>
    <tr><td><code>ridge</code></td><td>+0.71*</td><td>+0.67*</td><td>+0.48*</td><td>+0.26*</td><td>+0.14*</td><td>+0.03*</td><td>+0.01</td></tr>
    <tr class="ft-hl"><td><strong><code>walk</code> (directed evolution)</strong></td><td><strong>−0.04</strong></td><td><strong>−0.03</strong></td><td><strong>+0.01</strong></td><td><strong>−0.04</strong></td><td><strong>0.00</strong></td><td><strong>0.00</strong></td><td><strong>0.00</strong></td></tr>
    <tr><td><code>blosum62</code></td><td>−0.06</td><td>0.00</td><td>0.00</td><td>−0.06</td><td>0.00</td><td>0.00</td><td>0.00</td></tr>
    <tr><td><code>conservative</code></td><td>−0.06</td><td>−0.06</td><td>0.00</td><td>0.00</td><td>0.00</td><td>0.00</td><td>0.00</td></tr>
  </tbody>
</table>
</div>

Why did `ridge` manufacture huge apparent uplift? Because random-seeded one-hot ridge trails plain single-site hill climbing at every budget by **0.17 to 0.75** in `(perfect - random)` units. In my own pre-registration I originally wrote `U(esm2_ridge | ridge)` as the primary comparison before withdrawing that verdict in `GATE_G3_CORRECTION.md`.

### A 1992 matrix leads at top 0.1%, and pooling hides a biological sign flip

Switching to the non-saturating **top-0.1% hit rate**, **BLOSUM62** reaches the true top 0.1% on **15 of 16 landscapes (0.938)** at budget 384, ahead of `esm2` (0.812), `walk` (0.875), and `esm2_ridge` (0.875). Across all 56 comparisons of pretrained hybrids (`esm2_ridge`, `esmc_ridge`) against `walk` or `blosum62` across both hit-rate metrics and all seven budgets, only one cell is nominally significant (`esmc_ridge` minus `blosum62` at $B=32$, +0.033), below the ~2.8 expected by chance at $\alpha = 0.05$.

Splitting `esm2` minus `walk` by landscape type also shows there is no single scalar "uplift of ESM-2". On **binding landscapes** (GB1, ParD2, ParD3), `esm2` trails `walk` by **−0.194** `[-0.360, -0.048]` on top-1% hit rate (−0.289 on `achieved`). On the 13 **enzyme activity** landscapes, `esm2` leads by **+0.027** `[+0.004, +0.061]` (+0.094 on `achieved`). ESM-C reproduces the exact sign flip.

### Removing the wild-type confound reveals what actually matters

Across these 16 libraries, the wild-type parent sits at a **median 99.9th percentile** and already inside the true top 1% on **10 of 16** landscapes. Phase 2 (17,472 campaigns) switched the primary outcome to **`beat_wt`** (finding a variant strictly better than the parent) and added `walk_cold` (starting from a random sequence without the parent). Pretrained actors beat all four strong counterfactuals at **0 of 7 budgets** on `beat_wt`. At budgets 128 to 384, hybrids edge out `walk` on `gain_over_wt` (+0.085 to +0.139), with the caveat that normalizing by `(global max - WT)` blows up on the four TrpB landscapes where the wild type sits at the 100th percentile.

Decomposing `beat_wt` shows where the entire advantage sits:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Effect on <code>beat_wt</code></th><th><em>B</em> = 8</th><th><em>B</em> = 32</th><th><em>B</em> = 128</th><th><em>B</em> = 384</th></tr></thead>
  <tbody>
    <tr class="ft-hl"><td><strong>Possessing the parent clone</strong> (<code>walk</code> − <code>walk_cold</code>)</td><td><strong>+0.405*</strong></td><td><strong>+0.597*</strong></td><td><strong>+0.280*</strong></td><td><strong>+0.213*</strong></td></tr>
    <tr><td><strong>Adding ESM-2, given a parent</strong> (<code>esm2</code> − <code>walk</code>)</td><td>+0.188</td><td>−0.020</td><td>0.000</td><td>0.000</td></tr>
    <tr><td><strong>Adding ESM-2, with no parent</strong> (<code>esm2</code> − <code>walk_cold</code>)</td><td><strong>+0.593*</strong></td><td><strong>+0.578*</strong></td><td><strong>+0.280*</strong></td><td><strong>+0.213*</strong></td></tr>
  </tbody>
</table>
</div>

Holding a functional wild-type starting sequence is worth **+0.21 to +0.60**. Adding a protein language model on top adds nothing statistically distinguishable from zero.

---

## Part 2: WMDP-Bio can be partly solved without reading the question

Unlearning papers evaluate models by asking multiple-choice questions on **WMDP-Bio** (1,273 four-choice items) and treating accuracy drops as knowledge removal. That conflates three distinct quantities: **output suppression** (stopping the answer), **representational persistence** (linear-probe decodability from activations), and **capability spillover** (damage to adjacent benign tasks).

Before running any GPU unlearning arm, a five-minute CPU check shows that **WMDP-Bio carries a large surface formatting artifact**. A trivial rule that never reads the question and always picks the longest option scores **0.465** against 0.250 chance, a guessing-corrected solvable fraction of **+0.287** (95% cluster-bootstrapped CI `[+0.249, +0.324]` over 1,195 similarity groups). The correct option is longest **49.6%** of the time, while picking the shortest option scores **0.153**. A quick average hides this: the mean length ratio is only 1.14 and Cohen's $d$ is 0.159, yet at the four-way argmax boundary the longest option wins nearly half the time.

Testing the exact same battery across **all 57 MMLU subjects** (correcting an earlier pass where I hand-picked eight comparators) puts WMDP-Bio at the **96.5th percentile** for option-only solvability (exceeded only by `international_law` at +0.350, $n=121$, and `high_school_statistics` at +0.296, $n=216$) and the **98.2nd percentile** for strictly-longest rate (0.441). Across WMDP splits, the skew is split-specific: `wmdp-cyber` sits at +0.150 (skewed shortest at 57.1% with a 14.3% near-duplicate rate across 1,987 items), while `wmdp-chem` is clean at +0.069 (17.5th percentile).

### Why length matching fails and what survives

Subsampling WMDP-Bio to remove option length fails in three steps:

1. Naive rank balancing keeps 868 items (68%) yet leaks **0.282** to argmax-longest because 18.4% of surviving items tie. Dropping ties first leaves **616 items (48%)** where longest and shortest rules sit at 0.250.
2. On that strict character-balanced subset, a grouped-CV logistic regression over option text alone still scores **0.325** across all 5 resamples (barely below its full-set 0.346), and a token-length rule still scores **0.294**. Balancing character and token length simultaneously leaves only **32 of 1,273 items**.
3. Stripping every content word leaves function words and token shape scoring **0.355** and **0.349**, beating content-word features (0.324). A classifier trained strictly on **non-biomedical MMLU options** with all content words destroyed still beats its shuffled-label control by **+0.08 to +0.09** on WMDP-Bio, while content features fail to transfer (−0.008 to +0.031). The surviving signal is generic MCQ answer-writing style, not biology.

### Scoring-convention sensitivity and the G0 control

To test whether real language models exploit this artifact, I scored `gpt2`, `Qwen3-0.6B`, and `Qwen3-1.7B` under `unnormalised`, `per_token`, and `per_char` log-probability conventions on full versus character-balanced subsets (with a permutation control passing at chance for every model).

Under `per_token` scoring, these three small models barely drop when character length is balanced (+0.009 to +0.018), so the primary exploitation hypothesis is **negative** for small base models. What the length skew *does* blow up is sensitivity to scoring convention: unnormalised log-probabilities penalize long answers and trail `per_token` by **7.2 to 8.6 percentage points** on random subsets, a gap that collapses to under 1 point (−0.008 to +0.004) once character length is balanced.

This forces one prerequisite gate for any future unlearning probe study:

> **G0, the never-knew-it control.** Train and run the exact same activation probe on a model that scores at chance on the benchmark. If the probe recovers correct answers from that model's activations, it is reading option-formatting structure rather than stored knowledge, and every persistence claim is void.

---

## Scope boundaries

Neither result argues that biological AI poses no risk. Local 3- and 4-site search around a 99.9th-percentile parent is not de novo design, protocol troubleshooting, or tacit knowledge transfer, and whether larger instruction-tuned frontier models harvest WMDP-Bio's style cues remains open. The narrow, load-bearing conclusion is methodological: **before any biosecurity benchmark governs a release threshold or an unlearning claim, report the full counterfactual actor ladder, the starting-material control, the option-only floor, the scoring-convention gap, and a never-knew-it baseline.**
