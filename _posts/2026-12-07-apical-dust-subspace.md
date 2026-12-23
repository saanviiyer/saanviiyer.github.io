---
layout: post
title: "Apical Dust, part 2: aim the noise where the feedback points"
dek: "The feedback pathway knows roughly where the gradient lives. Spending most of the perturbations there helps more as the transformer gets deeper."
date: 2026-12-07
tag: "NeuroAI"
section: technical
math: true
permalink: /writing/apical-dust-subspace/
excerpt: "I use Apical Dust's learned feedback to choose which directions to perturb. At the same number of forward passes, the change does nothing at 2 layers and lowers validation loss by 0.039 at 16 layers. I can rule out two explanations for the depth effect, and I do not have the right one yet."
---

<link rel="stylesheet" href="/assets/css/forward-training.css?v=3">

In [my first Apical Dust post](/writing/apical-dust/), I added a top-down feedback pathway to [Dust](https://qlabs.sh/research/dust), Q Labs' method for training transformers with forward passes only. Dust adds random noise to each layer's output and checks whether the loss improves. It averages over K noise draws to estimate the error signal that backprop would have computed. My feedback pathway predicts that error signal from the output error, so the noise only has to measure what the prediction missed.

All of those runs used 2 layers. This post asks what happens in deeper networks, and whether the feedback can also decide where the noise goes.

## The idea

Apical Dust still draws its noise equally in all directions. A layer with 128 outputs gets noise spread over 128 dimensions, and most of those dimensions carry very little of the true error.

The feedback map already says which directions matter. I take the 32 directions that carry most of the feedback prediction and refresh them every 10 steps. I then measured how much of the true backprop error falls inside them, on one batch after 200 training steps. For most layer types, the 32 directions hold 84 to 98% of the error's energy (its squared length). A random set of 32 directions holds about 22%. Attention keys are the exception, at 36 to 40%.

So I split the K noise draws into two groups. Three quarters of them perturb inside the 32 directions, and one quarter perturbs in everything else. I estimate each part separately and add the two:

$$
\hat g = \hat g_{\text{pred}} + \widehat{P_U (g - \hat g_{\text{pred}})} + \widehat{P_\perp (g - \hat g_{\text{pred}})}
$$

Here $P_U$ projects onto the 32 directions and $P_\perp$ projects onto the rest. Statisticians call this stratified sampling. The number of forward passes stays the same, and a step takes about 3% longer.

The second group looks wasteful, but the method needs it. When I removed it, the share of the true error inside the chosen directions fell from 0.85 to about 0.47. The feedback map learns from the noise estimates. If the noise never leaves the chosen directions, the map never finds out what it is missing.

## The gain grows with depth

I trained the same character-level Tiny Shakespeare transformer as before (width 128, K = 16, 1,000 steps, learning rate 0.01) at five depths. Each comparison pairs two runs with the same initial weights and the same data order.

<figure class="ft-fig">
  <div class="ft-card"><svg viewBox="0 0 640 330" role="img" aria-label="Loss difference between stratified and isotropic Apical Dust at five depths. Near zero at 2 and 4 layers, then -0.021, -0.039 and -0.066 at 8, 16 and 24 layers." style="width:100%;height:auto;font-family:'Libre Franklin','Helvetica Neue',Arial,sans-serif;font-size:13px"><line x1="62" x2="610" y1="40.0" y2="40.0" style="stroke:var(--ft-grid)"/><text x="54" y="44.0" text-anchor="end" style="fill:var(--muted)">+0.02</text><line x1="62" x2="610" y1="88.0" y2="88.0" style="stroke:var(--muted)"/><text x="54" y="92.0" text-anchor="end" style="fill:var(--muted)">0</text><line x1="62" x2="610" y1="136.0" y2="136.0" style="stroke:var(--ft-grid)"/><text x="54" y="140.0" text-anchor="end" style="fill:var(--muted)">−0.02</text><line x1="62" x2="610" y1="184.0" y2="184.0" style="stroke:var(--ft-grid)"/><text x="54" y="188.0" text-anchor="end" style="fill:var(--muted)">−0.04</text><line x1="62" x2="610" y1="232.0" y2="232.0" style="stroke:var(--ft-grid)"/><text x="54" y="236.0" text-anchor="end" style="fill:var(--muted)">−0.06</text><line x1="62" x2="610" y1="280.0" y2="280.0" style="stroke:var(--ft-grid)"/><text x="54" y="284.0" text-anchor="end" style="fill:var(--muted)">−0.08</text><line x1="90" x2="130" y1="82.8" y2="82.8" style="stroke:var(--ft-apical);stroke-width:3"/><circle cx="97" cy="88.0" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>2 layers, seed 0: 2.5070 to 2.5070 (+0.0000)</title></circle><circle cx="110" cy="73.7" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>2 layers, seed 1: 2.4949 to 2.5008 (+0.0059)</title></circle><circle cx="123" cy="86.7" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>2 layers, seed 2: 2.4941 to 2.4946 (+0.0005)</title></circle><text x="138" y="86.8" style="fill:var(--ink)">+0.002</text><text x="110" y="302" text-anchor="middle" style="fill:var(--muted)">2</text><line x1="200" x2="240" y1="94.7" y2="94.7" style="stroke:var(--ft-apical);stroke-width:3"/><circle cx="207" cy="100.0" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>4 layers, seed 0: 2.4969 to 2.4919 (-0.0050)</title></circle><circle cx="220" cy="84.3" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>4 layers, seed 1: 2.4884 to 2.4900 (+0.0015)</title></circle><circle cx="233" cy="99.7" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>4 layers, seed 2: 2.4999 to 2.4950 (-0.0049)</title></circle><text x="248" y="98.7" style="fill:var(--ink)">−0.003</text><text x="220" y="302" text-anchor="middle" style="fill:var(--muted)">4</text><line x1="310" x2="350" y1="138.1" y2="138.1" style="stroke:var(--ft-apical);stroke-width:3"/><circle cx="317" cy="133.9" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>8 layers, seed 0: 2.5201 to 2.5010 (-0.0191)</title></circle><circle cx="330" cy="158.6" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>8 layers, seed 1: 2.5140 to 2.4846 (-0.0294)</title></circle><circle cx="343" cy="121.8" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>8 layers, seed 2: 2.5112 to 2.4971 (-0.0141)</title></circle><text x="358" y="142.1" style="fill:var(--ink)">−0.021</text><text x="330" y="302" text-anchor="middle" style="fill:var(--muted)">8</text><line x1="420" x2="460" y1="180.9" y2="180.9" style="stroke:var(--ft-apical);stroke-width:3"/><circle cx="427" cy="177.8" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>16 layers, seed 0: 2.5352 to 2.4978 (-0.0374)</title></circle><circle cx="440" cy="187.1" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>16 layers, seed 1: 2.5325 to 2.4912 (-0.0413)</title></circle><circle cx="453" cy="177.8" r="5" style="fill:var(--ft-apical);stroke:var(--ft-card);stroke-width:2"><title>16 layers, seed 2: 2.5443 to 2.5069 (-0.0374)</title></circle><text x="468" y="184.9" style="fill:var(--ink)">−0.039</text><text x="440" y="302" text-anchor="middle" style="fill:var(--muted)">16</text><circle cx="550" cy="246.4" r="5" style="fill:var(--ft-card);stroke:var(--ft-apical);stroke-width:2"><title>24 layers, seed 0: 2.5932 to 2.5272 (-0.0660)</title></circle><text x="578" y="250.4" style="fill:var(--ink)">−0.066</text><text x="550" y="302" text-anchor="middle" style="fill:var(--muted)">24</text><text x="330" y="323" text-anchor="middle" style="fill:var(--muted)">Transformer layers</text><text x="62" y="22" style="fill:var(--muted)">Validation loss, stratified minus isotropic (nats per character)</text></svg></div>
  <figcaption><strong>No gain in shallow networks, a growing gain in deeper ones.</strong> Each dot is one seed and each bar is the mean of three. Below zero means the stratified version wins. The open dot at 24 layers is a single seed.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Layers</th><th>Apical Dust</th><th>Stratified</th><th>Difference (± SD)</th><th>Seeds</th></tr></thead>
  <tbody>
    <tr><td>2</td><td>2.499</td><td>2.501</td><td>+0.002 ± 0.003</td><td>3</td></tr>
    <tr><td>4</td><td>2.495</td><td>2.492</td><td>−0.003 ± 0.004</td><td>3</td></tr>
    <tr class="ft-hl"><td>8</td><td>2.515</td><td>2.494</td><td>−0.021 ± 0.008</td><td>3</td></tr>
    <tr class="ft-hl"><td>16</td><td>2.537</td><td>2.499</td><td>−0.039 ± 0.002</td><td>3</td></tr>
    <tr><td>24</td><td>2.593</td><td>2.527</td><td>−0.066</td><td>1</td></tr>
  </tbody>
</table>
</div>

These are validation losses in nats per character at the best checkpoint. At 8 and 16 layers, every seed improves. The gap is already there at step 100 and is still there at step 1,000, so it is more than a faster start.

I also checked the learning rate at 16 layers on one seed. Both versions do best at 0.01, and the stratified version wins at 0.005 and 0.02 too.

Backprop is still clearly ahead. It reaches 2.385 at 8 layers and 2.389 at 16 layers (one seed each, at the better learning rate). The stratified version closes about 16% of Apical Dust's gap at 8 layers and about 26% at 16 layers.

## Higher cosine, worse training

The usual way to judge a gradient estimator is its cosine similarity to the backprop gradient. My first post argued that this number can mislead, and the new runs give a cleaner example.

I ran a control that perturbs only inside 32 random directions. At 2 layers, it has the highest cosine in the table below and the worst loss.

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>2 layers, seed 0</th><th>Cosine to backprop</th><th>Validation loss</th></tr></thead>
  <tbody>
    <tr><td>Dust</td><td>0.31</td><td>2.517</td></tr>
    <tr><td>Apical Dust</td><td>0.39</td><td>2.507</td></tr>
    <tr><td>Stratified</td><td>0.47</td><td>2.507</td></tr>
    <tr><td>Random directions only</td><td>0.60</td><td>2.533</td></tr>
  </tbody>
</table>
</div>

Fewer noise dimensions give a cleaner estimate on each step, which raises the cosine. But the noise now checks the feedback prediction in only a quarter of the directions at a time, so most of the prediction's mistakes go uncorrected.

## Two explanations I can rule out

My first guess was that noise hurts more in deep networks, so removing noise helps more there. I tested this by training with backprop and adding artificial noise to its error signals. At 2 and 8 layers, the same amount of noise costs about the same loss. Noise alone predicts a gain of 0.010 at 2 layers and 0.006 at 8 layers. I measured no gain at 2 layers and 0.021 at 8.

My second guess was that the average hides uneven noise across layer types. Keys and values are much noisier than the rest. I repeated the test with each layer type's own measured noise level. That version predicts a gain of 0.014 at 2 layers and 0.010 at 8, so the trend still runs the wrong way.

The forward-only runs also end up worse than backprop with noise matched by layer type. For Apical Dust the difference is 0.057 at 2 layers and 0.097 at 8 (two seeds each). Something other than random, evenly spread noise is costing loss. Bias in how Dust credits each token is my main suspect. The keys line up with backprop much less than their noise level predicts (cosine 0.10 to 0.16, against 0.30 to 0.38 with matched noise). I have not shown that bias is the cause.

The same test fails at 16 layers. Backprop itself gets stuck near a loss of 3.35 on some seeds, so there is no clean reference to compare against.

## Direction is only half of the error

A reader of the first post pointed out that an estimate can point the right way and still be twice as long, and cosine would never notice. I went back to my own estimator with that comment in mind and found a scale error.

Dust scores each noise draw against the average loss of its group, and that average includes the draw itself. This shrinks the estimate by a factor of $(n-1)/n$ for a group of $n$ draws. With one group of 16, every direction shrinks by the same 6%, which acts like a slightly smaller learning rate. With two groups, the shrinkage is uneven:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Share inside</th><th>Draws inside / outside</th><th>Scale inside</th><th>Scale outside</th></tr></thead>
  <tbody>
    <tr><td>1/2</td><td>8 / 8</td><td>0.875</td><td>0.875</td></tr>
    <tr><td>3/4 (used above)</td><td>12 / 4</td><td>0.917</td><td>0.750</td></tr>
    <tr><td>0.9</td><td>14 / 2</td><td>0.929</td><td>0.500</td></tr>
  </tbody>
</table>
</div>

A simulation with a known gradient gives the same factors. The stratified estimate in the first table above is therefore slightly biased. It underweights whatever lies outside the 32 directions. The fix is to multiply each group's loss differences by $n/(n-1)$. The same simulation then gives a scale of 1.00 in both parts at every split.

I reran both methods at 8 and 16 layers with the fix. At 8 layers the gain holds at −0.020 ± 0.015, and all 3 seeds still favour the subspace (−0.035, −0.018, −0.006), though with wider spread than before. At 16 layers the corrected gain is −0.022 ± 0.033 (against −0.039 ± 0.002 for the original estimator): two of three seeds favour the subspace (−0.020 and −0.056) and one reverses (+0.010). At 16 layers the shrunk estimator trained slightly better than the corrected one on all three seeds (2.498, 2.491, and 2.507 against 2.506, 2.503, and 2.525), likely because down-weighting the noisy complement stratum acted as a mild bias toward the feedback subspace (or reduced the effective step size outside it). The claim that survives cleanly is narrower than the first table: the unbiased method helps from 8 layers onward by about 0.02 nats per character, and the extra growth past 8 layers in the first table came from shrinkage.

## Is 32 directions and 3/4 a lucky choice?

I picked both numbers without tuning, then swept rank and inside share at 8 layers on one seed (using the original estimator). Use the interactive explorer below to inspect both the rank/split validation sweep and the exact $(n-1)/n$ shrinkage factors across splits.

<div class="ft-card" id="ad-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:12px;font-size:0.93rem">
    <label>Subspace rank:
      <select id="ad-rank" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
        <option value="8">8 directions</option>
        <option value="16" selected>16 directions</option>
        <option value="32">32 directions</option>
        <option value="64">64 directions</option>
      </select>
    </label>
    <label>Share inside subspace (K = 16 draws):
      <select id="ad-split" style="padding:4px 8px;border-radius:5px;border:1px solid #8c959f">
        <option value="half">1/2 inside (8 / 8)</option>
        <option value="threeq" selected>3/4 inside (12 / 4)</option>
        <option value="ninety">0.9 inside (14 / 2)</option>
      </select>
    </label>
  </div>
  <div id="ad-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
</div>
<script>
(function(){
  var grid = {
    '8':  {half:-0.024, threeq:-0.018, ninety:0.028},
    '16': {half:-0.035, threeq:-0.029, ninety:0.009},
    '32': {half:-0.025, threeq:-0.019, ninety:-0.010},
    '64': {half:0.015,  threeq:0.002,  ninety:-0.008}
  };
  var scale = {
    half:   {inN:8,  outN:8, sIn:0.875, sOut:0.875},
    threeq: {inN:12, outN:4, sIn:0.917, sOut:0.750},
    ninety: {inN:14, outN:2, sIn:0.929, sOut:0.500}
  };
  function update(){
    var r = document.getElementById('ad-rank').value, sp = document.getElementById('ad-split').value;
    var delta = grid[r][sp], sc = scale[sp];
    var ratio = (sc.sIn / sc.sOut).toFixed(2);
    var note = delta < -0.01 ? 'Improves over isotropic Apical Dust (2.520 nats/char on this 8-layer seed).' : (delta > 0 ? 'Worse than isotropic Apical Dust. Either the subspace is too wide (rank 64) or too few draws remain outside.' : 'Near neutral against isotropic Apical Dust.');
    document.getElementById('ad-out').innerHTML = '<strong>8-layer validation loss delta:</strong> ' + (delta >= 0 ? '+' : '') + delta.toFixed(3) + ' nats/char &nbsp;|&nbsp; <strong>Raw shrinkage scales (in / out):</strong> ' + sc.sIn.toFixed(3) + ' / ' + sc.sOut.toFixed(3) + ' (' + ratio + 'x relative bias)<br>' + note;
  }
  document.getElementById('ad-rank').onchange = document.getElementById('ad-split').onchange = update;
  update();
})();
</script>

The table below shows the full change in validation loss against Apical Dust, which reaches 2.520 on this seed.

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Directions</th><th>1/2 inside</th><th>3/4 inside</th><th>0.9 inside</th></tr></thead>
  <tbody>
    <tr><td>8</td><td>−0.024</td><td>−0.018</td><td>+0.028</td></tr>
    <tr><td>16</td><td>−0.035</td><td>−0.029</td><td>+0.009</td></tr>
    <tr><td>32</td><td>−0.025</td><td>−0.019</td><td>−0.010</td></tr>
    <tr><td>64</td><td>+0.015</td><td>+0.002</td><td>−0.008</td></tr>
  </tbody>
</table>
</div>

Ranks from 8 to 32 help whenever at least a quarter of the draws stay outside the subspace, and my original choice is not the best one. Rank 64 loses the gain, and the 0.9 split is the worst at ranks 8 and 16, doing worse than no split at all because it leaves only 2 draws for everything outside. The even split is ahead at ranks 8 through 32 and is also the only one with equal scales. The differences between 1/2 and 3/4 are about the size of the variation between seeds, so more seeds are needed before reading much into them.

## What comes next

These are small models on a small dataset, trained on one laptop GPU. Each 24-layer run takes about 7 hours, which is why that depth has one seed. My list, in order:

1. Re-run the 2-layer, 4-layer, and 24-layer depths plus the rank-and-split sweep with the unshrunk estimator.
2. Add the remaining two seeds at 24 layers.
3. Report the length of the averaged estimate next to its cosine in the Averaging Test.
4. Combine stratified noise with the credit fixes from the first post. Keys get noisier under the 3/4 split, and the attention credit fix targets them directly.

The code is at [github.com/saanviiyer/apical-dust](https://github.com/saanviiyer/apical-dust). If you know why this gain should grow with depth, I would like to hear it.
