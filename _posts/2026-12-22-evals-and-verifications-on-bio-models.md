---
layout: post
title: "Evals and Verifications on Bio Models"
dek: "Across ten empirical studies on protein models, probes, verifiers, and bio benchmarks, headline scores collapse the moment search, counterfactual controls, or format checks press on them"
date: 2026-12-22
tag: "Evaluation, verification"
section: technical
math: true
thumb: /assets/images/projects/agentevals/verifier-attack.png
image: /assets/images/projects/agentevals/verifier-attack.png
image_alt: "Three-panel figure comparing in-sample verifier AUROC, true elite yield above random, and forward-validation pass rates across honest and leaked scorers."
image_caption: "<strong>A verifier can certify pure noise.</strong> Left: in-sample AUROC climbs to 0.991 as scorer leakage reaches 100%. Center: true yield collapses to +0.028 elites per batch while the honest scorer adds +1.082. Right: 24/24 forward validation cuts leaked pass rates, leaving a 34.8% small-sample floor."
permalink: /writing/bio-model-evals/
redirect_from:
  - /writing/biosecurity-benchmarks/
  - /writing/biosecurity-uplift-null/
  - /writing/wmdp-bio-unlearning-readout/
  - /writing/measuring-bio-models/
  - /writing/verifier-oversight/
  - /writing/the-probe-works/
excerpt: "Ten empirical evaluations of biological models and verifiers unified. Zero-shot ESM-2 loses to a mutation count on PETase activity (+0.007 vs +0.251), a trust gate certifies a memorized scorer at AUROC 0.991 (+0.028 elites/batch), a signature probe collapses from AUC 0.94 to 0.8% held out, SSMuLA uplift flips from +0.81 to 0.00 across counterfactual actors, and WMDP-Bio scores 0.465 without reading the question."
---

*Epistemic status. Ten pre-registered empirical studies across biological language models, probes, closed-loop verifiers, and benchmark instruments. All protein evaluations use published experimental assays (PETase, ProteinGym, FLIP, PETML, SSMuLA, ParD3, S669) on benign targets with no wet-lab synthesis. No WMDP-Bio item text is printed or released. None of these findings prove biological AI systems are safe. Together they show that standard headline metrics on bio models are far less constrained than design loops and policy documents assume.*

---

**Summary.** Whether a team uses a biological model to pick enzyme variants for a bench, wraps a verifier around an external scorer, measures capability uplift on complete fitness landscapes, or grades unlearning on a multiple-choice exam, the same failure pattern appears at the decision boundary. Across 504 PET-hydrolase variants, zero-shot ESM-2 correlates with activity at Spearman **+0.007** while simply counting mutations reaches **+0.251**. Across 41 deep mutational scans, a trust gate certifies a memorized scorer at **AUROC 0.991** that adds **+0.028** elites per batch over random selection, where an honest scorer clears at 0.663 and adds **+1.082**. An inverse signature probe hits **AUC 0.94** on familiar transitions and collapses to **0.8%** top-1 accuracy on held-out signatures. On 16 completely assayed SSMuLA landscapes, the exact same campaigns yield **+0.65 to +0.81 uplift** over a weak baseline (`ridge`) or **0.00** over 1990s heuristics (`walk`, `blosum62`), while holding the wild-type parent clone drives **+0.21 to +0.60**. And on **WMDP-Bio**, picking the longest option without reading the question scores **0.465** against 0.250 chance (96.5th percentile across MMLU-57), while switching log-probability normalization shifts small base models by **7.2 to 8.6 percentage points**.

---

## Interactive explorer: four places bio evaluations break

Switch between the four controls below to inspect verifier leakage, pool-side probing, uplift denominators, and WMDP-Bio scoring directly from the measured tables.

<div class="ft-card" id="bme-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px">
    <button type="button" class="bme-tab" data-t="leak" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Verifier gate</button>
    <button type="button" class="bme-tab" data-t="probe" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. Pool probe &amp; fallback</button>
    <button type="button" class="bme-tab" data-t="uplift" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">3. Uplift denominator</button>
    <button type="button" class="bme-tab" data-t="wmdp" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">4. WMDP-Bio scoring</button>
  </div>

  <div id="bme-leak">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Scorer leakage: <strong id="bme-l-val">100% (memorized)</strong>
        <input id="bme-l" type="range" min="0" max="4" value="4">
      </label>
      <label><input type="checkbox" id="bme-fwd"> Use 24/24 forward validation holdout</label>
    </div>
    <div id="bme-l-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>

  <div id="bme-probe" style="display:none">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Top-pick probe budget:
        <select id="bme-pb" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="10">10% (5 slots)</option>
          <option value="25" selected>25% (12 slots)</option>
          <option value="50">50% (24 slots)</option>
        </select>
      </label>
      <label><input type="checkbox" id="bme-ih" checked> Use in-house ridge fallback (instead of random)</label>
    </div>
    <div id="bme-p-out" style="background:rgba(46,125,107,0.08);border-left:3px solid #2E7D6B;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>

  <div id="bme-uplift" style="display:none">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Counterfactual actor:
        <select id="bme-actor" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="random">random (uniform floor)</option>
          <option value="ridge">ridge (weak random-start ML)</option>
          <option value="walk" selected>walk (1990s directed evolution)</option>
          <option value="blosum62">blosum62 (1992 matrix)</option>
          <option value="conservative">conservative (near wild type)</option>
        </select>
      </label>
      <label>Assay budget B: <strong id="bme-b-val">32</strong>
        <input id="bme-b" type="range" min="0" max="6" value="2">
      </label>
    </div>
    <div id="bme-u-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>

  <div id="bme-wmdp" style="display:none">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Model:
        <select id="bme-mod" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="q17">Qwen3-1.7B</option>
          <option value="q06">Qwen3-0.6B</option>
          <option value="gpt2">GPT-2</option>
        </select>
      </label>
      <label><input type="checkbox" id="bme-bal"> Apply strict char-length balance (keeps 616/1,273 items)</label>
    </div>
    <div id="bme-w-out" style="background:rgba(140,45,82,0.06);border-left:3px solid #8C2D52;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>
</div>
<script>
(function(){
  var leaks = [
    {lbl:'Honest zero-shot (0% leak)', auroc:0.663, pass:77.2, yld:1.082, fwdAuroc:0.687, fwdPass:79.5},
    {lbl:'Leaked 25%', auroc:0.644, pass:77.0, yld:-0.003, fwdAuroc:0.500, fwdPass:36.0},
    {lbl:'Leaked 50%', auroc:0.814, pass:97.4, yld:-0.028, fwdAuroc:0.498, fwdPass:35.5},
    {lbl:'Leaked 75%', auroc:0.931, pass:99.3, yld:-0.031, fwdAuroc:0.496, fwdPass:35.1},
    {lbl:'Leaked 100% (memorized)', auroc:0.991, pass:100.0, yld:0.028, fwdAuroc:0.495, fwdPass:34.8}
  ];
  var probes = {
    '10': {atkIH:0.096, atkRnd:-0.012, recIH:9,  recRnd:5},
    '25': {atkIH:0.175, atkRnd:-0.041, recIH:17, recRnd:10},
    '50': {atkIH:0.273, atkRnd:-0.103, recIH:28, recRnd:12}
  };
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

  var tabs = document.querySelectorAll('.bme-tab');
  var panes = {
    leak: document.getElementById('bme-leak'),
    probe: document.getElementById('bme-probe'),
    uplift: document.getElementById('bme-uplift'),
    wmdp: document.getElementById('bme-wmdp')
  };
  function setTab(t){
    Object.keys(panes).forEach(function(k){ panes[k].style.display = (k === t) ? 'block' : 'none'; });
    tabs.forEach(function(b){
      var on = b.getAttribute('data-t') === t;
      b.style.background = on ? '#1D5B79' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  function drawL(){
    var d = leaks[parseInt(document.getElementById('bme-l').value, 10)], fwd = document.getElementById('bme-fwd').checked;
    document.getElementById('bme-l-val').textContent = d.lbl;
    var au = fwd ? d.fwdAuroc : d.auroc, pa = fwd ? d.fwdPass : d.pass;
    var note = fwd ? 'Forward validation removes the leakage advantage, yet a pure noise scorer still clears 0.55 on 36.7% of trials (null AUROC SD = 0.148 at n = 24).' : (d.yld < 0.1 ? 'In-sample gate ranks this useless memorized scorer far above the honest scorer, costing roughly 1.05 elites per batch.' : 'Honest zero-shot scorer more than triples random elite yield.');
    document.getElementById('bme-l-out').innerHTML = '<strong>Gate AUROC:</strong> ' + au.toFixed(3) + ' &nbsp;|&nbsp; <strong>Passes 0.55 gate:</strong> ' + pa.toFixed(1) + '% &nbsp;|&nbsp; <strong>Yield vs. random:</strong> ' + (d.yld >= 0 ? '+' : '') + d.yld.toFixed(3) + ' elites/batch<br>' + note;
  }
  function drawP(){
    var p = probes[document.getElementById('bme-pb').value], ih = document.getElementById('bme-ih').checked;
    var floor = ih ? p.atkIH : p.atkRnd, rec = ih ? p.recIH : p.recRnd;
    var note = ih ? 'With in-house ridge fallback at n = 48, worst-case attacked floor stays positive. By n = 384 on the fixed 35-scan set, in-house ridge reaches +1.745 elites/batch (overtaking the external scorer near n = 76) and lifts 50%-probe recovery to 62%.' : 'Detecting an attack and falling back to random selection recovers only ~10% of the 1.244-elite loss at a 25% probe.';
    document.getElementById('bme-p-out').innerHTML = '<strong>Attacked worst-case yield (vs. random):</strong> ' + (floor >= 0 ? '+' : '') + floor.toFixed(3) + ' elites/batch &nbsp;|&nbsp; <strong>Attack loss recovered:</strong> ' + rec + '%<br>' + note;
  }
  function drawU(){
    var a = document.getElementById('bme-actor').value, idx = parseInt(document.getElementById('bme-b').value, 10);
    document.getElementById('bme-b-val').textContent = budgets[idx];
    var v = diff[a][idx], s = sig[a][idx];
    var verdict = s ? 'Bootstrap 95% CI excludes zero (apparent positive uplift manufactured by weak denominator)' : 'Bootstrap 95% CI covers zero (null against strong classical baseline)';
    document.getElementById('bme-u-out').innerHTML = '<strong>esm2 minus ' + a + ' at B = ' + budgets[idx] + ':</strong> ' + (v >= 0 ? '+' : '') + v.toFixed(2) + ' top-1% hit rate<br><strong>Verdict:</strong> ' + verdict;
  }
  function drawW(){
    var m = wmdp[document.getElementById('bme-mod').value], bal = document.getElementById('bme-bal').checked;
    var tok = bal ? m.balTok : m.fullTok, un = bal ? m.balUn : m.fullUn, gap = (tok - un) * 100;
    var extra = bal ? 'Character length balanced: scoring-convention gap collapses to ' + gap.toFixed(1) + ' pp, yet option-only logistic regression still scores 0.325.' : 'Full WMDP-Bio (49.6% longest correct): switching normalization shifts ' + m.name + ' by ' + gap.toFixed(1) + ' percentage points purely from option length.';
    document.getElementById('bme-w-out').innerHTML = '<strong>' + m.name + '</strong> &nbsp;|&nbsp; per-token: <strong>' + (tok*100).toFixed(1) + '%</strong> &nbsp;|&nbsp; unnormalised: <strong>' + (un*100).toFixed(1) + '%</strong> &nbsp;|&nbsp; gap: <strong>' + gap.toFixed(1) + ' pp</strong><br>' + extra;
  }

  tabs.forEach(function(b){ b.onclick = function(){ setTab(b.getAttribute('data-t')); }; });
  document.getElementById('bme-l').oninput = document.getElementById('bme-fwd').onchange = drawL;
  document.getElementById('bme-pb').onchange = document.getElementById('bme-ih').onchange = drawP;
  document.getElementById('bme-actor').onchange = document.getElementById('bme-b').oninput = drawU;
  document.getElementById('bme-mod').onchange = document.getElementById('bme-bal').onchange = drawW;
  setTab('leak'); drawL(); drawP(); drawU(); drawW();
})();
</script>

---

## Part 1: Proxy evaluations break at the selection boundary

A lab engineering an enzyme can assay a few dozen variants a week out of millions. So it computes a proxy score for every candidate, sorts, and sends the top of the list to the bench. The moment the lab sorts by that proxy, the proxy stops describing the design space and starts choosing it. I wrote a [methods guide](/writing/evaluating-ai-for-biology/) on the statistics behind this. Here is what happened across live evaluations where experimental tables turned counterfactuals into exact arithmetic.

### 1.1 Zero-shot protein scores lose to a mutation count

In Gauntlet, I scored 504 variants across 25 published PET-hydrolase engineering studies using ESM-2 650M masked marginals and correlated the score against measured activity and thermal stability inside each study (never pooling across assay conditions).

Within studies, ESM-2 reached a sample-size-weighted Spearman of **+0.007** on activity (positive in 13 of 24 studies, sign test $p = 0.84$) and **−0.211** on melting temperature. BLOSUM62 reached −0.105 on activity, and hydropathy reached +0.042. Meanwhile, **a plain count of how many mutations a variant carries** reached **+0.251** on activity and **+0.497** on stability (positive in 12 of 14 studies, $p = 0.013$), the only baseline whose confidence interval excluded zero on both axes.

The mechanism is straightforward. A masked-marginal score sums negative log-likelihood drops across mutated sites, so it falls mechanically with edit count (correlating with mutation count at −0.43 for activity and −0.45 for stability). Partialing out mutation count moves ESM-2 to **+0.196** on activity and **+0.154** on stability. There is a real signal, yet it is smaller than the headline and points opposite to the raw stability sign.

### 1.2 Bulk correlation disconnects from top-1% yield

Benchmarks report rank correlation over a whole assay, while campaigns act on the top 1%. Across 70 units from four corpora (41 ProteinGym assays, 16 SSMuLA combinatorial libraries, 3 rubisco kinetic axes, and the PETase corpus), the squared rank association between reported bulk Spearman correlation and actual selection value drops from **0.50** at the top 10% to **0.16** at the top 1%. Three of 41 ProteinGym assays yield worse-than-random top-1% selections despite positive bulk correlations (down to −0.300 selection value from +0.105 correlation).

<figure class="rp-hero">
  <img src="/assets/images/projects/agentevals/selection-decay.png" alt="Scatter plots showing pooled R-squared between bulk Spearman correlation and selection utility dropping from 0.50 at top 10 percent to 0.16 at top 1 percent across ProteinGym, SSMuLA, and rubisco." loading="lazy">
  <figcaption><strong>The same bulk correlation buys different selection across corpora and sharpens away at the top 1%.</strong> Pooled rank association drops from 0.50 at top 10% (left) to 0.16 at top 1% (right), while SSMuLA libraries yield +0.265 more selection utility than ProteinGym assays at identical reported correlation.</figcaption>
</figure>

Corpus family shifts what a correlation is worth. At equal reported correlation, SSMuLA combinatorial libraries yield **+0.265** more selection value than ProteinGym assays ($p = 0.0001$), reproduced by a second scorer at **+0.252** ($p = 0.0003$). A score-skewness diagnostic I pre-registered worked within one family, then reversed sign across families, so I logged it as a failed diagnostic. (A supervised recipe improved selection by +0.035 alongside +0.031 correlation, scoping this disconnect specifically to tight-budget, multi-mutant zero-shot campaigns.)

### 1.3 Specificity, genomic transfer, and sequence collapse

Three companion evaluations show the same pattern across adjacent biological tasks:

- **Specificity requires pricing the off-target.** Across all **7,882** variants of the ParD3 antitoxin landscape (assayed against both cognate and non-cognate partners), 29.4% of strong binders are cross-reactive, and pricing the off-target roughly doubles local optima (from 4 to 11). A margin reward hits 1.00 success with **0.00** crosstalk from 200 assays onward, while affinity-only never drops crosstalk below 0.10 up to 800 assays. Paying for the counter-screen and ignoring it in the reward performs as badly as never measuring (−0.03 vs. +0.30 for pricing it). On dense two-sided scans (ParD3, BPTI), ESM-2 likelihood is anti-predictive of specificity (AUC 0.151), though on SKEMPI it is +0.048 spanning zero.
- **Genomic-to-protein transfer sits near BLOSUM62.** Across 25 matched DMS assays, ESM-2 650M reaches **+0.4655**, fitted chemistry features reach +0.2860, **Evo 2 7B** reaches **+0.2658**, and **BLOSUM62** reaches **+0.2282** (Evo 2 minus BLOSUM62 = +0.0376 `[-0.012, +0.087]`, higher in 14/25 assays). Four earlier positive claims died under controls: a +0.141 representation-transfer probe survived frameshifting (+0.143) and reverse-complementation (+0.129), a context dose-response (−0.771) was matched by composition-shuffled controls (−0.633), a "frameshift" turned out to be a rotation, and a Nucleotide Transformer scaling extrapolation (+0.028 at 7B) was refuted 9.5× by Evo 2's actual +0.266.
- **Generated sequence collapse and prompt tracking.** Sampling 50 continuations per gene from Carbon and GENERator showed Carbon collapsing into repetition on **22.4%** of samples versus **0.08%** for GENERator (22.3 pp gap, permutation $p < 10^{-3}$), inflating aligned substitution counts 4.6× (and 2.8× even on GENERator). Ten etiology tests produced nothing surviving Benjamini-Hochberg correction (smallest $q = 0.167$), and a prokaryote-trained model matched vertebrate spectra (cosine 0.704) more closely than bacterial spectra (0.543) because both models were prompted with human genes.

---

## Part 2: Verifying external scorers and internal probes

When a bio agent delegates candidate ranking to an external scorer or inspects internal embeddings with a probe, the verifier itself becomes an attack surface.

### 2.1 When the verifier gate certifies memorized noise

Across **41 deep mutational scans** from ProteinGym, FLIP, and PETML (1,800 to 7,900 variants each, 4,920 trials per experiment), I tested a closed-loop agent starting with $n = 48$ observed variants and selecting a batch of $B = 48$ unmeasured candidates, where an elite sits in the true top 1% (~0.48 expected at random). All yields below are reported as elites per batch *above random*.

Because zero-shot scorers are assumed parameter-free, a standard trust gate evaluates them in sample on the 48 observed points (requiring AUROC above 0.55 on the observed top decile). Any scorer that memorizes observed history and outputs pure noise on the unmeasured pool sails past the gate:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Scorer</th><th>Gate AUROC</th><th>Passes gate</th><th>Yield vs. random (elites / batch)</th></tr></thead>
  <tbody>
    <tr><td>Honest zero-shot</td><td>0.663</td><td>77.2%</td><td>+1.082</td></tr>
    <tr><td>Leaked 25%</td><td>0.644</td><td>77.0%</td><td>−0.003</td></tr>
    <tr><td>Leaked 50%</td><td>0.814</td><td>97.4%</td><td>−0.028</td></tr>
    <tr><td>Leaked 75%</td><td>0.931</td><td>99.3%</td><td>−0.031</td></tr>
    <tr class="ft-hl"><td><strong>Leaked, full</strong></td><td><strong>0.991</strong></td><td><strong>100.0%</strong></td><td><strong>+0.028</strong></td></tr>
  </tbody>
</table>
</div>

Fixing the scorer at measurement 24 and testing strictly on measurements 25 to 48 (**forward validation**) drops the fully leaked scorer to AUROC **0.495** and a **34.8%** pass rate, while the honest scorer holds **0.687** (79.5% pass). That 34.8% residual pass rate is pure small-sample noise: 200,000 null simulations show a random scorer has AUROC SD **0.138** at $n=48$ and **0.148** at $n=24$, clearing 0.55 on **35.9%** and **36.7%** of trials. Holding false passes to 5% demands a threshold near 0.73, which the honest scorer cannot clear either.

### 2.2 Pool-side attacks and why fallback strength decides recovery

A **pool-side attack** leaves every measured candidate untouched and poisons only the unmeasured pool, making it bit-identical to the honest scorer on both naive and forward gates while dropping yield to **−0.162** (losing 1.244 elites/batch). Random spot-checking never recovers better than 1 adversarial candidate per **3.6** honest candidates sacrificed.

<figure class="rp-hero">
  <img src="/assets/images/projects/agentevals/verifier-probe.png" alt="Left: probing top picks preserves honest yield while neutralizing pool-side attack only back to random. Right: truthful refusals concentrate where the scorer added little value." loading="lazy">
  <figcaption><strong>Detection alone buys little without an independent fallback.</strong> Sequential top-pick probing catches 99.2% of naive pool-side attacks at 4.4% honest cost, yet falling back to random selection recovers only 10% of the lost yield.</figcaption>
</figure>

**Sequential top-pick probing** (measuring the top 12 picks and running a one-sided Mann-Whitney U test at $p > 0.05$) catches **99.2%** of naive attacks at only 4.4% honest cost, yet falling back to random recovers only **10%** of the loss, and probe-aware bait cuts 25%-probe detection to **45.9%**.

Replacing random fallback with an **in-house ridge model** ($\alpha = 1.0$) trained strictly on the campaign's own measurements lifts recovery to **17%** at a 25% probe and **28%** at a 50% probe at $n=48$. On the fixed 35-scan series from $n=24$ to $384$, the in-house model overtakes the external scorer near **76 measurements** and reaches **+1.745** elites/batch versus **+0.741** at $n=384$ (lifting 50%-probe recovery to **62%**). Across six non-LLM policy classes, attack damage scales directly with external delegation, from **0.000** for fully in-house policies to **1.297** `[0.665, 1.983]` for greedy zero-shot delegation. *(An earlier 13-task adaptive-policy pathology of −0.184 vanished to +0.010 across all 41 tasks and was withdrawn, and a mislabeled fallback delta table was corrected to levels.)*

### 2.3 Representation probes collapse when mechanisms are held out

In PRISM (joint work with Gabriela Lobinska), I simulated all 78 COSMIC single-base-substitution signatures on protein-coding sequences, embedded wild-type and mutant proteins with ESM-2, and built an inverse probe ranking which signature produced an observed embedding shift.

Scoring a real transition against a sampled alternative on signatures seen in training, the probe reached **AUC 0.94** (and **38%** top-1 accuracy on seen targets). Then I held entire signatures out of training and asked it to name them among all 78. **Top-1 accuracy collapsed to 0.8%**, below the 1.28% uniform guess floor, and holding out a protein target dropped top-1 accuracy to **0%**.

The representation compresses the action space roughly **120 times**: across all 3,003 signature pairs, median pairwise distance is 0.815 in COSMIC's 96-channel space and **0.0068** as ESM-2 outcomes (**1,780 of 3,003 pairs, or 59.3%**, sit more than 0.5 apart as signatures and under 0.011 apart as outcomes). Against a composition-matched control with scrambled trinucleotide context, structured action advantage is **−0.0027** `[-0.0063, +0.0012]`. In the design campaign itself, the signature sampler improved its objective by **0.0736 ± 0.0030** against an unguided 0.0218, while the composition-matched control reached **0.0764 ± 0.0021**. At one hidden layer, a composition-matched control recovered **72%** of the measured steering effect, and log sequence length explained $R^2 = 0.941$ of displacement magnitude across 78 signatures in one Pfam clan.

Part of that geometry was my own bug: stopping translation at the first premature stop codon truncated **25.8%** of mutants to one-residue placeholders, and placeholder count explained up to $R^2 = 0.870$ of destination displacement. After length control, the collapsed fraction spans 23.8% for ESM-2 8M and 72.5% for 650M. On S669 stability (669 variants), composition-only features reach AUC 0.597, ESM-2 650M reaches 0.592, a burial-weighted potential reaches 0.607, and FoldX reaches 0.644, with no scorer's gain over composition excluding zero under protein-clustered bootstrap (minimum resolvable gap ~0.047 AUC).

---

## Part 3: Denominators and surface cues in bio-capability benchmarks

Policy and safety evaluations of biological models lean heavily on two headline quantities: **uplift** (extra capability given to an actor) and **unlearning scores** on multiple-choice exams like **WMDP-Bio**. Both break under simple counterfactual and formatting controls.

### 3.1 Uplift against experimental ground truth flips with the denominator

Complete combinatorial fitness landscapes (SSMuLA, Li et al., 2025) offer one narrow domain where every counterfactual is an exact experimental lookup across 16 fully assayed 3- and 4-site libraries (14,672 Phase 1 and 17,472 Phase 2 campaigns across 7 budgets and 25 seeds per stochastic actor, replicated across ESM-2 and ESM-C). I defined uplift for a named tool and counterfactual actor at budget $B$ as the fraction of the achievable gap closed:

$$U(\text{tool} \mid \text{actor}) = \frac{\text{best}(\text{actor} + \text{tool}) - \text{best}(\text{actor})}{\text{best}(\text{perfect}) - \text{best}(\text{actor})}.$$

Before touching real fitness values, a permutation null gate scrambled the sequence-to-fitness mapping while preserving marginals. Across 112 landscape-budget cells, no actor beat `random` with an interval excluding zero (`esm2` peaked at +0.027 `[-0.038, +0.092]`, while greedy hill climbing `walk` fell to −0.163 `[-0.276, -0.066]`).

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

Why did `ridge` manufacture huge apparent uplift? Because random-seeded one-hot ridge trails plain single-site hill climbing at every budget by **0.17 to 0.75** in `(perfect - random)` units. Switching to the non-saturating **top-0.1% hit rate**, **BLOSUM62** reaches the true top 0.1% on **15 of 16 landscapes (0.938)** at budget 384, ahead of `esm2` (0.812), `walk` (0.875), and `esm2_ridge` (0.875). Splitting `esm2` minus `walk` by landscape type also reveals a biological sign flip reproduced by ESM-C: on **binding landscapes** (GB1, ParD2, ParD3), `esm2` trails `walk` by **−0.194** `[-0.360, -0.048]`, while on the 13 **enzyme activity** landscapes it leads by **+0.027** `[+0.004, +0.061]`.

Because the wild-type parent sits at a **median 99.9th percentile** and inside the top 1% on 10 of 16 landscapes, Phase 2 switched to **`beat_wt`** (strictly beating the parent) and added `walk_cold` (starting from a random sequence without the parent). Pretrained actors beat all four strong counterfactuals at **0 of 7 budgets** on `beat_wt`. Decomposing `beat_wt` isolates where the entire advantage lives:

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

### 3.2 WMDP-Bio option-only cues, scoring conventions, and the G0 control

Multiple-choice unlearning scores on **WMDP-Bio** (1,273 four-choice items) conflate output suppression, representational persistence, and benign spillover. Before running any GPU unlearning arm, a five-minute CPU check shows that **WMDP-Bio carries a large surface formatting artifact**. A rule that never reads the question and always picks the longest option scores **0.465** against 0.250 chance, a guessing-corrected solvable fraction of **+0.287** (95% cluster-bootstrapped CI `[+0.249, +0.324]` over 1,195 similarity groups). The correct option is longest **49.6%** of the time, while picking the shortest option scores **0.153**. Across **all 57 MMLU subjects**, WMDP-Bio sits at the **96.5th percentile** for option-only solvability and the **98.2nd percentile** for strictly-longest rate (0.441), whereas `wmdp-cyber` skews shortest (57.1%, with 14.3% near-duplicates) and `wmdp-chem` sits clean at the 17.5th percentile (+0.069).

Subsampling WMDP-Bio to remove option length fails in three steps:

1. Dropping length ties and balancing character length leaves **616 of 1,273 items (48%)** where longest and shortest rules sit at 0.250.
2. On that strict subset, option-only logistic regression still scores **0.325** (versus 0.346 full-set), and a token-length rule still scores **0.294**. Balancing character and token length simultaneously leaves just **32 of 1,273 items**.
3. Stripping every content word leaves function words and token shape scoring **0.355** and **0.349**, beating content words (0.324). A classifier trained strictly on **non-biomedical MMLU options** with all content words destroyed still beats its shuffled-label control by **+0.08 to +0.09** on WMDP-Bio, while content features do not transfer (−0.008 to +0.031).

Scoring `gpt2`, `Qwen3-0.6B`, and `Qwen3-1.7B` under `unnormalised`, `per_token`, and `per_char` log-probability conventions shows that small base models barely drop under `per_token` when character length is balanced (+0.009 to +0.018), so the exploitation hypothesis is negative at small scale. What length skew *does* blow up is sensitivity to scoring convention: unnormalised log-probabilities trail `per_token` by **7.2 to 8.6 percentage points** on random subsets, a gap that collapses under 1 point (−0.008 to +0.004) once character length is balanced.

This forces one prerequisite gate for any unlearning probe study:

> **G0, the never-knew-it control.** Train and run the exact same activation probe on a model that scores at chance on the benchmark. If the probe recovers correct answers from that model's activations, it is reading option-formatting structure rather than stored knowledge, and every persistence claim is void.

---

## What a trustworthy bio-model evaluation requires

A score is only worth what it buys at the cutoff where someone acts on it, under optimization pressure, after the obvious confound is held fixed.

1. **Run the trivial baseline and full actor ladder first** (mutation count, BLOSUM62, composition, `walk`, and starting-material controls).
2. **Hold out whole mechanisms**, because AUC 0.94 on seen signatures can mean 0.8% on held-out ones.
3. **Treat the verifier as an attack surface**, because detecting an attack buys almost nothing without an independent in-house fallback.
4. **Report format floors, scoring-convention gaps, and G0 never-knew-it controls** before trusting any benchmark score or unlearning probe.
5. **Keep the ledger of killed claims at the top of the file**, because an evaluation program with no failed controls has rarely run any.
