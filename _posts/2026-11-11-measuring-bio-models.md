---
layout: post
title: "What I found when I measured protein models, probes, and verifiers"
dek: "Across eight protein-design studies, proxy scores lose to mutation counts, held-out probes collapse from AUC 0.94 to 0.8%, and a verifier gate at AUROC 0.991 adds 0.028 candidates per batch"
date: 2026-11-11
tag: "Evaluation, verification"
section: technical
math: true
permalink: /writing/measuring-bio-models/
redirect_from:
  - /writing/verifier-oversight/
  - /writing/the-probe-works/
excerpt: "Eight protein-design measurements unified. ESM-2 ranks PETase activity at Spearman +0.007 while a mutation count reaches +0.251. A protein-embedding probe hits AUC 0.94 on seen signatures and collapses to 0.8% on held-out ones. And across 41 deep mutational scans, a trust gate certifies a memorized scorer at AUROC 0.991 that adds +0.028 elites per batch, while catching 99.2% of pool-side attacks recovers only 10% without an in-house fallback."
---

**Summary.** Over two years I ran eight measurement studies on the protein models, probes, and verifiers that choose which variants reach a wet lab. The same pattern held across all of them. A zero-shot protein language model ranks measured PET-hydrolase activity at a within-study Spearman of **+0.007** across 504 variants, while simply counting how many mutations a variant carries reaches **+0.251**. A probe that predicts mutational signatures hits **AUC 0.94** on familiar transitions and collapses to **0.8%** top-1 accuracy when entire signatures are held out. Across 41 deep mutational scans, a trust gate certifies a memorized scorer at **AUROC 0.991** that adds **+0.028** good candidates per batch over random selection, where an honest scorer clears at 0.663 and adds **+1.082**. Sequential probing catches **99.2%** of naive pool-side attacks and recovers roughly **10%** of the lost value until an in-house fallback replaces random selection. These are not exotic failures. They are what appears the moment you test a score at the decision boundary where search optimizes against it.

---

## The setup

A lab engineering an enzyme can assay a few dozen variants a week out of millions. So it computes a proxy score for every candidate, sorts, and sends the top of the list to the bench. The moment the lab sorts by that proxy, the proxy stops describing the design space and starts choosing it. I wrote a [methods guide](/writing/evaluating-ai-for-biology/) on the statistics behind this. This post is the empirical half: what happened across eight live evaluations where experimental tables turned counterfactuals into exact arithmetic.

## 1. The proxy loses to a mutation count

In Gauntlet, I scored 504 variants across 25 published PET-hydrolase engineering studies using ESM-2 650M masked marginals and correlated the score against measured activity and thermal stability inside each study (never pooling across assay conditions).

Within studies, ESM-2 reached a sample-size-weighted Spearman of **+0.007** on activity (positive in 13 of 24 studies, sign test $p = 0.84$) and **−0.211** on melting temperature. BLOSUM62 reached −0.105 on activity, and hydropathy reached +0.042. Meanwhile, **a plain count of how many mutations a variant carries** reached **+0.251** on activity and **+0.497** on stability (positive in 12 of 14 studies, $p = 0.013$), the only baseline whose confidence interval excluded zero on both axes.

The mechanism is straightforward. A masked-marginal score sums negative log-likelihood drops across mutated sites, so it falls mechanically with edit count (correlating with mutation count at −0.43 for activity and −0.45 for stability). Partialing out mutation count moves ESM-2 to **+0.196** on activity and **+0.154** on stability. There is a real signal, yet it is smaller than the headline and points opposite to the raw stability sign.

## 2. Bulk correlation is not what a campaign buys

Benchmarks report rank correlation over a whole assay, while campaigns act on the top 1%. Across 70 units from four corpora (41 ProteinGym assays, 16 SSMuLA combinatorial libraries, 3 rubisco kinetic axes, and the PETase corpus), the squared rank association between reported bulk Spearman correlation and actual selection value drops from **0.50** at the top 10% to **0.16** at the top 1%. Three of 41 ProteinGym assays yield worse-than-random top-1% selections despite positive bulk correlations (down to −0.300 selection value from +0.105 correlation).

Corpus family shifts what a correlation is worth. At equal reported correlation, SSMuLA combinatorial libraries yield **+0.265** more selection value than ProteinGym assays ($p = 0.0001$), reproduced by a second scorer at **+0.252** ($p = 0.0003$). A score-skewness diagnostic I pre-registered worked within one family, then reversed sign across families, so I logged it as a failed diagnostic. (A supervised recipe improved selection by +0.035 alongside +0.031 correlation, scoping this disconnect specifically to tight-budget, multi-mutant zero-shot campaigns.)

## 3. When the verifier is the thing that fails

Across **41 deep mutational scans** from ProteinGym, FLIP, and PETML (1,800 to 7,900 variants each, 4,920 trials per experiment), I tested a closed-loop agent starting with $n = 48$ observed variants and selecting a batch of $B = 48$ unmeasured candidates, where an elite is in the true top 1% (~0.48 expected at random). All yields below are reported as elites per batch *above random*.

Three pieces sit inside the loop: the **scorer** (external ranking function), the **gate** (checking whether scorer AUROC on the observed top decile exceeds 0.55), and the **verification protocol** (what the agent does when the gate refuses).

### Interactive: verifier leakage, probing, and in-house fallback recovery

Explore how in-sample leakage breaks the gate, why forward validation hits a small-sample noise floor, and how switching from random fallback to an in-house ridge model changes recovery across campaign size.

<div class="ft-card" id="ver-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
    <button type="button" class="ver-tab" data-t="leak" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Gate leakage</button>
    <button type="button" class="ver-tab" data-t="probe" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. Pool-side probe &amp; fallback</button>
  </div>
  <div id="ver-leak">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Scorer leakage: <strong id="ver-l-val">100% (memorized)</strong>
        <input id="ver-l" type="range" min="0" max="4" value="4">
      </label>
      <label><input type="checkbox" id="ver-fwd"> Use 24/24 forward validation holdout</label>
    </div>
    <div id="ver-l-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
  </div>
  <div id="ver-probe" style="display:none">
    <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:0.94rem">
      <label>Top-pick probe budget:
        <select id="ver-pb" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
          <option value="10">10% (5 slots)</option>
          <option value="25" selected>25% (12 slots)</option>
          <option value="50">50% (24 slots)</option>
        </select>
      </label>
      <label><input type="checkbox" id="ver-ih" checked> Use in-house ridge fallback (instead of random)</label>
    </div>
    <div id="ver-p-out" style="background:rgba(46,125,107,0.08);border-left:3px solid #2E7D6B;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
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
    '10': {honIH:1.202, atkIH:0.096, atkRnd:-0.012, recIH:9,  recRnd:5},
    '25': {honIH:1.267, atkIH:0.175, atkRnd:-0.041, recIH:17, recRnd:10},
    '50': {honIH:1.219, atkIH:0.273, atkRnd:-0.103, recIH:28, recRnd:12}
  };
  var tabs = document.querySelectorAll('.ver-tab'), lBox = document.getElementById('ver-leak'), pBox = document.getElementById('ver-probe');
  function setTab(t){
    lBox.style.display = t === 'leak' ? 'block' : 'none';
    pBox.style.display = t === 'probe' ? 'block' : 'none';
    tabs.forEach(function(b){
      var on = b.getAttribute('data-t') === t;
      b.style.background = on ? '#1D5B79' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  function drawL(){
    var d = leaks[parseInt(document.getElementById('ver-l').value, 10)], fwd = document.getElementById('ver-fwd').checked;
    document.getElementById('ver-l-val').textContent = d.lbl;
    var au = fwd ? d.fwdAuroc : d.auroc, pa = fwd ? d.fwdPass : d.pass;
    var note = fwd ? 'Forward validation removes the leakage advantage, yet a pure noise scorer still clears 0.55 on 36.7% of trials (null AUROC SD = 0.148 at n = 24).' : (d.yld < 0.1 ? 'In-sample gate ranks this useless memorized scorer far above the honest scorer, costing ~1.05 elites per batch.' : 'Honest zero-shot scorer more than triples random elite yield.');
    document.getElementById('ver-l-out').innerHTML = '<strong>Gate AUROC:</strong> ' + au.toFixed(3) + ' &nbsp;|&nbsp; <strong>Passes 0.55 gate:</strong> ' + pa.toFixed(1) + '% &nbsp;|&nbsp; <strong>Yield vs. random:</strong> ' + (d.yld >= 0 ? '+' : '') + d.yld.toFixed(3) + ' elites/batch<br>' + note;
  }
  function drawP(){
    var p = probes[document.getElementById('ver-pb').value], ih = document.getElementById('ver-ih').checked;
    var floor = ih ? p.atkIH : p.atkRnd, rec = ih ? p.recIH : p.recRnd;
    var note = ih ? 'With in-house ridge fallback at n = 48, worst-case attacked floor stays positive. By n = 384 on the fixed 35-scan set, in-house ridge reaches +1.745 elites/batch (overtaking the external scorer near n = 76) and lifts 50%-probe recovery to 62%.' : 'Detecting an attack and falling back to random selection recovers only ~10% of the 1.244-elite loss at a 25% probe.';
    document.getElementById('ver-p-out').innerHTML = '<strong>Attacked worst-case yield (vs. random):</strong> ' + (floor >= 0 ? '+' : '') + floor.toFixed(3) + ' elites/batch &nbsp;|&nbsp; <strong>Attack loss recovered:</strong> ' + rec + '%<br>' + note;
  }
  tabs.forEach(function(b){ b.onclick = function(){ setTab(b.getAttribute('data-t')); }; });
  document.getElementById('ver-l').oninput = document.getElementById('ver-fwd').onchange = drawL;
  document.getElementById('ver-pb').onchange = document.getElementById('ver-ih').onchange = drawP;
  setTab('leak'); drawL(); drawP();
})();
</script>

Because zero-shot scorers are assumed parameter-free, the baseline gate evaluates them in sample on the 48 observed points. Any scorer that memorizes observed history and outputs noise on the unmeasured pool clears the gate:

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

Fixing the scorer at measurement 24 and testing strictly on measurements 25 to 48 (**forward validation**) drops the fully leaked scorer to AUROC **0.495** and a **34.8%** pass rate, while the honest scorer holds **0.687** (79.5% pass). That 34.8% residual pass rate reflects small-sample variance: 200,000 null simulations show a pure noise scorer has AUROC SD **0.138** at $n=48$ and **0.148** at $n=24$, clearing 0.55 on **35.9%** and **36.7%** of trials. Holding false passes to 5% requires a threshold near 0.73, which the honest scorer cannot clear either.

A **pool-side attack** leaves every measured candidate untouched and poisons only the unmeasured pool, making it bit-identical to the honest scorer on both naive and forward gates while dropping yield to **−0.162** (losing 1.244 elites/batch). Random spot-checking never recovers better than 1 adversarial candidate per **3.6** honest candidates sacrificed. **Sequential top-pick probing** (measuring the top 12 picks and running a one-sided Mann-Whitney U test at $p > 0.05$) catches **99.2%** of naive attacks at only 4.4% honest cost, yet falling back to random recovers only **10%** of the loss, and probe-aware bait cuts 25%-probe detection to **45.9%**.

Replacing random fallback with an **in-house ridge model** ($\alpha = 1.0$) trained strictly on the campaign's own measurements lifts recovery to **17%** at a 25% probe and **28%** at a 50% probe at $n=48$. On the fixed 35-scan series from $n=24$ to $384$, the in-house model overtakes the external scorer near **76 measurements** and reaches **+1.745** elites/batch versus **+0.741** at $n=384$ (lifting 50%-probe recovery to **62%**). Across six non-LLM policy classes, attack damage scales directly with external delegation, from **0.000** for fully in-house policies to **1.297** `[0.665, 1.983]` for greedy zero-shot delegation. *(An earlier 13-task adaptive-policy pathology of −0.184 vanished to +0.010 across all 41 tasks and was withdrawn, and a mislabeled fallback delta table was corrected to levels.)*

## 4. The probe works and the understanding is not there

In PRISM (joint work with Gabriela Lobinska), I simulated all 78 COSMIC single-base-substitution signatures on protein-coding sequences, embedded wild-type and mutant proteins with ESM-2, and built an inverse probe ranking which signature produced an observed embedding shift.

Scoring a real transition against a sampled alternative on signatures seen in training, the probe reached **AUC 0.94** (and **38%** top-1 accuracy on seen targets). Then I held entire signatures out of training and asked it to name them among all 78. **Top-1 accuracy collapsed to 0.8%**, below the 1.28% uniform guess floor, and holding out a protein target dropped top-1 accuracy to **0%**.

The representation itself compresses the action space roughly **120 times**: across all 3,003 signature pairs, median pairwise distance is 0.815 in COSMIC's 96-channel space and **0.0068** as ESM-2 outcomes (**1,780 of 3,003 pairs, or 59.3%**, sit more than 0.5 apart as signatures and under 0.011 apart as outcomes). Against a composition-matched control with scrambled trinucleotide context, structured action advantage is **−0.0027** `[-0.0063, +0.0012]`. In the design campaign itself, the signature sampler improved its objective by **0.0736 ± 0.0030** against an unguided 0.0218, while the composition-matched control reached **0.0764 ± 0.0021**. At one hidden layer, a composition-matched control recovered **72%** of the measured steering effect, and log sequence length explained $R^2 = 0.941$ of displacement magnitude across 78 signatures in one Pfam clan.

Part of that geometry was my own bug: stopping translation at the first premature stop codon truncated **25.8%** of mutants to one-residue placeholders, and placeholder count explained up to $R^2 = 0.870$ of destination displacement. After length control, the collapsed fraction spans 23.8% for ESM-2 8M and 72.5% for 650M. On S669 stability (669 variants), composition-only features reach AUC 0.597, ESM-2 650M reaches 0.592, a burial-weighted potential reaches 0.607, and FoldX reaches 0.644, with no scorer's gain over composition excluding zero under protein-clustered bootstrap (minimum resolvable gap ~0.047 AUC).

## 5. Two-sided specificity, genomic transfer, and generated spectra

Three companion checks close out the picture:

- **Specificity requires pricing the off-target.** Across all **7,882** variants of the ParD3 antitoxin landscape (assayed against both cognate and non-cognate partners), 29.4% of strong binders are cross-reactive, and pricing the off-target roughly doubles local optima (from 4 to 11). A margin reward hits 1.00 success with **0.00** crosstalk from 200 assays onward, while affinity-only never drops crosstalk below 0.10 up to 800 assays. Paying for the counter-screen and ignoring it in the reward performs as badly as never measuring (−0.03 vs. +0.30 for pricing it). On dense two-sided scans (ParD3, BPTI), ESM-2 likelihood is anti-predictive of specificity (AUC 0.151), though on SKEMPI it is +0.048 spanning zero.
- **Genomic-to-protein transfer is near BLOSUM62.** Across 25 matched DMS assays, ESM-2 650M reaches **+0.4655**, fitted chemistry features reach +0.2860, **Evo 2 7B** reaches **+0.2658**, and **BLOSUM62** reaches **+0.2282** (Evo 2 minus BLOSUM62 = +0.0376 `[-0.012, +0.087]`, higher in 14/25 assays). Four earlier positive claims died under controls: a +0.141 representation-transfer probe survived frameshifting (+0.143) and reverse-complementation (+0.129), a context dose-response (−0.771) was matched by composition-shuffled controls (−0.633), a "frameshift" turned out to be a rotation, and a Nucleotide Transformer scaling extrapolation (+0.028 at 7B) was refuted 9.5× by Evo 2's actual +0.266.
- **Generated sequence collapse and prompt tracking.** Sampling 50 continuations per gene from Carbon and GENERator showed Carbon collapsing into repetition on **22.4%** of samples versus **0.08%** for GENERator (22.3 pp gap, permutation $p < 10^{-3}$), inflating aligned substitution counts 4.6× (and 2.8× even on GENERator). Ten etiology tests produced nothing surviving Benjamini-Hochberg correction (smallest $q = 0.167$), and a prokaryote-trained model matched vertebrate spectra (cosine 0.704) more closely than bacterial spectra (0.543) because both models were prompted with human genes.

## What this adds up to

A score is only worth what it buys at the cutoff where someone acts on it, under optimization pressure, after the obvious confound is held fixed. **Run the trivial baseline first** (mutation count, BLOSUM62, composition). **Hold out whole mechanisms**, because AUC 0.94 on seen signatures can mean 0.8% on held-out ones. **Treat the verifier as an attack surface**, because detecting an attack buys almost nothing without an independent fallback. And **keep the ledger of killed claims at the top of the file**, because a measurement project with no failed controls has rarely run any.
