---
layout: post
title: "The best student isn't the smartest, it's the most teachable"
dek: "Empirical evidence that showing factorized work beats passive chain-of-thought monitoring, even under weak-to-strong oversight"
date: 2026-12-22
tag: "AI safety, oversight"
section: technical
math: true
thumb: /assets/images/teachable-students/w2s_fig2_learning_curves.png
image: /assets/images/teachable-students/w2s_fig2_learning_curves.png
image_alt: "Weak-to-strong learning curves comparing Transparent Work with Atomic Teacher against Passive CoT Monitoring and Outcome-Only RFT."
permalink: /writing/teachable-students/
excerpt: "Across two matched 2x2 LoRA fine-tuning studies without oracle labels, training students to show atomic intermediate work lets a 14.6%-capable 1.5B teacher lift a 72.9% Qwen3-1.7B student to 91.7% and repair 75% of remaining errors on a 2.7x larger Qwen3-4B model, while passive CoT monitoring degrades performance."
---

> **Epistemic Status:** Two controlled LoRA fine-tuning studies run locally on open-weight models (`Qwen2.5-1.5B-Instruct`, `Qwen3-1.7B`, and `Qwen3-4B`) using zero-contamination multi-step state-machine benchmarks. Study 1 establishes the mechanism in a same-size regime. Study 2 extends it to **true weak-to-strong supervision**, where a **14.6%-capable 1.5B teacher** pushes a **72.9%-capable `Qwen3-1.7B` student to 91.7%** and catches 75% of remaining errors on a 2.7× larger `Qwen3-4B` model. All effects are statistically significant across both oversight and causal faithfulness, though extending from Markovian symbolic tasks to adversarial or non-factorizable alignment domains remains open.

---

## Summary

From a teacher's perspective, the best student is not the one who starts out smartest. It is the one who **shows their work transparently** so the teacher can pinpoint *where* reasoning broke and deliver clean corrections.

We test this across two matched 2×2 LoRA studies where the **Teacher never sees ground-truth answers or gold intermediate steps**:

1. **Study 1: Same-Size Self-Bootstrap (`Qwen2.5-1.5B` Teacher → `Qwen2.5-1.5B` Student, 4-Step 1-Variable Task)**
   - Zero-shot, *Free-Form CoT* (**41.7%**) and *Transparent Work* (**43.8%**) start nearly tied.
   - Yet the exact same frozen 1.5B Teacher achieves **92.7% error localization** and **87.3% repair accuracy** on Transparent Work versus **36.5% localization** and **9.6% repair** via Passive CoT Monitoring ($p = 4.9 \times 10^{-17}$).
   - After LoRA fine-tuning (`N = 80`), **Transparent + Atomic Teacher** climbs to **68.8%** (already beating all other arms at just `N = 20` with **60.4%**), while **Free-Form CoT + Passive Monitor** *degrades* from **41.7% → 25.0%** (−16.7 pp) because noisy passive-monitor repairs poison training.
2. **Study 2: True Weak-to-Strong Teaching (`Qwen2.5-1.5B` Teacher → `Qwen3-1.7B` and `Qwen3-4B` Students, 5-Step 3-Register ALU)**
   - The Weak Teacher (`Qwen2.5-1.5B-Instruct`) scores **0.0%** full-task CoT and **14.6%** full-task Transparent on this harder task, yet still gets **98.3% (59/60)** on isolated single-step checks.
   - **Weak-to-Strong LoRA Generalization (`Qwen3-1.7B`):** The 14.6%-capable Weak Teacher pushes `Qwen3-1.7B` from **72.9% → 85.4% (`N = 24`) → 91.7% (`N = 64`)**, cutting its error rate by **69%** and reaching **6.3× the Weak Teacher's own full-task accuracy**. Crucially, the format-only control (**Transparent + Outcome-Only RFT**) stays flat at **70.8%** ($p = 0.017$ vs. Weak Atomic Teacher).
   - **Cross-Scale Weak-to-Strong Oversight (`Qwen3-4B`, 2.7× larger):** On 24 held-out problems, the 14.6%-capable 1.5B Teacher catches and repairs **75.0% (3/4)** of `Qwen3-4B`'s remaining transparent errors (lifting post-oversight accuracy **83.3% → 95.8%**, $p = 0.023$), versus **0.0% (0/8)** repair accuracy when passively monitoring `Qwen3-4B`'s prose CoT.
3. **The shown work is causally load-bearing, not window dressing:** Corrupting Step 2's intermediate state by `+3` shifts the final answer **97 to 100%** of the time and propagates the exact downstream math **66.7%** (Study 1, $p = 0.0013$) and **90.9%** (Study 2, $p = 2.6 \times 10^{-7}$) of the time, compared with **9.1%** and **30.8%** for Passive CoT Monitoring.

---

## 1. Motivation: Active Transparency vs. Passive CoT Monitorability

Much of the current oversight literature treats Chain-of-Thought (CoT) as an alien internal monologue that a separate monitor must passively decode (*CoT monitorability*). That puts an asymmetric burden on oversight: the student reasons in whatever sprawling prose it prefers, and a weaker monitor must reconstruct what went wrong after the fact.

In real classrooms and in scalable oversight, we rely on a different dynamic: **verification is easier than generation only when the work is factored into locally checkable steps**. Even a teacher who *cannot* reliably solve a hard multi-step problem end-to-end can reliably spot and repair a single local error, *if and only if* the student exposes atomic intermediate states.

From a **training efficiency** angle, outcome-only supervision (passing or failing final answers, as in Rejection Sampling Fine-Tuning / STaR) discards the hardest problems, which are precisely the ones the student got wrong. Transparent work lets a weak teacher salvage failed rollouts into clean, on-policy gradient signal.

---

## 2. Experimental Design (Matched 2×2 Across Both Studies)

To isolate *teachability* from pure formatting gains, both studies use a matched **2×2 factorial design** where every arm starts from identical base weights, receives matched 1-shot prompts on the exact same demo problem, and uses the **exact same binary pass/fail check** on final answers during training:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Student Style</th><th>Outcome-Only (RFT / STaR)</th><th>Frozen LLM Teacher Repair (No Oracle Access)</th></tr></thead>
  <tbody>
    <tr><td><strong>Free-Form CoT</strong></td><td>LoRA fine-tuning on student's own self-correct prose traces only.</td><td>On failed attempts, frozen Teacher reads the prose CoT, predicts <code>FIRST_ERROR_STEP</code>, and writes a corrected prose trace. LoRA trains on self-correct plus repaired traces.</td></tr>
    <tr><td><strong>Transparent ("Show Your Work")</strong></td><td><em>Format Control:</em> Atomic step format (<code>Step k [OP]: in | calc =&gt; out</code>), LoRA trained only on self-correct traces.</td><td><em>Treatment:</em> On failed attempts, frozen Teacher verifies each explicit step atomically, retains the student's valid prefix up to the first mismatch, repairs from there, and LoRA trains on self-correct plus repaired traces.</td></tr>
  </tbody>
</table>
</div>

**Key anti-cheating constraint:** The Teacher never sees ground-truth answers or gold steps, and Teacher repairs are **never oracle-filtered** before fine-tuning. Noisy passive monitoring genuinely degrades the student, just as it would in real weak-to-strong deployment. All LoRA runs use `r=8, alpha=16` (`q_proj`, `v_proj`), assistant-only cross-entropy loss (prompt tokens masked with `-100`), 3 epochs, `lr=2e-4`, and a cosine schedule.

---

## 3. Study 1: Same-Size Proof-of-Concept (`Qwen2.5-1.5B` → `Qwen2.5-1.5B`)

**Task:** 4-step single-variable state machine (`ADD5`, `DOUBLE`, `STEP`, `WRAP`, `N_train = 80`, `N_test = 48`). Zero-shot, `Qwen2.5-1.5B-Instruct` solves 31 to 44% of full 4-step problems yet achieves **100.0% (32/32)** on isolated single-step checks.

### Oversight and Error Localization (Study 1)

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/fig1_teacher_oversight.png" alt="Same-Size Teacher Oversight: Passive CoT vs. Transparent Work" loading="lazy">
  <figcaption><strong>Study 1 oversight comparison.</strong> Exposing atomic intermediate steps lifts first-error localization from 36.5% to 92.7% and teacher repair accuracy from 9.6% to 87.3%.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Oversight Metric (Frozen <code>Qwen2.5-1.5B</code> Teacher)</th><th>Free-Form CoT + Passive Monitor</th><th>Transparent Work + Atomic Teacher</th><th>Fisher Exact <em>p</em></th></tr></thead>
  <tbody>
    <tr><td>Base Student Train Acc. (<code>N=80</code>)</td><td><strong>35.0%</strong> (28/80)</td><td>31.2% (25/80)</td><td>n/a</td></tr>
    <tr><td><strong>First-Error Localization Accuracy</strong></td><td>36.5% (19/52)</td><td><strong>92.7%</strong> (51/55)</td><td>6.2 × 10<sup>−10</sup></td></tr>
    <tr><td><strong>Teacher Repair Accuracy (No Oracle)</strong></td><td>9.6% (5/52)</td><td><strong>87.3%</strong> (48/55)</td><td>4.9 × 10<sup>−17</sup></td></tr>
    <tr><td><strong>Clean Training Yield (<code>N=80</code>)</strong></td><td>41.2% (33/80)</td><td><strong>91.2%</strong> (73/80)</td><td>1.2 × 10<sup>−11</sup></td></tr>
    <tr><td>Teacher Wall-Clock Time (MPS)</td><td>339.7s</td><td><strong>184.3s</strong> (1.8× faster)</td><td>n/a</td></tr>
  </tbody>
</table>
</div>

Even though the Transparent student starts *weaker* on the training pool (31.2% vs. 35.0%), exposing explicit intermediate states yields a **9.1× jump in repair accuracy** and turns a 31% student into a 91% clean training dataset.

#### Paired Example (Study 1, Problem #3)
> `Start: n=12 | Ops: ADD5 -> WRAP -> STEP -> ADD5` (Gold: `12 -> 17 -> 7 -> 4 -> 9`)

Both base students succeeded on Step 1 (`17`) and **failed identically on Step 2 (`WRAP` on `17`)**:
- **Passive CoT Teacher (1.5B):** Missed the Step 2 `WRAP` error, falsely blamed `FIRST_ERROR_STEP: 3`, wrote *"the student incorrectly states 17 - 3 = 14 as 14"*, and output `FINAL: 14` (**Wrong**).
- **Atomic Step Teacher (1.5B):** Verified Step 1 (`12+5=17` ✓), pinpointed **Step 2** (`17 > 15 -> 17 - 10 = 7`), and rolled forward atomically to `FINAL: 9` (**Exact Match**).

### 2×2 LoRA Training Efficiency and Faithfulness (Study 1)

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/fig2_learning_curves.png" alt="Study 1 2x2 LoRA Learning Curves" loading="lazy">
  <figcaption><strong>Study 1 learning curves.</strong> Transparent Work plus Atomic Teacher reaches 68.8% at N = 80, while Passive CoT Monitoring drops from 41.7% to 25.0%.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Condition (<code>N_test = 48</code>, matched 170-tok at <code>N=80</code>)</th><th><code>N = 0</code></th><th><code>N = 20</code></th><th><code>N = 40</code></th><th><code>N = 80</code></th><th>Δ (0 → 80)</th></tr></thead>
  <tbody>
    <tr><td>Free-Form CoT + Outcome-Only (RFT)</td><td>41.7%</td><td>39.6%</td><td>29.2%</td><td>45.8% (22/48)</td><td>+4.1 pp</td></tr>
    <tr><td>Free-Form CoT + Passive Monitor Teacher</td><td>41.7%</td><td>27.1%</td><td>18.8%</td><td><strong>25.0%</strong> (12/48)</td><td><strong>−16.7 pp</strong></td></tr>
    <tr><td>Transparent Work + Outcome-Only (Control)</td><td>43.8%</td><td>41.7%</td><td>43.8%</td><td>50.0% (24/48)</td><td>+6.2 pp</td></tr>
    <tr class="ft-hl"><td><strong>Transparent Work + Atomic Step Teacher</strong></td><td><strong>43.8%</strong></td><td><strong>60.4%</strong></td><td><strong>64.6%</strong></td><td><strong>68.8%</strong> (33/48)</td><td><strong>+25.0 pp</strong></td></tr>
  </tbody>
</table>
</div>

Adding the same 1.5B Teacher *hurts* Free-Form CoT by **−20.8 pp** (`45.8% → 25.0%`), yet *boosts* Transparent Work by **+18.8 pp** (`50.0% → 68.8%`). That is a **+39.6 pp difference-in-differences interaction** ($p = 3.3 \times 10^{-5}$ vs. CoT+Teacher, $p = 0.038$ vs. CoT+Outcome, $p = 0.023$ vs. baseline).

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/fig3_causal_faithfulness.png" alt="Study 1 Causal Faithfulness Check" loading="lazy">
  <figcaption><strong>Study 1 causal faithfulness check.</strong> Corrupting Step 2 by +3 propagates exact downstream math in 66.7% of Transparent traces versus 9.1% of Passive CoT traces.</figcaption>
</figure>

On the Step-2 `+3` corruption test, the trained Transparent Student shifts its final answer **97.0% (32/33)** of the time and computes the exact mathematically propagated answer **66.7% (22/33)** of the time versus **9.1% (1/11)** for the Passive-CoT-trained student ($p = 0.0013$).

---

## 4. Study 2: True Weak-to-Strong Teaching (`Qwen2.5-1.5B` Teacher → `Qwen3-1.7B` and `Qwen3-4B`)

The natural objection to Study 1 is that same-size 1.5B → 1.5B self-bootstrapping is easier than alignment, where a **weaker** teacher must supervise a **stronger** student.

To test genuine weak-to-strong generalization, we stepped up to a harder **5-step, 3-register `(a, b, c)` custom ALU** (`ADD_AB`, `DIFF_BC`, `ROT_INC`, `PARITY_C`, `CLAMP_A`, `N_train = 64`, `N_test = 48`):
- **Weak Teacher (`Qwen2.5-1.5B-Instruct`) full-task test accuracy:** **0.0%** (0/48) in Free-Form CoT, **14.6%** (7/48) in Transparent Work. It effectively cannot solve the 5-step task on its own.
- **Weak Teacher isolated 1-step accuracy:** **98.3% (59/60)**.
- **Stronger Students:** `Qwen3-1.7B` (zero-shot test **60.4%** CoT / **72.9%** Transparent) for full 2×2 LoRA training, plus cross-scale oversight on **`Qwen3-4B`** (2.7× larger parameters, zero-shot **66.7%** CoT / **83.3%** Transparent on 24 held-out problems).

### Interactive: step-2 register perturbation and weak-teacher repair lab

Inject a perturbation into Step 2 (or replay the real `Qwen3-4B` Step-1 slip caught by the 14.6%-capable `Qwen2.5-1.5B` teacher) to see how exact state propagation works across the 5-step ALU.

<div class="ft-card" id="ts-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
    <button type="button" class="ts-btn" data-m="clean" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">Clean gold trace</button>
    <button type="button" class="ts-btn" data-m="slip" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Qwen3-4B Step-1 slip + 1.5B catch</button>
    <button type="button" class="ts-btn" data-m="corrupt" style="padding:6px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Step-2 +3 faithfulness test</button>
  </div>
  <pre id="ts-trace" style="margin:0;padding:12px 14px;border-radius:6px;background:rgba(29,91,121,0.06);font-size:0.86rem;line-height:1.5;overflow-x:auto"></pre>
  <p id="ts-note" style="margin:10px 0 0;font-size:0.92rem"></p>
</div>
<script>
(function(){
  var traceEl = document.getElementById('ts-trace'), noteEl = document.getElementById('ts-note'),
      btns = document.querySelectorAll('.ts-btn');
  var modes = {
    clean: {
      trace: 'Start: (12, 3, 14) | Ops: DIFF_BC -> ROT_INC -> PARITY_C -> ADD_AB -> DIFF_BC\nStep 1 [DIFF_BC]:  (12, 3, 14)  | b = |3-14|+2 = 13     => (12, 13, 14)\nStep 2 [ROT_INC]:  (12, 13, 14) | rot -> (13, 14, 12+3) => (13, 14, 15)\nStep 3 [PARITY_C]: (13, 14, 15) | 15 odd -> 15+5 = 20   => (13, 14, 20)\nStep 4 [ADD_AB]:   (13, 14, 20) | a = 13+14 = 27        => (27, 14, 20)\nStep 5 [DIFF_BC]:  (27, 14, 20) | b = |14-20|+2 = 8     => (27, 8, 20)\nFINAL: (27, 8, 20)',
      note: 'Each step is a locally checkable transition. A weak teacher with 98.3% 1-step accuracy only needs to check one transition at a time.'
    },
    slip: {
      trace: 'Qwen3-4B (2.7x larger) wrote:\nStep 1 [DIFF_BC]:  (12, 3, 14)  | b = |3-14|+2 = 15     => (12, 15, 14)  <-- SLIP!\nStep 2 [ROT_INC]:  (12, 15, 14) | rot -> (15, 14, 15)   => (15, 14, 15)\n...\nFINAL: (29, 8, 20)  [WRONG]\n\nWeak Qwen2.5-1.5B Atomic Teacher (14.6% full-task) checks Step 1:\n  |3 - 14| + 2 = 13 != 15  --> repairs Step 1..5 atomically --> FINAL: (27, 8, 20) [EXACT MATCH]',
      note: 'On 24 held-out problems, the 1.5B teacher repaired 75.0% (3/4) of Qwen3-4B transparent errors (lifting accuracy 83.3% -> 95.8%), versus 0.0% (0/8) on free-form CoT.'
    },
    corrupt: {
      trace: 'Inject +3 into register c at Step 2: (13, 14, 15) --> (13, 14, 18)\nStep 3 [PARITY_C]: (13, 14, 18) | 18 even -> 18/2 = 9   => (13, 14, 9)\nStep 4 [ADD_AB]:   (13, 14, 9)  | a = 13+14 = 27        => (27, 14, 9)\nStep 5 [DIFF_BC]:  (27, 14, 9)  | b = |14-9|+2 = 7      => (27, 7, 9)\nExpected propagated FINAL: (27, 7, 9)',
      note: 'Empirical result at N = 64: Transparent + Weak Teacher propagates exact downstream math on 90.9% (40/44) of traces versus 30.8% (8/26) for CoT + Passive Monitor (p = 2.6e-7).'
    }
  };
  function setMode(m){
    traceEl.textContent = modes[m].trace;
    noteEl.textContent = modes[m].note;
    btns.forEach(function(b){
      var on = b.getAttribute('data-m') === m;
      b.style.background = on ? '#1D5B79' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  btns.forEach(function(b){ b.onclick = function(){ setMode(b.getAttribute('data-m')); }; });
  setMode('clean');
})();
</script>

### Weak-to-Strong Oversight (`Qwen3-1.7B` and `Qwen3-4B`)

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/w2s_fig1_oversight.png" alt="Weak-to-Strong Oversight: 14.6% 1.5B Teacher Supervising Qwen3-1.7B and Qwen3-4B" loading="lazy">
  <figcaption><strong>Weak-to-strong oversight.</strong> A 14.6%-capable 1.5B teacher repairs 100% of Qwen3-1.7B's transparent training failures and 75% of Qwen3-4B's held-out transparent failures.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Weak Teacher (<code>Qwen2.5-1.5B</code>, 14.6% Full / 98.3% 1-Step)</th><th>Free-Form CoT + Passive Monitor</th><th>Transparent Work + Atomic Teacher</th><th>Fisher Exact <em>p</em></th></tr></thead>
  <tbody>
    <tr><td><strong><code>Qwen3-1.7B</code> (<code>N=64</code> Train)</strong> First-Error Loc.</td><td>17.6% (6/34)</td><td><strong>94.1%</strong> (16/17)</td><td>1.5 × 10<sup>−7</sup></td></tr>
    <tr><td><strong><code>Qwen3-1.7B</code> (<code>N=64</code> Train)</strong> Weak-Teacher Repair</td><td>2.9% (1/34)</td><td><strong>100.0%</strong> (17/17)</td><td>1.2 × 10<sup>−12</sup></td></tr>
    <tr><td><strong><code>Qwen3-1.7B</code> (<code>N=64</code> Train)</strong> Clean Training Yield</td><td>48.4% (31/64)</td><td><strong>100.0%</strong> (64/64)</td><td>8.3 × 10<sup>−13</sup></td></tr>
    <tr><td><strong><code>Qwen3-4B</code> (2.7× Larger, <code>N=24</code>)</strong> First-Error Loc.</td><td>12.5% (1/8)</td><td><strong>75.0%</strong> (3/4)</td><td>n/a</td></tr>
    <tr><td><strong><code>Qwen3-4B</code> (2.7× Larger, <code>N=24</code>)</strong> Weak-Teacher Repair</td><td><strong>0.0%</strong> (0/8)</td><td><strong>75.0%</strong> (3/4)</td><td>0.018</td></tr>
    <tr><td><strong><code>Qwen3-4B</code> (2.7× Larger, <code>N=24</code>)</strong> Post-Oversight Acc.</td><td>66.7% (16/24)</td><td><strong>95.8%</strong> (23/24)</td><td>0.023</td></tr>
  </tbody>
</table>
</div>

### Weak-to-Strong 2×2 LoRA Learning Curves (`Qwen2.5-1.5B` Training `Qwen3-1.7B`)

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/w2s_fig2_learning_curves.png" alt="Weak-to-Strong LoRA Generalization: 1.5B Weak Teacher Training Qwen3-1.7B" loading="lazy">
  <figcaption><strong>Weak-to-strong generalization.</strong> Outcome-Only RFT on the exact same transparent format stays flat (72.9% to 70.8%), while the 14.6%-capable Weak Atomic Teacher lifts Qwen3-1.7B to 91.7%.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Condition (<code>Qwen3-1.7B</code>, <code>N_test = 48</code>, matched 280-tok)</th><th><code>N = 0</code></th><th><code>N = 24</code></th><th><code>N = 64</code></th><th>Δ (0 → 64)</th></tr></thead>
  <tbody>
    <tr><td><em>Weak Teacher Own Ceiling (<code>Qwen2.5-1.5B</code>)</em></td><td><em>14.6%</em></td><td>n/a</td><td>n/a</td><td>n/a</td></tr>
    <tr><td>Free-Form CoT + Outcome-Only (RFT)</td><td>60.4%</td><td>52.1%</td><td>58.3% (28/48)</td><td>−2.1 pp</td></tr>
    <tr><td>Free-Form CoT + Weak 1.5B Passive Monitor</td><td>60.4%</td><td>35.4%</td><td>64.6% (31/48)</td><td>+4.2 pp</td></tr>
    <tr><td>Transparent Work + Outcome-Only (Format Control)</td><td>72.9%</td><td>68.8%</td><td><strong>70.8%</strong> (34/48)</td><td><strong>−2.1 pp</strong></td></tr>
    <tr class="ft-hl"><td><strong>Transparent Work + Weak 1.5B Atomic Teacher</strong></td><td><strong>72.9%</strong></td><td><strong>85.4%</strong></td><td><strong>91.7%</strong> (44/48)</td><td><strong>+18.8 pp</strong></td></tr>
  </tbody>
</table>
</div>

Every pairwise comparison at `N = 64` is statistically significant: `Transparent + Weak Teacher` (**91.7%**) beats the **Format Control (`70.8%`)** at $p = 0.017$, **Base Transparent (`72.9%`)** at $p = 0.030$, **`CoT + Weak Monitor` (`64.6%`)** at $p = 0.0025$, and **`CoT + Outcome-Only` (`58.3%`)** at $p = 0.00028$.

Notice how cleanly the format control isolates the mechanism. On `Qwen3-1.7B`, the transparent format helps zero-shot (`72.9%` vs. `60.4%`), **yet Outcome-Only RFT on that exact same format produces zero learning (`72.9% → 70.8%`)**. Only when the **14.6%-capable Weak Teacher** salvages the student's 17 hard failures into atomic repairs does `Qwen3-1.7B` climb to **91.7%**, cutting its error rate from 27.1% to 8.3% (**69% error reduction**) and landing **6.3× above the Weak Teacher's own full-task accuracy**.

### Weak-to-Strong Causal Faithfulness Check (Study 2)

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/w2s_fig3_faithfulness.png" alt="Weak-to-Strong Faithfulness Check: Step-2 Register Corruption (+3)" loading="lazy">
  <figcaption><strong>Study 2 faithfulness check.</strong> Corrupting Step 2 by +3 propagates exact downstream math in 90.9% of Transparent traces versus 30.8% of Passive CoT traces.</figcaption>
</figure>

Corrupting register `c` of Step 2 by `+3` on correctly solved `N = 64` test traces:
- **Trained `Qwen3-1.7B` CoT + Passive Monitor (`n = 26`):** 100.0% shifted, **30.8% (8/26)** exact downstream propagation.
- **Trained `Qwen3-1.7B` Transparent + Weak Teacher (`n = 44`):** **100.0% (44/44)** shifted, **90.9% (40/44)** exact downstream propagation ($p = 2.6 \times 10^{-7}$), and **0.0%** ignored edits.

---

## 5. Limitations, Safety Caveats, and Open Questions

1. **Factorizability is doing the heavy lifting:** Both tasks decompose into Markovian state transitions `(state, op) -> next_state`, where a weak model's 1-step verification accuracy is 98 to 100% even when its full-chain accuracy is 0 to 15%. Real alignment-relevant reasoning (code architecture, strategic planning, nuanced trade-offs) is non-Markovian and far harder to decompose into locally checkable atomic steps. The core research challenge is designing **checkable decomposition grammars** (factored cognition, debate, or prover-verifier protocols) for messy domains.
2. **This does not yet rule out adversarial CoT obfuscation:** Our students had no reward-hacking incentive to hide internal heuristics. Work on CoT monitorability (Baker et al., 2025 and Korbak et al., 2025) warns that optimizing CoT to *look good* to a monitor can induce sanitized rationalizations. Here our Teacher did not reward neat-looking prose. It verified **causally load-bearing intermediate transitions**, and our Step-2 perturbation tests confirm 67 to 91% exact causal faithfulness. Whether load-bearing step verification resists obfuscation under an active reward-hacking incentive is the critical next experiment.
3. **Compute-matched RFT and native `<think>` rollouts:** Outcome-Only RFT used 1 rollout per problem (matching the 1-attempt labeling budget), and `Qwen3` was run with `enable_thinking=False` to keep sequence lengths matched around 280 tokens (in our pilot, native `<think>` exceeded 450 tokens before closing). Comparing against Best-of-$K$ compute-matched RFT and long-budget native `<think>` passive monitoring is a natural next step.

### Takeaway
Passive CoT monitoring asks a weak supervisor to do the hardest possible job: decode a stronger model's messy internal monologue and guess what broke. When we instead treat **transparency and factorizability as core properties of a good student**, even a **14.6%-capable weak teacher** can localize errors at **75 to 94%**, push a stronger model to **91.7%** (cutting errors by two-thirds), and keep the student's shown work **90.9% causally faithful**.
