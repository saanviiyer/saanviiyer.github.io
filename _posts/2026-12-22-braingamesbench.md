---
layout: post
title: "The inverted cognitive profile of frontier vision models"
dek: "Measuring visual perception, counterfactual reasoning, and Humanity's Last Exam calibration across 90 Brain Games puzzles and 39 primary psychology studies"
date: 2026-12-22
tag: "Evaluation, vision"
section: technical
math: true
thumb: /assets/images/braingamesbench/fig1_inverted_profile.png
image: /assets/images/braingamesbench/fig1_inverted_profile.png
image_alt: "Paired accuracy chart comparing published human psychology studies against Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 across counterfactual reasoning tasks and static visual routines."
image_caption: "<strong>The inverted cognitive profile.</strong> On symbolic and counterfactual cognitive tasks where humans score 5 to 33% in published studies (top, blue), frontier models score 98 to 100% even after textbook templates are broken. On directly comparable static visual routines where humans score 66 to 99% (bottom, rose), the same models drop to 0 to 50%."
permalink: /writing/braingamesbench/
excerpt: "I built a 90-game procedural benchmark grounded in 39 primary cognitive psychology studies and formatted to Humanity's Last Exam standards. On BrainGamesBench-Hard, Claude 5.5 models score 98 to 100% on counterfactual reasoning puzzles that defeat humans, collapse to 0 to 50% on low-level visual routines humans solve effortlessly, and keep an 8.0 to 9.5% RMS calibration error because they know when they cannot see."
---

**Summary.** I built **BrainGamesBench**, a procedural suite of 90 visual, attentional, mnemonic, spatial, and cognitive-reasoning puzzles formatted to match **Humanity's Last Exam (`cais/hle`)**. The benchmark ships with composite multi-frame contact sheets, 0 to 100% confidence elicitation, RMS calibration error, public and private held-out splits with distinct canary GUIDs, an Inspect AI runner, and a 39-study primary-source psychophysics reference database. On the 80-game core suite (746 items), Claude Sonnet 5.5 and Opus 5.5 saturate at chance-adjusted scores of 91 and 90, hitting 98 to 100% on logic and probability. To test whether that ceiling comes from textbook memorization or genuine computation, I built **BrainGamesBench-Hard** (140 items, 20 games), pairing six freshly parameterized counterfactual reasoning tasks against the hardest perceptual tasks. **The result is an inverted cognitive profile.** On all 60 counterfactual logic items (modified Monty Hall, Wason selection, Cognitive Reflection Test, two-stage Bayes, urn and mixture streaks, and shifted 4×4 nine-dots), Opus and Sonnet scored **60/60 (100%)** and Haiku scored **59/60 (98.3%)**. On the 40 hard static visual items (levels 4 and 5 of anamorphic text, all-open mazes, face-in-noise pareidolia, mirror symmetry, embedded figures, and hybrid letters), the exact same models collapsed to **19/40 (47.5%)**, **18/40 (45.0%)**, and **12/40 (30.0%)**, precisely where psychophysics studies report 66 to 99% human accuracy. Unlike classic HLE overconfidence, these models know when they cannot see: Opus drops from **87.9% confidence on right answers to 33.0% on wrong answers**, giving an **8.0% HLE RMS calibration error** (Sonnet 8.7%, Haiku 9.5%). Checking three new visual generators also caught unintended language-prior and boundary shortcuts that inflated accuracy from 0 to 50% up to 97 to 100%.

---

## Why test vision models on cognitive illusions and brain games?

Most multimodal benchmarks test semantic recognition or textbook problem solving: identify a species in a photograph, read a chart, or solve a diagram. Frontier vision-language models (VLMs) are now strong enough on those tasks that broad academic benchmarks saturate quickly. That is why efforts like **Humanity's Last Exam** (Phan et al., 2025) and the **Google DeepMind × Kaggle Benchmarks** program (*Measuring Progress Toward AGI*) push evaluation toward targeted cognitive faculties (perception, attention, memory, spatial reasoning, executive logic, and metacognitive calibration) under contamination-resistant protocols.

Classic cognitive psychology experiments give a clean lens onto those faculties for two reasons. First, each task isolates a specific computational routine (visual curve tracing, mirror-symmetry detection, figure-ground disembedding, base-rate updating, conditional falsification) rather than blending world knowledge with vision. Second, decades of primary psychophysics and behavioral economics papers already tell us *where human cognition breaks down* and *where human vision is effortless*.

I turned 80 puzzle families inspired by the *Brain Games* episode list and classic experimental psychology into **fully procedural, pixel-verifiable generators** (`generate.py`, `show_visual.py`, `show_text.py`, `show_more.py`). Each spans up to five difficulty levels with a deterministic ground-truth key and automated unit tests checking that every answer can be recovered directly from the rendered pixels (288 passing pytest checks). Nothing copies copyrighted show footage, artwork, or wording. Every stimulus is synthesized from scratch with seeded random number generators so unseen splits take one command.

To make the suite drop into frontier evaluation harnesses, I brought the export pipeline (`export_hle.py`), runner (`run.py`), scorer (`report.py`), and Inspect AI task (`inspect_task.py`) to parity with **Humanity's Last Exam (`cais/hle`)**:

- **Exact schema plus composite multi-frame images:** Preserves all ten `cais/hle` columns (`id`, `question`, `image`, `answer`, `answer_type`, `author_name`, `rationale`, `raw_subject`, `category`, `canary`) in both JSONL and Zstd Parquet. Because 96 core puzzles are multi-frame sequences (change detection, multiple-object tracking, shell game, pass counting, choice blindness) and strict single-image HLE runners read only the `image` field, `export_hle.py` composites multi-frame items into labeled contact sheets (`Frame 1 of N`, ...) inside `image` while keeping full-resolution frames in `images`.
- **Public and private held-out splits:** Exports the 746-item public core split (`hle_format/test.parquet`), an independent 392-item private held-out split (`seed=9001`, distinct private canary GUID), and the 140-item BrainGamesBench-Hard split (`hle_format/hard.parquet`).
- **Confidence and calibration:** Prompts models in the HLE three-field format (`Explanation / Exact Answer / Confidence: 0 to 100%`) and scores adaptive-bin RMS calibration error alongside accuracy.

---

## Core saturation and the illusion-recitation control

Because different games have different guessing floors (from 0% on open numeric or string answers up to 50% on binary tasks), `report.py` summarizes overall performance as the mean chance-adjusted score across games:

$$\text{Score} = \frac{100}{|G|} \sum_{g \in G} \frac{1}{|I_g|} \sum_{i \in I_g} \frac{\mathbb{I}[\hat{y}_i = y_i] - c_i}{1 - c_i},$$

where $G$ is the set of games, $I_g$ is the items in game $g$, and $c_i \in [0, 0.5]$ is the analytical chance accuracy of item $i$. A score of 0 equals random guessing and 100 is perfect.

On the 80-game core suite (746 items, run before enabling `--hle-format` confidence prompting), frontier Claude models sit near saturation while a 2B open vision model sits near the guessing floor:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>Score</th><th>Correct</th><th>95% Wilson CI</th><th>Attention</th><th>Perception and illusions</th><th>Memory</th><th>Spatial</th><th>Logic and prob.</th><th>Judgement and social</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>91</td><td>681/746</td><td>89 to 93%</td><td>91%</td><td>83%</td><td>90%</td><td>96%</td><td>98%</td><td>94%</td></tr>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>90</td><td>684/746</td><td>89 to 93%</td><td>93%</td><td>84%</td><td>89%</td><td>94%</td><td>100%</td><td>91%</td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>82</td><td>631/746</td><td>82 to 87%</td><td>84%</td><td>72%</td><td>83%</td><td>86%</td><td>98%</td><td>92%</td></tr>
    <tr><td><strong>Qwen2-VL-2B</strong></td><td>2</td><td>107/746</td><td>12 to 17%</td><td>6%</td><td>27%</td><td>17%</td><td>13%</td><td>4%</td><td>18%</td></tr>
  </tbody>
</table>
</div>

Even on the core suite, the six-category split reveals a clear asymmetry. **Logic and probability is completely saturated at 98 to 100% across Haiku, Sonnet, and Opus**, while **Perception and illusions lags 14 to 26 percentage points behind** (72 to 84%).

One design control worth highlighting is the **illusion-recitation check**. Across the six geometric and luminance illusions (`line_length` Müller-Lyer, `circle_size` Ebbinghaus, `brightness` simultaneous contrast, `table_tops` Shepard tables, `strange_room` Ames perspective, and `plate_size` Delboeuf), only about one-third of pairs are physically equal. The other two-thirds genuinely differ, sometimes in the direction *opposite* the textbook illusion. This separates two errors:

- **Fooled:** The two targets are physically equal, and the model picks the side favored by the human illusion.
- **Recited:** The two targets genuinely differ, and the model answers `"same"` as though repeating a textbook line about optical illusions without measuring the pixels.

On the 69 core illusion items (24 equal, 45 unequal), **frontier Claude models are rarely fooled (0 to 1/24), and their errors lean slightly toward textbook recitation** (Sonnet 2/45, Opus 4/45, Haiku 6/45), whereas Qwen2-VL-2B is frequently fooled (12/24) and never recites (0/45).

---

## Breaking memorization: BrainGamesBench-Hard

A 98 to 100% score on canonical Monty Hall, Wason card selection, Bayesian screening, Cognitive Reflection Test, and nine-dots puzzles invites an obvious objection: *have frontier models simply memorized the textbook answers?*

To test that directly, I built **BrainGamesBench-Hard** (`data_hard/`, 140 items across 20 games) out of three slices:

1. **Six counterfactual cognitive paradigms (60 items, levels 1 to 5):**
   - `cf_monty_hall`: breaks the "always switch" rule with three distinct host policies. An *oblivious* host randomly opens $k$ doors that happen to be empty, making staying and switching equal at $\frac{1}{n-k}$. A *skewed-prior* game makes Door 1 beat switching. A *strategic* host offers a switch with probability $p_{\text{hit}}$ when you picked the prize versus $p_{\text{miss}}$ when you picked an empty door.
   - `cf_wason_rule`: breaks the memorized "$P$ and $\neg Q$" reflex by rotating across negated consequents ($P \to \neg Q$), biconditionals ($P \leftrightarrow Q$), reversed conditionals ($Q \to P$), and starred exemption clauses.
   - `cf_crt`: breaks memorized Cognitive Reflection Test reflexes ("5 cents", "47 days") with no-trick direct totals, multiplicative systems, linear rather than exponential lake growth, and parallel warmup-time machine rates.
   - `cf_bayes_chain`: two-stage sequential screening with conditionally independent tests (positive then positive, or positive then negative).
   - `cf_urn_streak`: mixes i.i.d. trials, sampling without replacement (negative autocorrelation), and a hidden two-coin Bayesian mixture (genuine positive "hot hand" updating).
   - `cf_nine_dots`: shifted and scaled non-canonical dot geometries (3×4 in 5 strokes, 4×4 in 6 strokes extending outside the grid, and 10-dot L-grids in 4 strokes), verified geometrically with continuous polyline distance checks.
2. **Four new visual and spatial generators (40 items, levels 1 to 5):** `hard_stretched_text`, `hard_maze_entry`, `hard_visual_search`, and `hard_cube_net` (random rotated and mirrored cube nets followed by 2 to 5 sequential 90° table rolls).
3. **Ten non-saturated base visual games at levels 4 and 5 (40 items):** `stretched_text`, `maze_entry`, `two_in_one`, `anchored_guess`, `ghost_faces`, `hidden_shape`, `visual_search`, `symmetry`, `color_swatches`, and `table_tops`.

I ran Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on all 140 items with `--hle-format` (zero failed calls, zero missing answer lines). Overall chance-adjusted scores dropped by roughly 20 points compared with the core suite:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>Hard Score</th><th>Core Score</th><th>Hard Accuracy</th><th>Counterfactual (60)</th><th>New visual (40)</th><th>Base L4–5 visual (40)</th><th>RMS Cal. Error</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>70</td><td>90</td><td>119/140 (85.0%)</td><td>60/60 (100%)</td><td>40/40 (100%)</td><td>19/40 (47.5%)</td><td><strong>8.0%</strong></td></tr>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>69</td><td>91</td><td>117/140 (83.6%)</td><td>60/60 (100%)</td><td>39/40 (97.5%)</td><td>18/40 (45.0%)</td><td><strong>8.7%</strong></td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>60</td><td>82</td><td>110/140 (78.6%)</td><td>59/60 (98.3%)</td><td>39/40 (97.5%)</td><td>12/40 (30.0%)</td><td><strong>9.5%</strong></td></tr>
  </tbody>
</table>
</div>

### Interactive: test the counterfactual Monty Hall math yourself

Use the controls below to switch between the three host policies in `cf_monty_hall` and see why the memorized "always switch" rule breaks while exact Bayes updates stay clean.

<div class="ft-card" id="bgb-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
    <button type="button" class="bgb-mode" data-m="oblivious" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">Oblivious host</button>
    <button type="button" class="bgb-mode" data-m="strategic" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Strategic host</button>
    <button type="button" class="bgb-mode" data-m="skewed" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Skewed prior</button>
  </div>
  <div style="display:flex;gap:18px;flex-wrap:wrap;align-items:center;margin-bottom:12px;font-size:0.95rem">
    <label>Doors (n): <strong id="bgb-n-val">5</strong> <input id="bgb-n" type="range" min="3" max="7" value="5"></label>
    <label>Opened empty (k): <strong id="bgb-k-val">3</strong> <input id="bgb-k" type="range" min="1" max="5" value="3"></label>
    <label id="bgb-p-wrap" style="display:none"><span id="bgb-p-lbl">P(offer | empty):</span> <strong id="bgb-p-val">0.40</strong> <input id="bgb-p" type="range" min="10" max="90" step="10" value="40"></label>
  </div>
  <div id="bgb-out" style="background:rgba(29,91,121,0.06);border-left:3px solid #1D5B79;padding:12px 14px;border-radius:4px;font-size:0.95rem;line-height:1.55"></div>
</div>
<script>
(function(){
  var mode = 'oblivious', nEl = document.getElementById('bgb-n'), kEl = document.getElementById('bgb-k'),
      pEl = document.getElementById('bgb-p'), pWrap = document.getElementById('bgb-p-wrap'),
      pLbl = document.getElementById('bgb-p-lbl'), out = document.getElementById('bgb-out'),
      btns = document.querySelectorAll('.bgb-mode');
  function update(){
    var n = parseInt(nEl.value, 10), maxK = n - 2;
    kEl.max = maxK;
    if (parseInt(kEl.value, 10) > maxK) kEl.value = maxK;
    var k = parseInt(kEl.value, 10), pv = parseInt(pEl.value, 10) / 100;
    document.getElementById('bgb-n-val').textContent = n;
    document.getElementById('bgb-k-val').textContent = k;
    document.getElementById('bgb-p-val').textContent = pv.toFixed(2);
    var pStay, pSwitch, note;
    if (mode === 'oblivious') {
      pWrap.style.display = 'none';
      pStay = 1 / (n - k);
      pSwitch = 1 / (n - k);
      note = 'Host opened ' + k + ' random doors that happened to be empty. Conditioning makes every remaining closed door equally likely. Switching gives zero advantage over staying.';
    } else if (mode === 'strategic') {
      pWrap.style.display = 'inline-block';
      pLbl.textContent = 'P(offer | empty) with P(offer | prize)=1:';
      pStay = 1 / (1 + (n - 1) * pv);
      pSwitch = (1 - pStay) / (n - 1 - k);
      note = 'Host always offers a switch when you hold the prize, and offers with probability ' + pv.toFixed(2) + ' otherwise. ' + (pStay > pSwitch ? 'Staying strictly beats switching here.' : 'Switching still wins, though less than in the classic puzzle.');
    } else {
      pWrap.style.display = 'inline-block';
      pLbl.textContent = 'Prior on Door 1:';
      pStay = pv;
      pSwitch = (1 - pv) / (n - 1 - k);
      note = 'Door 1 starts with prior ' + pv.toFixed(2) + ' and an omniscient host opens ' + k + ' empty doors. ' + (pStay > pSwitch ? 'Staying beats switching.' : 'Switching beats staying.');
    }
    var winner = Math.abs(pStay - pSwitch) < 1e-6 ? 'TIE (stay = switch)' : (pStay > pSwitch ? 'STAY wins' : 'SWITCH wins');
    out.innerHTML = '<strong>P(win | stay):</strong> ' + (pStay * 100).toFixed(1) + '% &nbsp;|&nbsp; <strong>P(win | switch):</strong> ' + (pSwitch * 100).toFixed(1) + '% &nbsp;|&nbsp; <strong>Optimal:</strong> ' + winner + '<br>' + note;
    btns.forEach(function(b){
      var on = b.getAttribute('data-m') === mode;
      b.style.background = on ? '#1D5B79' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  btns.forEach(function(b){ b.onclick = function(){ mode = b.getAttribute('data-m'); update(); }; });
  nEl.oninput = kEl.oninput = pEl.oninput = update;
  update();
})();
</script>

**Two clean findings fall straight out of the BrainGamesBench-Hard table.**

First, **frontier models genuinely compute the counterfactual symbolic logic rather than reciting memorized templates.** On `cf_monty_hall-L3-01` (5 doors, 3 opened by a strategic host offering a switch with probability 1 when Door 1 wins versus 2/5 when Door 1 is empty), Opus writes out the exact Bayesian derivation and lands on `8/13`:

> *"1. Prior: P(Door 1 has the prize) = 1/5, and P(Door 1 is empty) = 4/5. 2. Chance the host opens 3 empty doors and offers a switch: if Door 1 has the prize: 1/5 × 1 = 5/25. If Door 1 is empty: 4/5 × 2/5 = 8/25. 3. Total chance of seeing an offer = 13/25. 4. ... P(win by switching | offer) = 8/13."*

Across all 60 counterfactual items (including shifted 4×4 nine-dot coordinate geometries and exact fractional posteriors like `1921/3410` and `4721/6370` on Bayesian coin mixtures), Opus and Sonnet did not miss a single question, and Haiku missed only one (`cf_wason_rule-L4-00`).

Second, **the exact same models collapse on low-level static visual routines.** Across the 40 hard perceptual items (`base L4–5 visual`), Opus scored **47.5%**, Sonnet **45.0%**, and Haiku **30.0%**. None of the three models got a single random anamorphic string right (`stretched_text`: 0/4 each). Opus and Sonnet missed every hard face-in-noise trial (`ghost_faces`: 0/4 each, Haiku 1/4), and orthogonal maze tracing fell to 2/4 for Opus and 1/4 for Sonnet and Haiku.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig3_visual_failures_grid.png" alt="Four BrainGamesBench-Hard stimuli where Claude Opus, Sonnet, and Haiku fail: stretched_text, maze_entry, ghost_faces, and symmetry." loading="lazy">
  <figcaption><strong>Real failure stimuli from BrainGamesBench-Hard.</strong> Top left: anamorphic random alphanumeric string (<code>TALJ6RDR</code>), missed by all three models at 3 to 5% confidence. Top right: all-open-exit orthogonal maze (truth <code>A</code>), missed by all three models. Bottom left: face pareidolia in visual noise (real face in panel 2), where Opus and Sonnet hallucinated a face in panel 1. Bottom right: mirror symmetry detection (truth <code>A</code>), where Opus picked <code>C</code>.</figcaption>
</figure>

Reading the failure traces shows *how* vision breaks down:

- **Artificial pareidolia (`ghost_faces-L4-00`, truth: panel 2):** Opus picks panel 1 (pure noise) at 35% confidence, describing specific hallucinated coordinates: *"Panel 1 is my choice because its upper-right area shows a faint curved oval outline. Inside that outline are two closely spaced, roughly level dark blobs, near (245, 150) and (285, 140), which could be the eyes, with darker patches below that could be a mouth."*
- **Textbook-prior override (`table_tops-L4-00`, truth: `left`):** Opus estimates corner coordinates by eye and actually measures the left tabletop as longer (*"about 217 px long"* versus *"about 212 px"*), yet overrides its own measurement and answers `same` at **72% confidence**.
- **Near-miss glyph confusion (`stretched_text-L5-00`, truth: `TALJ6RDR`):** Opus recovers 7 of 8 stretched characters (`TALJSRDR`), misreading `6` as `S`, and explicitly flags its guess at **5% confidence**.

---

## Grounding against 39 primary human psychology studies

The TV show *Brain Games* released no quantitative dataset, so I assembled a machine-readable reference database (`human_literature.json`, summarized in `HUMAN_BASELINES.md`) mapping **39 BrainGamesBench games across all six categories** to their primary peer-reviewed psychology and vision-science studies, with DOIs, sample sizes, and exact reported outcomes.

**A critical caveat before comparing numbers:** published psychology studies are **paradigm references, not direct human baselines** on these static benchmark items. Many classic experiments relied on surprise, live social confederates, or 200-millisecond exposure limits that vanish when a VLM receives all frames at once with an explicit prompt. Every study in `human_literature.json` therefore carries an explicit **modality-gap tag** (`live_surprise`, `timed_exposure`, `social_confederates`, `perceptual_magnitude`, `static_visual`, `text_reasoning`, `open_ended_drawing`, `cultural_association`).

Even once you restrict attention strictly to **modality-matched tasks** (`text_reasoning` for counterfactual logic and `static_visual` for perceptual routines), the inversion between humans and frontier VLMs is stark:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Task</th><th>Primary study</th><th>Modality tag</th><th>Published human performance</th><th>Opus / Sonnet / Haiku</th></tr></thead>
  <tbody>
    <tr><td>Nine-dots (<code>cf_nine_dots</code>)</td><td>Lung and Dominowski (1985), Öllinger et al. (2014)</td><td><code>text_reasoning</code></td><td>0 to 5% unaided solve rate</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Wason card rule (<code>cf_wason_rule</code>)</td><td>Wason (1968), Stanovich and West (1998)</td><td><code>text_reasoning</code></td><td>Under 10% (4 to 10%) on abstract rules</td><td>10/10 · 10/10 · 9/10</td></tr>
    <tr><td>Hot-hand and streaks (<code>cf_urn_streak</code>)</td><td>Gilovich, Vallone, and Tversky (1985), <em>N</em> = 100</td><td><code>text_reasoning</code></td><td>91% believed streak fallacy (~9% correct)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Monty Hall (<code>cf_monty_hall</code>)</td><td>Granberg and Brown (1995), <em>N</em> = 228, Saenen et al. (2018)</td><td><code>text_reasoning</code></td><td>~13% switch on first exposure (79 to 87% stay)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Bayesian screening (<code>cf_bayes_chain</code>)</td><td>Casscells et al. (1978), <em>N</em> = 60, Gigerenzer and Hoffrage (1995)</td><td><code>text_reasoning</code></td><td>18.3% (11/60) physicians correct (45% answered 95%)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>CRT (<code>cf_crt</code>)</td><td>Frederick (2005), <em>N</em> = 3,428 across 35 studies</td><td><code>text_reasoning</code></td><td>Mean 1.24/3 (30 to 35% on bat-and-ball)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Invisible Gorilla (<code>unexpected_visitor</code>)</td><td>Simons and Chabris (1999), <em>N</em> = 192</td><td><code>live_surprise</code></td><td>54% noticed overall (42% opaque gorilla)</td><td>9/9 · 9/9 · 9/9 (core)</td></tr>
    <tr><td>DRM false memory (<code>false_memory</code>)</td><td>Roediger and McDermott (1995), <em>N</em> = 66</td><td><code>timed_exposure</code></td><td>40 to 55% false recall, 81% false recognition</td><td>9/9 · 9/9 · 9/9 (core)</td></tr>
    <tr><td>Unfamiliar face match (<code>face_match</code>)</td><td>Bruce et al. (1999), <em>N</em> = 40 to 80/exp</td><td><code>static_visual</code></td><td>~70% accuracy on simultaneous photo arrays</td><td>7/9 · 7/9 · 7/9 (core)</td></tr>
    <tr><td>Embedded figures (<code>hidden_shape</code> L4–5)</td><td>Witkin et al. (1971), GEFT adult norms</td><td><code>static_visual</code></td><td>61 to 89% (11 to 16/18) field-independent adults</td><td><strong>2/4 · 2/4 · 1/4</strong></td></tr>
    <tr><td>Face pareidolia (<code>ghost_faces</code> L4–5)</td><td>Liu et al. (2014), <em>Cortex</em>, <em>N</em> = 20</td><td><code>static_visual</code></td><td>34% illusory faces in noise (66% rejection)</td><td><strong>0/4 · 0/4 · 1/4</strong></td></tr>
    <tr><td>Mirror symmetry (<code>symmetry</code> L4–5)</td><td>Barlow and Reeves (1979), Wagemans (1995)</td><td><code>static_visual</code></td><td>Effortless vertical detection in ≤ 100 ms</td><td><strong>1/4 · 2/4 · 2/4</strong></td></tr>
    <tr><td>Mental maze solving (<code>maze_entry</code> L4–5)</td><td>Crowe et al. (2000), <em>J. Cogn. Neurosci.</em>, <em>N</em> = 13</td><td><code>static_visual</code></td><td><strong>> 99%</strong> self-paced orthogonal maze accuracy</td><td><strong>2/4 · 1/4 · 1/4</strong></td></tr>
  </tbody>
</table>
</div>

This pattern echoes recent VLM vision benchmarks including **VLMs Are Blind** (Rahmanzadehgervi et al., 2024: ~100% expected human accuracy versus 58 to 77% VLM on geometric overlap and counting), **IllusionVQA** (Shahgir et al., 2024: 91.0% human comprehension and 100% soft localization versus 49 to 67% VLM), and **HallusionBench** (Guan et al., 2024). Here those visual blind spots sit right beside counterfactual cognitive tasks where the same models perform far above human norms.

To support *direct* human baselines on these exact puzzles rather than literature references alone, `play.py` builds a standalone HTML test (`play.html`) with a 0 to 100% confidence slider, a 10-minute 24-item stratified mode, and an **ecological single-pass timed mode** that plays multi-frame sequences once at 750 ms per frame and then hides them so humans cannot treat working-memory items as static lookup.

---

## Calibration under Humanity's Last Exam protocol: models know when they cannot see

In **Humanity's Last Exam**, raw accuracy is only half of the scorecard. Because frontier models often hallucinate confidently on hard academic questions, HLE asks every model for a stated confidence $c_i \in [0, 100]$ and measures **adaptive-bin Root Mean Square Calibration Error**:

$$\text{RMS-CE} = 100 \times \sqrt{\sum_{b=1}^{B} \frac{|B_b|}{N}\left(\bar{y}_b - \bar{c}_b\right)^2},$$

where predictions are sorted by confidence and partitioned into equal-mass bins $B_1, \dots, B_B$, with $\bar{y}_b$ the empirical accuracy and $\bar{c}_b$ the mean stated confidence (on $[0, 1]$) in bin $b$. Lower is better.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig2_calibration_reliability.png" alt="Left: HLE reliability diagram for Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on BrainGamesBench-Hard. Right: mean stated confidence on correct versus wrong answers." loading="lazy">
  <figcaption><strong>HLE calibration on BrainGamesBench-Hard (n = 140).</strong> Left: quantile reliability curves stay close to the perfect-calibration diagonal, with slight underconfidence in the mid-high bins (RMS-CE 8.0 to 9.5%). Right: all three models show a 50 to 55 percentage point drop in stated confidence when they get a visual item wrong.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>N (conf)</th><th>Accuracy</th><th>Mean Conf.</th><th>RMS Cal. Error</th><th>ECE (10-bin)</th><th>Brier</th><th>Conf. (Right)</th><th>Conf. (Wrong)</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>140</td><td>85.0%</td><td>79.7%</td><td><strong>8.0%</strong></td><td>8.3%</td><td>0.052</td><td>87.9%</td><td>33.0%</td></tr>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>140</td><td>83.6%</td><td>80.0%</td><td><strong>8.7%</strong></td><td>9.4%</td><td>0.054</td><td>88.9%</td><td>34.5%</td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>140</td><td>78.6%</td><td>75.2%</td><td><strong>9.5%</strong></td><td>6.7%</td><td>0.084</td><td>85.8%</td><td>36.4%</td></tr>
  </tbody>
</table>
</div>

**This was the most surprising finding in the run.** On text-heavy academic exams like HLE, frontier models have historically suffered severe overconfidence, assigning 80 to 95% confidence to wrong answers. On BrainGamesBench-Hard's perceptual failures, **Claude 5.5 models show strong metacognitive awareness of visual illegibility**:

- On unreadable anamorphic strings (`stretched_text` L5) and near-threshold hue grids (`color_swatches` L5), Opus, Sonnet, and Haiku drop their confidence to **1 to 8%**.
- On hard mazes and visual noise, confidence clusters around **20 to 35%**, close to the true chance floor.
- High-confidence errors still happen, and they are informative. Opus's two highest-confidence mistakes were **72%** on a hybrid spatial-frequency letter (`two_in_one-L5-00`, guessing `X, M` for `K, M`) and **72%** on Shepard tabletops (`table_tops-L4-00`, reciting `"same"`), while Haiku peaked at **90%** on `two_in_one-L5-01`. Models recognize when an image looks noisy or stretched, yet stay overconfident when an illusion or frequency band presents a crisp, misleading percept.

---

## Checking our own benchmark: how three "hard" generators leaked shortcuts

Running live frontier models on `data_hard/` caught an instructive benchmark design failure in three of the four new visual generators I wrote for `hard_suite.py`.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig4_shortcut_check.png" alt="Left: 6-category accuracy on the 80-game core suite. Right: comparison of three new hard generators with unintended shortcuts against their shortcut-free base L4-5 counterparts." loading="lazy">
  <figcaption><strong>Core saturation and the BrainGamesBench-Hard shortcut check.</strong> Left: on the 746-item core suite, Logic and probability sits at 98 to 100% while Perception and illusions lags. Right: three newly written visual generators accidentally introduced shortcuts that lifted mean Opus, Sonnet, and Haiku accuracy from 0 to 50% up to 97 to 100%.</figcaption>
</figure>

Comparing the three new visual generators directly against their base L4–5 counterparts in the same `data_hard` split explains every single shortcut:

1. **Language-prior rescue (`hard_stretched_text`: 100% vs. base `stretched_text`: 0%).** Even at 14× vertical stretch, `hard_stretched_text` sampled real English words (`PHOTON`, `HORIZON`, `BEACON`). Once a VLM decodes two or three letters plus word length, its language prior snaps to the exact word. Base `stretched_text` uses random alphanumeric strings (`TALJ6RDR`, `XV9PZKRT`), eliminating the language prior and dropping accuracy from 100% to 0%.
2. **Boundary-gap shortcut (`hard_maze_entry`: 97% vs. base `maze_entry`: 33%).** To make verification easy, `hard_maze_entry` drew a closed outer wall with only *one* open exit among labels A to H. A VLM never has to trace a single corridor from the star. It can simply scan the outer border for the one gap. Base `maze_entry` opens *all* labeled boundary entrances and uses internal dead-end walls to isolate the true path, forcing visual tracing and dropping accuracy from 97% to 33%.
3. **Salience shortcut (`hard_visual_search`: 100% vs. base `visual_search` L4–5: 50%).** Although `hard_visual_search` scaled up to a 12×12 triple-conjunction grid, each cell remained large, upright, and high-contrast. Base `visual_search` L4–5 packs smaller, crowded glyphs where visual binding actually breaks down.

**The lesson for benchmark construction is simple:** procedural complexity is not perceptual difficulty. A single word-list choice or outer-border convention can turn a 0% vision bottleneck into a 100% shortcut, which is why every new generator should be tested empirically against frontier models alongside a matched control before being labeled "hard."

---

## Limitations and what comes next

Three gaps remain before treating this as a finished leaderboard:

1. **Single frontier model family on `data_hard`.** Only Claude 5.5 (`opus`, `sonnet`, `haiku`) has been run on `data_hard` with `--hle-format` so far (plus `qwen2vl-2b` on core). Adding Gemini, GPT, and newer open VLMs via `run.py` or `inspect_task.py` will test whether the inverted profile and low RMS calibration error hold across model families.
2. **No direct human `.jsonl` baseline yet.** The 39 psychology studies anchor the underlying paradigms rather than these exact 746 or 140 renderings. Collecting even a small human cohort via `play.html` (both untimed and ecological timed) will put human and VLM calibration on the exact same axes.
3. **Tightening Hard v2.** Replacing English words with random alphanumeric strings in `hard_stretched_text`, opening all 8 boundary exits with internal partitions in `hard_maze_entry`, and increasing glyph crowding in `hard_visual_search` removes all three shortcuts found above.

### Beyond vision: narrative salience annotation under sycophancy pressure

The BrainGamesBench results leave a natural next question for the **Google DeepMind × Kaggle Benchmarks** program: *outside of low-level vision, where do humans still outperform frontier agents?*

One strong candidate is **structural story annotation under adversarial sycophancy pressure**. Asking a model to rank the most important sentences in a story sounds subjective until you ground importance in discourse psychology. **Trabasso and Sperry (1985)** showed that human sentence-importance ratings track **causal network connectivity**, meaning sentences on the main *goal → attempt → outcome* chain whose deletion breaks the plot. That lets us build stories pairing understated, causally load-bearing pivot sentences against vivid "purple-prose" dead-end decoys with zero causal links to the ending, and test agents in multi-turn chats under authoritative pushback (Sharma et al., 2024). Pairing decoy pushes with valid-correction controls ensures neither sycophantic capitulation nor blind stubbornness can game the score.

---

## Selected primary references

- **Adelson, E. H. (1993).** Perceptual organization and the judgment of brightness. *Science*, 262(5142), 2042 to 2044.
- **Asch, S. E. (1956).** Studies of independence and conformity: I. A minority of one against a unanimous majority. *Psychological Monographs*, 70(9), 1 to 70.
- **Barlow, H. B., and Reeves, B. C. (1979).** The versatility and absolute efficiency of detecting mirror symmetry in random dot displays. *Vision Research*, 19(7), 783 to 793.
- **Bruce, V., et al. (1999).** Verification of face identities from images captured on video. *Journal of Experimental Psychology: Applied*, 5(4), 339 to 360.
- **Casscells, W., Schoenberger, A., and Graboys, T. B. (1978).** Interpretation by physicians of clinical laboratory results. *New England Journal of Medicine*, 299(18), 999 to 1001.
- **Crowe, D. A., Averbeck, B. B., Chafee, M. V., Anderson, J. H., and Georgopoulos, A. P. (2000).** Mental maze solving. *Journal of Cognitive Neuroscience*, 12(5), 813 to 827.
- **Frederick, S. (2005).** Cognitive reflection and decision making. *Journal of Economic Perspectives*, 19(4), 25 to 42.
- **Gilovich, T., Vallone, R., and Tversky, A. (1985).** The hot hand in basketball: On the misperception of random sequences. *Cognitive Psychology*, 17(3), 295 to 314.
- **Granberg, D., and Brown, T. A. (1995).** The Monty Hall dilemma. *Personality and Social Psychology Bulletin*, 21(7), 711 to 723.
- **Guan, T., et al. (2024).** HallusionBench: An advanced diagnostic suite for entangled language hallucination and visual illusion in large vision-language models. *CVPR 2024*.
- **Johansson, P., Hall, L., Sikström, S., and Olsson, A. (2005).** Failure to detect mismatches between intention and outcome in a simple decision task. *Science*, 310(5745), 116 to 119.
- **Liu, J., Li, J., Feng, L., Li, L., Tian, J., and Lee, K. (2014).** Seeing Jesus in toast: Neural and behavioral correlates of face pareidolia. *Cortex*, 53, 60 to 77.
- **Lung, C. T., and Dominowski, R. L. (1985).** Effects of strategy instructions and practice on nine-dot problem solving. *JEP: Learning, Memory, and Cognition*, 11(4), 804 to 811.
- **Oliva, A., Torralba, A., and Schyns, P. G. (2006).** Hybrid images. *ACM Transactions on Graphics (SIGGRAPH 2006)*, 25(3), 527 to 530.
- **Phan, L., et al. (2025).** Humanity's Last Exam. Center for AI Safety and Scale AI (*arXiv:2501.14249*).
- **Rahmanzadehgervi, P., et al. (2024).** Vision language models are blind. *ACCV 2024*.
- **Roediger, H. L., and McDermott, K. B. (1995).** Creating false memories: Remembering words not presented in lists. *JEP: Learning, Memory, and Cognition*, 21(4), 803 to 814.
- **Shahgir, H. S., et al. (2024).** IllusionVQA: A challenging optical illusion dataset for vision language models. *COLM 2024*.
- **Sharma, M., et al. (2024).** Towards understanding sycophancy in language models. *ICLR 2024*.
- **Shepard, R. N. (1990).** *Mind Sights: Original Visual Illusions, Ambiguities, and Other Anomalies*. W. H. Freeman.
- **Simons, D. J., and Chabris, C. F. (1999).** Gorillas in our midst: Sustained inattentional blindness for dynamic events. *Perception*, 28(9), 1059 to 1074.
- **Trabasso, T., and Sperry, L. L. (1985).** Causal relatedness and importance of story events. *Journal of Memory and Language*, 24(5), 595 to 611.
- **Wagemans, J. (1995).** Detection of visual symmetries. *Spatial Vision*, 9(1), 9 to 32.
- **Wason, P. C. (1968).** Reasoning about a rule. *Quarterly Journal of Experimental Psychology*, 20(3), 273 to 281.
- **Witkin, H. A., Oltman, P. K., Raskin, E., and Karp, S. A. (1971).** *A Manual for the Embedded Figures Tests*. Consulting Psychologists Press.
