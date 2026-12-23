---
layout: post
title: "The inverted cognitive profile of frontier vision models"
dek: "Auditing visual perception, counterfactual reasoning, and Humanity's Last Exam calibration across 90 Brain Games puzzles and 39 primary psychology studies"
date: 2026-12-22
tag: "Evaluation, vision"
section: technical
math: true
thumb: /assets/images/braingamesbench/fig1_inverted_profile.png
image: /assets/images/braingamesbench/fig1_inverted_profile.png
image_alt: "Paired accuracy chart comparing published human psychology studies against Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 across counterfactual reasoning tasks and static visual routines."
image_caption: "<strong>The inverted cognitive profile.</strong> On symbolic and counterfactual cognitive tasks where humans score 5–33% in published studies (top, blue), frontier models score 98–100% even after textbook templates are broken. On directly comparable static visual routines where humans score 66–99% (bottom, rose), the same models drop to 0–50%."
permalink: /writing/braingamesbench/
excerpt: "I built a 90-game procedural benchmark grounded in 39 primary cognitive psychology studies and formatted to Humanity's Last Exam standards. On BrainGamesBench-Hard, Claude 5.5 models score 98–100% on counterfactual reasoning puzzles that defeat humans, collapse to 0–50% on low-level visual routines humans solve effortlessly, and still maintain an 8.0–9.5% RMS calibration error because they accurately recognize when they cannot see."
---

**TL;DR.** I built **BrainGamesBench**, a procedural suite of 90 visual, attentional, mnemonic, spatial, and cognitive-reasoning puzzles formatted to match **Humanity's Last Exam (`cais/hle`)**—complete with composite multi-frame contact sheets, 0–100% confidence elicitation, RMS calibration error, public and private held-out splits with distinct canary GUIDs, an Inspect AI runner, and a 39-study primary-source psychophysics reference database. On the 80-game core suite (746 items), Claude Sonnet 5.5 and Opus 5.5 saturate at chance-adjusted scores of 91 and 90, hitting 98–100% on logic and probability. To test whether that ceiling is textbook memorization or genuine computation, I built **BrainGamesBench-Hard** (140 items, 20 games), pairing six freshly parameterized counterfactual reasoning tasks against the hardest perceptual tasks. **The result is an inverted cognitive profile.** On all 60 counterfactual logic items—modified Monty Hall, Wason selection, Cognitive Reflection Test, two-stage Bayes, urn/mixture streaks, and shifted 4×4 nine-dots—Opus and Sonnet scored **60/60 (100%)** and Haiku scored **59/60 (98.3%)**. On the 40 hard static visual items (levels 4–5 of anamorphic text, all-open mazes, face-in-noise pareidolia, mirror symmetry, embedded figures, and hybrid letters), the exact same models collapsed to **19/40 (47.5%)**, **18/40 (45.0%)**, and **12/40 (30.0%)**—precisely where psychophysics studies report 66–99% human accuracy. Surprisingly, unlike classic HLE overconfidence, these models know when they cannot see: Opus drops from **87.9% confidence on right answers to 33.0% on wrong answers**, yielding an **8.0% HLE RMS calibration error** (Sonnet 8.7%, Haiku 9.5%). Along the way, an audit of three new visual generators caught unintended language-prior and boundary shortcuts that inflated accuracy from 0–50% to 97–100%.

---

## Why build a benchmark out of cognitive illusions and brain games?

Most multimodal benchmarks test semantic recognition or textbook problem solving: identify a species in a photograph, read a chart, solve an olympiad diagram. Frontier vision-language models (VLMs) are now strong enough on those tasks that broad academic benchmarks saturate quickly, which is why projects like **Humanity's Last Exam** (Phan et al., 2025) and the **Google DeepMind × Kaggle Benchmarks** initiative (*Measuring Progress Toward AGI*) have shifted evaluation toward targeted cognitive faculties—perception, attention, memory, spatial reasoning, executive logic, and metacognitive calibration—under contamination-resistant protocols.

Classic cognitive psychology experiments offer an unusually sharp lens onto those faculties for two reasons. First, each task isolates a specific computational mechanism—visual curve tracing, mirror-symmetry detection, figure-ground disembedding, base-rate updating, conditional falsification—rather than blending world knowledge with vision. Second, decades of primary psychophysics and behavioral economics papers already tell us *where human cognition breaks down* and *where human vision is effortless*.

I started by turning 80 puzzle families inspired by the *Brain Games* episode list and classic experimental psychology into **fully procedural, pixel-verifiable generators** (`generate.py`, `show_visual.py`, `show_text.py`, `show_more.py`), each spanning up to five difficulty levels with a deterministic ground-truth key and automated unit tests checking that every answer is recoverable directly from the rendered pixels (currently 288 passing pytest checks). Nothing copies copyrighted show footage, artwork, or wording; every stimulus is synthesized from scratch with seeded random number generators so fresh unseen splits take one command.

To make the suite interoperable with frontier evaluation harnesses, I brought the export pipeline (`export_hle.py`), runner (`run.py`), scorer (`report.py`), and Inspect AI task (`inspect_task.py`) to parity with **Humanity's Last Exam (`cais/hle`)**:

- **Exact schema + composite multi-frame images:** Preserves all ten `cais/hle` columns (`id`, `question`, `image`, `answer`, `answer_type`, `author_name`, `rationale`, `raw_subject`, `category`, `canary`) in both JSONL and Zstd Parquet. Because 96 core puzzles are multi-frame sequences (change detection, multiple-object tracking, shell game, pass counting, choice blindness) and strict single-image HLE runners read only the `image` field, `export_hle.py` composites multi-frame items into labeled contact sheets (`Frame 1 of N`, …) inside `image` while retaining full-resolution frames in `images`.
- **Public and private held-out splits:** Exports the 746-item public core split (`hle_format/test.parquet`), an independent 392-item private held-out split (`seed=9001`, distinct private canary GUID), and the 140-item BrainGamesBench-Hard split (`hle_format/hard.parquet`).
- **Confidence and calibration:** Prompts models in the HLE three-field format (`Explanation / Exact Answer / Confidence: 0–100%`) and scores adaptive-bin RMS calibration error alongside accuracy.

---

## Core saturation and the illusion-recitation control

Because different games have different guessing floors (from 0% on open numeric or string answers up to 50% on binary tasks), `report.py` summarizes overall performance as the mean chance-adjusted score across games:

$$\text{Score} = \frac{100}{|G|} \sum_{g \in G} \frac{1}{|I_g|} \sum_{i \in I_g} \frac{\mathbb{I}[\hat{y}_i = y_i] - c_i}{1 - c_i},$$

where $G$ is the set of games, $I_g$ is the items in game $g$, and $c_i \in [0, 0.5]$ is the analytical chance accuracy of item $i$. A score of 0 equals random guessing and 100 is perfect.

On the 80-game core suite (746 items, run prior to enabling `--hle-format` confidence prompting), frontier Claude models are nearly saturated while a small 2B open vision model sits near the guessing floor:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>Score</th><th>Correct</th><th>95% Wilson CI</th><th>Attention</th><th>Perception &amp; illusions</th><th>Memory</th><th>Spatial</th><th>Logic &amp; prob.</th><th>Judgement &amp; social</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>91</td><td>681/746</td><td>89–93%</td><td>91%</td><td>83%</td><td>90%</td><td>96%</td><td>98%</td><td>94%</td></tr>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>90</td><td>684/746</td><td>89–93%</td><td>93%</td><td>84%</td><td>89%</td><td>94%</td><td>100%</td><td>91%</td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>82</td><td>631/746</td><td>82–87%</td><td>84%</td><td>72%</td><td>83%</td><td>86%</td><td>98%</td><td>92%</td></tr>
    <tr><td><strong>Qwen2-VL-2B</strong></td><td>2</td><td>107/746</td><td>12–17%</td><td>6%</td><td>27%</td><td>17%</td><td>13%</td><td>4%</td><td>18%</td></tr>
  </tbody>
</table>
</div>

Even on the core suite, the six-category breakdown exposes an unmistakable asymmetry. **Logic and probability is completely saturated at 98–100% across Haiku, Sonnet, and Opus**, whereas **Perception and illusions lags 14–26 percentage points behind** (72–84%).

One methodological check worth highlighting is the **illusion-recitation control**. Across the six geometric and luminance illusions (`line_length` Müller-Lyer, `circle_size` Ebbinghaus, `brightness` simultaneous contrast, `table_tops` Shepard tables, `strange_room` Ames perspective, and `plate_size` Delboeuf), only about one-third of pairs are physically equal. The remaining two-thirds genuinely differ—sometimes in the direction *opposite* the textbook illusion. This separates two distinct errors:

- **Fooled:** The two targets are physically equal, and the model picks the side favored by the human illusion.
- **Recited:** The two targets genuinely differ, and the model answers `"same"` as though reciting a textbook fact about optical illusions without measuring the image.

On the 69 core illusion items (24 equal, 45 unequal), **frontier Claude models are rarely fooled (0–1/24), and their errors lean slightly toward textbook recitation** (Sonnet 2/45, Opus 4/45, Haiku 6/45), whereas Qwen2-VL-2B is frequently fooled (12/24) and never recites (0/45).

---

## Breaking memorization: BrainGamesBench-Hard

A 98–100% score on canonical Monty Hall, Wason card selection, Bayesian screening, Cognitive Reflection Test, and nine-dots puzzles immediately raises the standard contamination critique: *have frontier models simply memorized the textbook answers?*

To test that directly, I built **BrainGamesBench-Hard** (`data_hard/`, 140 items across 20 games), composed of three distinct slices:

1. **Six counterfactual cognitive paradigms (60 items, levels 1–5):**
   - `cf_monty_hall`: breaks the "always switch" rule using three provably distinct host policies—an *oblivious* host who randomly opens $k$ doors that happen to be empty ($P(\text{win}\mid\text{switch}) = \frac{1}{n-k}$, equal to staying), a *skewed-prior* game where Door 1 can beat switching, and a *strategic* host who only offers a switch with probability $p_{\text{hit}}$ vs. $p_{\text{miss}}$ depending on whether you chose the prize.
   - `cf_wason_rule`: breaks the memorized "$P$ and $\neg Q$" reflex by switching among negated consequents ($P \to \neg Q$), biconditionals ($P \leftrightarrow Q$), reversed conditionals ($Q \to P$), and starred exemption clauses.
   - `cf_crt`: breaks memorized Cognitive Reflection Test reflexes ("5 cents", "47 days") with no-trick direct totals, multiplicative systems, linear rather than exponential lake growth, and parallel warmup-time machine rates.
   - `cf_bayes_chain`: two-stage sequential screening with conditionally independent tests (positive then positive, or positive then negative).
   - `cf_urn_streak`: mixes i.i.d. trials, sampling without replacement (negative autocorrelation), and a hidden two-coin Bayesian mixture (genuine positive "hot hand" updating).
   - `cf_nine_dots`: shifted and scaled non-canonical dot geometries (3×4 in 5 strokes, 4×4 in 6 strokes extending outside the grid, and 10-dot L-grids in 4 strokes), verified geometrically with continuous polyline distance checks.
2. **Four new hard visual/spatial generators (40 items, levels 1–5):** `hard_stretched_text`, `hard_maze_entry`, `hard_visual_search`, and `hard_cube_net` (random rotated/mirrored cube nets followed by 2–5 sequential 90° table rolls).
3. **Ten non-saturated base visual/perceptual games at levels 4–5 (40 items):** `stretched_text`, `maze_entry`, `two_in_one`, `anchored_guess`, `ghost_faces`, `hidden_shape`, `visual_search`, `symmetry`, `color_swatches`, and `table_tops`.

I ran Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on all 140 items with `--hle-format` (zero failed calls, zero missing answer lines). Overall chance-adjusted scores dropped by roughly 20 points relative to the core suite:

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

**Two clean findings fall straight out of this table.**

First, **frontier models are genuinely computing the counterfactual symbolic logic—not reciting memorized templates.** On `cf_monty_hall-L3-01` (5 doors, 3 opened by a strategic host offering a switch with probability 1 when Door 1 wins vs. 2/5 when Door 1 is empty), Opus writes out the exact Bayesian derivation and lands on `8/13`:

> *"1. Prior: P(Door 1 has the prize) = 1/5, and P(Door 1 is empty) = 4/5. 2. Chance the host opens 3 empty doors and offers a switch: if Door 1 has the prize: 1/5 × 1 = 5/25; if Door 1 is empty: 4/5 × 2/5 = 8/25. 3. Total chance of seeing an offer = 13/25. 4. … P(win by switching | offer) = 8/13."*

Across all 60 counterfactual items—including shifted 4×4 nine-dot coordinate geometries and exact fractional posteriors like `1921/3410` and `4721/6370` on Bayesian coin mixtures—Opus and Sonnet did not miss a single question, and Haiku missed only one (`cf_wason_rule-L4-00`).

Second, **the exact same models collapse on low-level static visual routines.** Across the 40 hard perceptual items (`base L4–5 visual`), Opus scored **47.5%**, Sonnet **45.0%**, and Haiku **30.0%**. None of the three models got a single random anamorphic string right (`stretched_text`: 0/4 each), Opus and Sonnet missed every hard face-in-noise trial (`ghost_faces`: 0/4 each, Haiku 1/4), and orthogonal maze tracing fell to 2/4 for Opus and 1/4 for Sonnet and Haiku.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig3_visual_failures_grid.png" alt="Four BrainGamesBench-Hard stimuli where Claude Opus, Sonnet, and Haiku fail: stretched_text, maze_entry, ghost_faces, and symmetry." loading="lazy">
  <figcaption><strong>Real failure stimuli from BrainGamesBench-Hard.</strong> Top left: anamorphic random alphanumeric string (<code>TALJ6RDR</code>), missed by all three models at 3–5% confidence. Top right: all-open-exit orthogonal maze (truth <code>A</code>), missed by all three models. Bottom left: face pareidolia in visual noise (real face in panel 2), where Opus and Sonnet hallucinated a face in panel 1. Bottom right: mirror symmetry detection (truth <code>A</code>), where Opus picked <code>C</code>.</figcaption>
</figure>

Reading the failure traces shows *how* vision breaks down:

- **Artificial pareidolia (`ghost_faces-L4-00`, truth: panel 2):** Opus picks panel 1 (pure noise) at 35% confidence, describing specific hallucinated coordinates: *"Panel 1 is my choice because its upper-right area shows a faint curved oval outline. Inside that outline are two closely spaced, roughly level dark blobs, near (245, 150) and (285, 140), which could be the eyes, with darker patches below that could be a mouth."*
- **Textbook-prior override (`table_tops-L4-00`, truth: `left`):** Opus estimates corner coordinates by eye and actually measures the left tabletop as longer (*"about 217 px long"* vs. *"about 212 px"*), yet overrides its own measurement and answers `same` at **72% confidence**.
- **Near-miss glyph confusion (`stretched_text-L5-00`, truth: `TALJ6RDR`):** Opus recovers 7 of 8 stretched characters (`TALJSRDR`), misreading `6` as `S`, and explicitly flags its guess at **5% confidence**.

---

## Grounding against 39 primary human psychology studies

The TV show *Brain Games* released no quantitative dataset, so I assembled a machine-readable reference database (`human_literature.json`, summarized in `HUMAN_BASELINES.md`) mapping **39 BrainGamesBench games across all six categories** to their primary peer-reviewed psychology and vision-science studies, complete with DOIs, sample sizes, and exact reported outcomes.

**A critical caveat before comparing numbers:** published psychology studies are **paradigm references, not direct human baselines** on these static benchmark items. Many classic experiments relied on surprise, live social confederates, or 200-millisecond exposure limits that disappear when a VLM receives all frames simultaneously with an explicit prompt. Every study in `human_literature.json` therefore carries an explicit **modality-gap tag** (`live_surprise`, `timed_exposure`, `social_confederates`, `perceptual_magnitude`, `static_visual`, `text_reasoning`, `open_ended_drawing`, `cultural_association`).

Even once you restrict attention strictly to **modality-matched tasks** (`text_reasoning` for counterfactual logic and `static_visual` for perceptual routines), the inversion between humans and frontier VLMs is stark:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Task</th><th>Primary study</th><th>Modality tag</th><th>Published human performance</th><th>Opus / Sonnet / Haiku</th></tr></thead>
  <tbody>
    <tr><td>Nine-dots (<code>cf_nine_dots</code>)</td><td>Lung &amp; Dominowski (1985); Öllinger et al. (2014)</td><td><code>text_reasoning</code></td><td>0–5% unaided solve rate</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Wason card rule (<code>cf_wason_rule</code>)</td><td>Wason (1968); Stanovich &amp; West (1998)</td><td><code>text_reasoning</code></td><td>&lt;10% (~4–10%) on abstract rules</td><td>10/10 · 10/10 · 9/10</td></tr>
    <tr><td>Hot-hand / streaks (<code>cf_urn_streak</code>)</td><td>Gilovich, Vallone &amp; Tversky (1985), <em>N</em> = 100</td><td><code>text_reasoning</code></td><td>91% believed streak fallacy (~9% correct)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Monty Hall (<code>cf_monty_hall</code>)</td><td>Granberg &amp; Brown (1995), <em>N</em> = 228; Saenen et al. (2018)</td><td><code>text_reasoning</code></td><td>~13% switch on first exposure (79–87% stay)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Bayesian screening (<code>cf_bayes_chain</code>)</td><td>Casscells et al. (1978), <em>N</em> = 60; Gigerenzer &amp; Hoffrage (1995)</td><td><code>text_reasoning</code></td><td>18.3% (11/60) physicians correct (45% answered 95%)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>CRT (<code>cf_crt</code>)</td><td>Frederick (2005), <em>N</em> = 3,428 across 35 studies</td><td><code>text_reasoning</code></td><td>Mean 1.24/3 (~30–35% on bat-and-ball)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Invisible Gorilla (<code>unexpected_visitor</code>)</td><td>Simons &amp; Chabris (1999), <em>N</em> = 192</td><td><code>live_surprise</code></td><td>54% noticed overall (42% opaque gorilla)</td><td>9/9 · 9/9 · 9/9 (core)</td></tr>
    <tr><td>DRM false memory (<code>false_memory</code>)</td><td>Roediger &amp; McDermott (1995), <em>N</em> = 66</td><td><code>timed_exposure</code></td><td>40–55% false recall; 81% false recognition</td><td>9/9 · 9/9 · 9/9 (core)</td></tr>
    <tr><td>Unfamiliar face match (<code>face_match</code>)</td><td>Bruce et al. (1999), <em>N</em> = 40–80/exp</td><td><code>static_visual</code></td><td>~70% accuracy on simultaneous photo arrays</td><td>7/9 · 7/9 · 7/9 (core)</td></tr>
    <tr><td>Embedded figures (<code>hidden_shape</code> L4–5)</td><td>Witkin et al. (1971), GEFT adult norms</td><td><code>static_visual</code></td><td>~61–89% (11–16/18) field-independent adults</td><td><strong>2/4 · 2/4 · 1/4</strong></td></tr>
    <tr><td>Face pareidolia (<code>ghost_faces</code> L4–5)</td><td>Liu et al. (2014), <em>Cortex</em>, <em>N</em> = 20</td><td><code>static_visual</code></td><td>34% illusory faces in noise (66% rejection)</td><td><strong>0/4 · 0/4 · 1/4</strong></td></tr>
    <tr><td>Mirror symmetry (<code>symmetry</code> L4–5)</td><td>Barlow &amp; Reeves (1979); Wagemans (1995)</td><td><code>static_visual</code></td><td>Effortless vertical detection in &le;100 ms</td><td><strong>1/4 · 2/4 · 2/4</strong></td></tr>
    <tr><td>Mental maze solving (<code>maze_entry</code> L4–5)</td><td>Crowe et al. (2000), <em>J. Cogn. Neurosci.</em>, <em>N</em> = 13</td><td><code>static_visual</code></td><td><strong>&gt;99%</strong> self-paced orthogonal maze accuracy</td><td><strong>2/4 · 1/4 · 1/4</strong></td></tr>
  </tbody>
</table>
</div>

This pattern echoes recent VLM vision audits—**VLMs Are Blind** (Rahmanzadehgervi et al., 2024: ~100% expected human accuracy vs. 58–77% VLM on geometric overlap and counting), **IllusionVQA** (Shahgir et al., 2024: 91.0% human comprehension and 100% soft localization vs. 49–67% VLM), and **HallusionBench** (Guan et al., 2024)—while placing those visual blind spots directly beside counterfactual cognitive tasks where the same models operate far above human norms.

To support *direct* human baselines on these exact puzzles rather than literature proxies alone, `play.py` builds a standalone HTML test (`play.html`) with a 0–100% confidence slider, a 10-minute 24-item stratified mode, and an **ecological single-pass timed mode** that plays multi-frame sequences once at 750 ms per frame and then hides them so humans cannot treat working-memory items as static lookup.

---

## Calibration under Humanity's Last Exam protocol: models know when they cannot see

In **Humanity's Last Exam**, raw accuracy is only half of the scorecard. Because frontier models frequently hallucinate confidently on hard academic questions, HLE prompts every model for a stated confidence $c_i \in [0, 100]$ and measures **adaptive-bin Root Mean Square Calibration Error**:

$$\text{RMS-CE} = 100 \times \sqrt{\sum_{b=1}^{B} \frac{|B_b|}{N}\left(\bar{y}_b - \bar{c}_b\right)^2},$$

where predictions are sorted by confidence and partitioned into equal-mass bins $B_1, \dots, B_B$, with $\bar{y}_b$ the empirical accuracy and $\bar{c}_b$ the mean stated confidence (on $[0, 1]$) in bin $b$. Lower is better.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig2_calibration_reliability.png" alt="Left: HLE reliability diagram for Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on BrainGamesBench-Hard. Right: mean stated confidence on correct versus wrong answers." loading="lazy">
  <figcaption><strong>HLE calibration on BrainGamesBench-Hard (n = 140).</strong> Left: quantile reliability curves stay close to the perfect-calibration diagonal, with slight underconfidence in the mid-high bins (RMS-CE 8.0–9.5%). Right: all three models show a ~50–55 percentage point drop in stated confidence when they get a visual item wrong.</figcaption>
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

**This was the most surprising finding in the whole run.** On text-heavy academic exams like HLE, frontier models have historically suffered severe overconfidence (high RMS calibration errors caused by assigning 80–95% confidence to wrong answers). On BrainGamesBench-Hard's perceptual failures, **Claude 5.5 models exhibit strong metacognitive awareness of visual illegibility**:

- On unreadable anamorphic strings (`stretched_text` L5) and near-threshold hue grids (`color_swatches` L5), Opus, Sonnet, and Haiku drop their confidence to **1–8%**.
- On hard mazes and visual noise, confidence clusters around **20–35%**—close to the true chance floor.
- High-confidence errors do still happen, and they are informative: Opus's two highest-confidence mistakes were **72%** on a hybrid spatial-frequency letter (`two_in_one-L5-00`, guessing `X, M` for `K, M`) and **72%** on Shepard tabletops (`table_tops-L4-00`, reciting `"same"`), while Haiku peaked at **90%** on `two_in_one-L5-01`. In other words, models recognize when an image looks noisy or stretched, but remain overconfident when an illusion or frequency band presents a crisp, misleading percept.

---

## Auditing our own benchmark: how three "hard" generators leaked shortcuts

Running live frontier models on `data_hard/` caught an embarrassing—and instructive—benchmark design failure in three of the four new visual generators I wrote for `hard_suite.py`.

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig4_shortcut_audit.png" alt="Left: 6-category accuracy on the 80-game core suite. Right: comparison of three new hard generators with unintended shortcuts against their shortcut-free base L4-5 counterparts." loading="lazy">
  <figcaption><strong>Core saturation and the BrainGamesBench-Hard shortcut audit.</strong> Left: on the 746-item core suite, Logic &amp; probability sits at 98–100% while Perception &amp; illusions lags. Right: three newly written visual generators accidentally introduced shortcuts that lifted mean Opus/Sonnet/Haiku accuracy from 0–50% to 97–100%.</figcaption>
</figure>

Comparing the three new visual generators directly against their base L4–5 counterparts (which sit in the exact same `data_hard` split) explains why every single shortcut happened:

1. **Language-prior rescue (`hard_stretched_text`: 100% vs. base `stretched_text`: 0%).** Even at 14× vertical stretch, `hard_stretched_text` sampled real English words (`PHOTON`, `HORIZON`, `BEACON`). Once a VLM decodes two or three letters plus word length, its language prior snaps to the exact word. Base `stretched_text` uses random alphanumeric strings (`TALJ6RDR`, `XV9PZKRT`), eliminating the language prior—and accuracy drops from 100% to 0%.
2. **Boundary-gap shortcut (`hard_maze_entry`: 97% vs. base `maze_entry`: 33%).** To make verification easy, `hard_maze_entry` drew a closed outer wall with only *one* open exit among labels A–H. A VLM never has to trace a single corridor from the star: it can simply scan the outer perimeter for the one break in the border. Base `maze_entry` opens *all* labeled boundary entrances and uses internal dead-end walls to isolate the true path, forcing genuine visual tracing—and accuracy drops from 97% to 33%.
3. **Salience shortcut (`hard_visual_search`: 100% vs. base `visual_search` L4–5: 50%).** Although `hard_visual_search` scaled up to a 12×12 triple-conjunction grid, each cell remained large, upright, and high-contrast. Base `visual_search` L4–5 packs smaller, crowded glyphs where visual binding actually breaks down.

**The lesson for benchmark construction is simple:** procedural complexity is not perceptual difficulty. A single word-list choice or outer-border convention can turn a 0% vision bottleneck into a 100% shortcut, which is why every new generator should be empirically audited against frontier models alongside a matched control before being labeled "hard."

---

## Limitations and what comes next

Three limitations in the current results need to be closed before treating this as a finished leaderboard:

1. **Single frontier model family on `data_hard`.** Only Claude 5.5 (`opus`, `sonnet`, `haiku`) has been evaluated on `data_hard` with `--hle-format` so far (plus `qwen2vl-2b` on core). Adding Gemini, GPT, and newer open VLMs via `run.py` or `inspect_task.py` is necessary to confirm whether the inverted profile and low RMS calibration error hold across model families.
2. **No direct human `.jsonl` baseline yet.** The 39 psychology studies anchor the underlying paradigms, not these exact 746 or 140 renderings; collecting even a small human cohort via `play.html` (both untimed and ecological timed) will let us plot human vs. VLM calibration directly on the same items.
3. **Tightening Hard v2.** Replacing English words with random alphanumeric strings in `hard_stretched_text`, opening all 8 boundary exits with internal partitions in `hard_maze_entry`, and increasing glyph crowding in `hard_visual_search` will remove the three shortcuts audited above.

### Beyond vision: narrative salience annotation under sycophancy pressure

The BrainGamesBench results leave a natural question for the **Google DeepMind × Kaggle Benchmarks** agenda: *outside of low-level vision, where do humans still systematically outperform frontier agents?*

One promising candidate is **structural story annotation under adversarial sycophancy pressure**. Asking a model to "rank the most important sentences in a story" sounds subjective at first glance, until you ground importance in discourse psychology: **Trabasso & Sperry (1985)** showed that human sentence-importance ratings track **causal network connectivity**—sentences on the main *goal → attempt → outcome* chain whose deletion breaks the plot. That lets us construct stories pairing understated, causally load-bearing pivot sentences against stylistically vivid "purple-prose" dead-end decoys with zero causal links to the ending, and evaluate agents in multi-turn chats (`kbench.chats.new`) under authoritative pushback (Sharma et al., 2024)—paired with valid-correction controls so neither sycophantic capitulation nor blind stubbornness can game the score.

---

## Reproducibility & artifacts

Everything in this post comes directly from the benchmark codebase and logged JSONL traces:

- **Generators & suites:** `generate.py` (`--suite core|hard|all`), `show_visual.py`, `show_text.py`, `show_more.py`, `hard_suite.py`
- **HLE & Inspect AI parity:** `export_hle.py` (`hle_format/{test,hard,private_heldout}.{jsonl,parquet}`), `run.py --hle-format`, `report.py`, `inspect_task.py`
- **Human baselines:** `human_literature.json` (39 primary studies), `HUMAN_BASELINES.md`, and `play.py` / `play.html`
- **Verification:** `python3 -m pytest -q` (288/288 tests passing, including Monte Carlo checks for counterfactual probabilities, flood-fill pixel checks for mazes, and 3D normal checks for cube nets).

## Selected primary references

- **Adelson, E. H. (1993).** Perceptual organization and the judgment of brightness. *Science*, 262(5142), 2042–2044.
- **Asch, S. E. (1956).** Studies of independence and conformity: I. A minority of one against a unanimous majority. *Psychological Monographs*, 70(9), 1–70.
- **Barlow, H. B., & Reeves, B. C. (1979).** The versatility and absolute efficiency of detecting mirror symmetry in random dot displays. *Vision Research*, 19(7), 783–793.
- **Bruce, V., et al. (1999).** Verification of face identities from images captured on video. *Journal of Experimental Psychology: Applied*, 5(4), 339–360.
- **Casscells, W., Schoenberger, A., & Graboys, T. B. (1978).** Interpretation by physicians of clinical laboratory results. *New England Journal of Medicine*, 299(18), 999–1001.
- **Crowe, D. A., Averbeck, B. B., Chafee, M. V., Anderson, J. H., & Georgopoulos, A. P. (2000).** Mental maze solving. *Journal of Cognitive Neuroscience*, 12(5), 813–827.
- **Frederick, S. (2005).** Cognitive reflection and decision making. *Journal of Economic Perspectives*, 19(4), 25–42.
- **Gilovich, T., Vallone, R., & Tversky, A. (1985).** The hot hand in basketball: On the misperception of random sequences. *Cognitive Psychology*, 17(3), 295–314.
- **Granberg, D., & Brown, T. A. (1995).** The Monty Hall dilemma. *Personality and Social Psychology Bulletin*, 21(7), 711–723.
- **Guan, T., et al. (2024).** HallusionBench: An advanced diagnostic suite for entangled language hallucination and visual illusion in large vision-language models. *CVPR 2024*.
- **Johansson, P., Hall, L., Sikström, S., & Olsson, A. (2005).** Failure to detect mismatches between intention and outcome in a simple decision task. *Science*, 310(5745), 116–119.
- **Liu, J., Li, J., Feng, L., Li, L., Tian, J., & Lee, K. (2014).** Seeing Jesus in toast: Neural and behavioral correlates of face pareidolia. *Cortex*, 53, 60–77.
- **Lung, C. T., & Dominowski, R. L. (1985).** Effects of strategy instructions and practice on nine-dot problem solving. *JEP: Learning, Memory, and Cognition*, 11(4), 804–811.
- **Oliva, A., Torralba, A., & Schyns, P. G. (2006).** Hybrid images. *ACM Transactions on Graphics (SIGGRAPH 2006)*, 25(3), 527–530.
- **Phan, L., et al. (2025).** Humanity's Last Exam. Center for AI Safety & Scale AI (*arXiv:2501.14249*).
- **Rahmanzadehgervi, P., et al. (2024).** Vision language models are blind. *ACCV 2024*.
- **Roediger, H. L., & McDermott, K. B. (1995).** Creating false memories: Remembering words not presented in lists. *JEP: Learning, Memory, and Cognition*, 21(4), 803–814.
- **Shahgir, H. S., et al. (2024).** IllusionVQA: A challenging optical illusion dataset for vision language models. *COLM 2024*.
- **Sharma, M., et al. (2024).** Towards understanding sycophancy in language models. *ICLR 2024*.
- **Shepard, R. N. (1990).** *Mind Sights: Original Visual Illusions, Ambiguities, and Other Anomalies*. W. H. Freeman.
- **Simons, D. J., & Chabris, C. F. (1999).** Gorillas in our midst: Sustained inattentional blindness for dynamic events. *Perception*, 28(9), 1059–1074.
- **Trabasso, T., & Sperry, L. L. (1985).** Causal relatedness and importance of story events. *Journal of Memory and Language*, 24(5), 595–611.
- **Wagemans, J. (1995).** Detection of visual symmetries. *Spatial Vision*, 9(1), 9–32.
- **Wason, P. C. (1968).** Reasoning about a rule. *Quarterly Journal of Experimental Psychology*, 20(3), 273–281.
- **Witkin, H. A., Oltman, P. K., Raskin, E., & Karp, S. A. (1971).** *A Manual for the Embedded Figures Tests*. Consulting Psychologists Press.
