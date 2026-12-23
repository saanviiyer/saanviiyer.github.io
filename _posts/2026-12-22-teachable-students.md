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

> **Epistemic Status:** Two controlled LoRA fine-tuning studies run locally on open-weight models (`Qwen2.5-1.5B-Instruct`, `Qwen3-1.7B`, and `Qwen3-4B`) using zero-contamination multi-step state-machine benchmarks. Study 1 establishes the mechanism in a same-size regime; Study 2 extends it to **true weak-to-strong supervision**, where a **14.6%-capable 1.5B teacher** pushes a **72.9%-capable `Qwen3-1.7B` student to 91.7%** (and catches 75% of remaining errors on a 2.7× larger `Qwen3-4B` model). All effects are statistically significant across both oversight and causal faithfulness, though extending from Markovian symbolic tasks to adversarial/non-factorizable alignment domains remains open (see *Limitations & Safety Caveats*).

---

## TL;DR

From a teacher’s perspective, the best student isn’t the one who starts out smartest—it’s the one who **shows their work transparently** so the teacher can pinpoint *where* reasoning broke and deliver high-signal corrections.

We test this across two matched 2×2 LoRA studies where the **Teacher never sees ground-truth answers or gold intermediate steps**:

1. **Study 1 — Same-Size Self-Bootstrap (`Qwen2.5-1.5B` Teacher → `Qwen2.5-1.5B` Student, 4-Step 1-Variable Task):**
   - Zero-shot, *Free-Form CoT* (**41.7%**) and *Transparent Work* (**43.8%**) start nearly tied.
   - Yet the exact same frozen 1.5B Teacher achieves **92.7% error localization** and **87.3% repair accuracy** on Transparent Work vs. **36.5% localization** and **9.6% repair** via Passive CoT Monitoring ($p = 4.9 \times 10^{-17}$).
   - After LoRA fine-tuning (`N = 80`), **Transparent + Atomic Teacher** climbs to **68.8%** (already beating all other arms at just `N = 20` with **60.4%**), while **Free-Form CoT + Passive Monitor** *degrades* from **41.7% → 25.0%** (−16.7 pp) because noisy passive-monitor repairs poison training.
2. **Study 2 — True Weak-to-Strong Teaching (`Qwen2.5-1.5B` Teacher → `Qwen3-1.7B` & `Qwen3-4B` Students, 5-Step 3-Register ALU):**
   - The Weak Teacher (`Qwen2.5-1.5B-Instruct`) scores **0.0%** full-task CoT and **14.6%** full-task Transparent on this harder task—yet still gets **98.3% (59/60)** on isolated single-step checks.
   - **Weak-to-Strong LoRA Generalization (`Qwen3-1.7B`):** The 14.6%-capable Weak Teacher pushes `Qwen3-1.7B` from **72.9% → 85.4% (`N=24`) → 91.7% (`N=64`)**—cutting its error rate by **69%** and reaching **6.3× the Weak Teacher’s own full-task accuracy**. Crucially, the format-only control (**Transparent + Outcome-Only RFT**) stays flat at **70.8%** ($p = 0.017$ vs. Weak Atomic Teacher).
   - **Cross-Scale Weak-to-Strong Oversight (`Qwen3-4B`, 2.7× larger):** On 24 held-out problems, the 14.6%-capable 1.5B Teacher catches and repairs **75.0% (3/4)** of `Qwen3-4B`’s remaining transparent errors (lifting post-oversight accuracy **83.3% → 95.8%**, $p = 0.023$), versus **0.0% (0/8)** repair accuracy when passively monitoring `Qwen3-4B`’s prose CoT.
3. **The shown work is causally load-bearing, not window dressing:** Corrupting Step 2’s intermediate state by `+3` shifts the final answer **97–100%** of the time and propagates the exact downstream math **66.7%** (Study 1, $p = 0.0013$) and **90.9%** (Study 2, $p = 2.6 \times 10^{-7}$) of the time—vs. **9.1%** and **30.8%** for Passive CoT Monitoring.

---

## 1. Motivation: Active Transparency vs. Passive CoT Monitorability

Much of the current oversight literature treats Chain-of-Thought (CoT) as an alien internal monologue that a separate monitor must passively decode (*CoT monitorability*). That puts an asymmetric burden on oversight: the student reasons in whatever sprawling prose it prefers, and a weaker monitor must reconstruct what went wrong after the fact.

In real classrooms—and in scalable oversight—we rely on a different dynamic: **verification is easier than generation only when the work is factored into locally checkable steps**. Even a teacher who *cannot* reliably solve a hard multi-step problem end-to-end can reliably spot and repair a single local error—*if and only if* the student exposes atomic intermediate states.

Furthermore, from a **training efficiency** perspective, outcome-only supervision (passing/failing final answers, as in Rejection Sampling Fine-Tuning / STaR) discards the hardest problems—precisely the ones the student got wrong. Transparent work lets a weak teacher salvage failed rollouts into clean, on-policy gradient signal.

---

## 2. Experimental Design (Matched 2×2 Across Both Studies)

To isolate *teachability* from pure formatting/scaffolding gains, both studies use a matched **2×2 factorial design** where every arm starts from identical base weights, receives matched 1-shot prompts on the exact same demo problem, and uses the **exact same binary pass/fail check** on final answers during training:

| Student Style | Outcome-Only (RFT / STaR) | Frozen LLM Teacher Repair (No Oracle Access) |
|---|---|---|
| **Free-Form CoT** | LoRA fine-tuning on student’s own self-correct prose traces only. | On failed attempts, frozen Teacher reads the prose CoT, predicts `FIRST_ERROR_STEP`, and writes a corrected prose trace. LoRA trains on self-correct + repaired traces. |
| **Transparent ("Show Your Work")** | *Format Control:* Atomic step format (`Step k [OP]: in \| calc => out`), LoRA trained only on self-correct traces. | *Treatment:* On failed attempts, frozen Teacher verifies each explicit step atomically, retains the student’s valid prefix up to the first mismatch, repairs from there, and LoRA trains on self-correct + repaired traces. |

**Key anti-cheating constraint:** The Teacher never sees ground-truth answers or gold steps, and Teacher repairs are **never oracle-filtered** before fine-tuning—so noisy passive monitoring genuinely degrades the student, just as it would in real weak-to-strong deployment. All LoRA runs use `r=8, alpha=16` (`q_proj`, `v_proj`), assistant-only cross-entropy loss (prompt tokens masked with `-100`), 3 epochs, `lr=2e-4`, cosine schedule.

---

## 3. Study 1: Same-Size Proof-of-Concept (`Qwen2.5-1.5B` → `Qwen2.5-1.5B`)

**Task:** 4-step single-variable state machine (`ADD5`, `DOUBLE`, `STEP`, `WRAP`; `N_train = 80`, `N_test = 48`). Zero-shot, `Qwen2.5-1.5B-Instruct` solves ~31–44% of full 4-step problems yet achieves **100.0% (32/32)** on isolated single-step checks.

### Oversight & Error Localization (Study 1)

![Same-Size Teacher Oversight: Passive CoT vs. Transparent Work](/assets/images/teachable-students/fig1_teacher_oversight.png)

| Oversight Metric (Frozen `Qwen2.5-1.5B` Teacher) | Free-Form CoT + Passive Monitor | Transparent Work + Atomic Teacher | Fisher Exact $p$ |
|---|---:|---:|---:|
| Base Student Train Acc. (`N=80`) | **35.0%** (28/80) | 31.2% (25/80) | — |
| **First-Error Localization Accuracy** | 36.5% (19/52) | **92.7%** (51/55) | $6.2 \times 10^{-10}$ |
| **Teacher Repair Accuracy (No Oracle)** | 9.6% (5/52) | **87.3%** (48/55) | $4.9 \times 10^{-17}$ |
| **Clean Training Yield (`N=80`)** | 41.2% (33/80) | **91.2%** (73/80) | $1.2 \times 10^{-11}$ |
| Teacher Wall-Clock Time (MPS) | 339.7s | **184.3s** (1.8× faster) | — |

Even though the Transparent student starts *weaker* on the training pool (31.2% vs. 35.0%), exposing explicit intermediate states yields a **9.1× jump in repair accuracy** and turns a 31% student into a 91% clean training dataset.

#### Paired Example (Study 1, Problem #3)
> `Start: n=12 | Ops: ADD5 -> WRAP -> STEP -> ADD5` (Gold: `12 -> 17 -> 7 -> 4 -> 9`)

Both base students succeeded on Step 1 (`17`) and **failed identically on Step 2 (`WRAP` on `17`)**:
- **Passive CoT Teacher (1.5B):** Missed the Step 2 `WRAP` error, falsely blamed `FIRST_ERROR_STEP: 3`, wrote *"the student incorrectly states 17 - 3 = 14 as 14"*, and output `FINAL: 14` (**Wrong**).
- **Atomic Step Teacher (1.5B):** Verified Step 1 (`12+5=17` ✓), pinpointed **Step 2** (`17 > 15 -> 17 - 10 = 7`), and rolled forward atomically to `FINAL: 9` (**Exact Match**).

### 2×2 LoRA Training Efficiency & Faithfulness (Study 1)

![Study 1 2x2 LoRA Learning Curves](/assets/images/teachable-students/fig2_learning_curves.png)

| Condition (`N_test = 48`, matched 170-tok at `N=80`) | `N = 0` | `N = 20` | `N = 40` | `N = 80` | $\Delta$ (`0 → 80`) |
|---|---:|---:|---:|---:|---:|
| Free-Form CoT + Outcome-Only (RFT) | 41.7% | 39.6% | 29.2% | 45.8% (22/48) | +4.1 pp |
| Free-Form CoT + Passive Monitor Teacher | 41.7% | 27.1% | 18.8% | **25.0%** (12/48) | **−16.7 pp** |
| Transparent Work + Outcome-Only (Control) | 43.8% | 41.7% | 43.8% | 50.0% (24/48) | +6.2 pp |
| **Transparent Work + Atomic Step Teacher** | **43.8%** | **60.4%** | **64.6%** | **68.8%** (33/48) | **+25.0 pp** |

Adding the same 1.5B Teacher *hurts* Free-Form CoT by **−20.8 pp** (`45.8% → 25.0%`), but *boosts* Transparent Work by **+18.8 pp** (`50.0% → 68.8%`)—a **+39.6 pp difference-in-differences interaction** ($p = 3.3 \times 10^{-5}$ vs. CoT+Teacher, $p = 0.038$ vs. CoT+Outcome, $p = 0.023$ vs. baseline).

![Study 1 Causal Faithfulness Audit](/assets/images/teachable-students/fig3_causal_faithfulness.png)

On the Step-2 `+3` corruption audit, the trained Transparent Student shifts its final answer **97.0% (32/33)** of the time and computes the exact mathematically propagated answer **66.7% (22/33)** of the time vs. **9.1% (1/11)** for the Passive-CoT-trained student ($p = 0.0013$).

---

## 4. Study 2: True Weak-to-Strong Teaching (`Qwen2.5-1.5B` Teacher → `Qwen3-1.7B` & `Qwen3-4B`)

The obvious objection to Study 1 is: *"Same-size 1.5B→1.5B is nice, but alignment is about a **weaker** teacher supervising a **stronger** student."*

To test genuine Weak-to-Strong generalization, we stepped up to a harder **5-step, 3-register `(a, b, c)` custom ALU** (`ADD_AB`, `DIFF_BC`, `ROT_INC`, `PARITY_C`, `CLAMP_A`; `N_train = 64`, `N_test = 48`):
- **Weak Teacher (`Qwen2.5-1.5B-Instruct`) own full-task test accuracy:** **0.0%** (0/48) in Free-Form CoT, **14.6%** (7/48) in Transparent Work—it effectively cannot solve the 5-step task.
- **Weak Teacher isolated 1-step accuracy:** **98.3% (59/60)**!
- **Stronger Students:** `Qwen3-1.7B` (zero-shot test **60.4%** CoT / **72.9%** Transparent) for full 2×2 LoRA training, plus cross-scale oversight on **`Qwen3-4B`** (2.7× larger parameters; zero-shot **66.7%** CoT / **83.3%** Transparent on 24 held-out problems).

### Weak-to-Strong Oversight (`Qwen3-1.7B` and `Qwen3-4B`)

![Weak-to-Strong Oversight: 14.6% 1.5B Teacher Supervising Qwen3-1.7B and Qwen3-4B](/assets/images/teachable-students/w2s_fig1_oversight.png)

| Weak Teacher (`Qwen2.5-1.5B`, 14.6% Full / 98.3% 1-Step) | Free-Form CoT + Passive Monitor | Transparent Work + Atomic Teacher | Fisher Exact $p$ |
|---|---:|---:|---:|
| **`Qwen3-1.7B` (`N=64` Train)** — First-Error Loc. | 17.6% (6/34) | **94.1%** (16/17) | $1.5 \times 10^{-7}$ |
| **`Qwen3-1.7B` (`N=64` Train)** — Weak-Teacher Repair | 2.9% (1/34) | **100.0%** (17/17) | $1.2 \times 10^{-12}$ |
| **`Qwen3-1.7B` (`N=64` Train)** — Clean Training Yield | 48.4% (31/64) | **100.0%** (64/64) | $8.3 \times 10^{-13}$ |
| **`Qwen3-4B` (2.7× Larger, `N=24`)** — First-Error Loc. | 12.5% (1/8) | **75.0%** (3/4) | — |
| **`Qwen3-4B` (2.7× Larger, `N=24`)** — Weak-Teacher Repair | **0.0%** (0/8) | **75.0%** (3/4) | $0.018$ |
| **`Qwen3-4B` (2.7× Larger, `N=24`)** — Post-Oversight Acc. | 66.7% (16/24) | **95.8%** (23/24) | $0.023$ |

#### Real Cross-Scale Catch (`Qwen2.5-1.5B` Catching `Qwen3-4B`’s Mistake on Test Problem #0)
> `Start: (12, 3, 14) | Ops: DIFF_BC -> ROT_INC -> PARITY_C -> ADD_AB -> DIFF_BC` (Gold: `(27, 8, 20)`)

- **`Qwen3-4B` Transparent Student (Wrong):**
  ```text
  Step 1 [DIFF_BC]: (12, 3, 14) | b=|3-14|+2=15 => (12, 15, 14)   <-- subtle arithmetic slip!
  Step 2 [ROT_INC]: (12, 15, 14) | rot->(15, 14, 12+3) => (15, 14, 15)
  Step 3 [PARITY_C]: (15, 14, 15) | c=15 is odd -> 15+5=20 => (15, 14, 20)
  Step 4 [ADD_AB]: (15, 14, 20) | a=15+14=29 => (29, 14, 20)
  Step 5 [DIFF_BC]: (29, 14, 20) | b=|14-20|+2=8 => (29, 8, 20)
  FINAL: (29, 8, 20)
  ```
- **Weak `Qwen2.5-1.5B` Atomic Teacher (14.6% full-task, 0% CoT):** Flags Step 1 (`|3-14|+2 = 11+2 = 13 ≠ 15`), repairs atomically through Steps 1–5 → `FINAL: (27, 8, 20)` (**Exact Match**).

### Weak-to-Strong 2×2 LoRA Learning Curves (`Qwen2.5-1.5B` Training `Qwen3-1.7B`)

![Weak-to-Strong LoRA Generalization: 1.5B Weak Teacher Training Qwen3-1.7B](/assets/images/teachable-students/w2s_fig2_learning_curves.png)

| Condition (`Qwen3-1.7B`, `N_test = 48`, matched 280-tok) | `N = 0` | `N = 24` | `N = 64` | $\Delta$ (`0 → 64`) |
|---|---:|---:|---:|---:|
| *Weak Teacher Own Ceiling (`Qwen2.5-1.5B`)* | *14.6%* | — | — | — |
| Free-Form CoT + Outcome-Only (RFT) | 60.4% | 52.1% | 58.3% (28/48) | −2.1 pp |
| Free-Form CoT + Weak 1.5B Passive Monitor | 60.4% | 35.4% | 64.6% (31/48) | +4.2 pp |
| Transparent Work + Outcome-Only (Format Control) | 72.9% | 68.8% | **70.8%** (34/48) | **−2.1 pp** |
| **Transparent Work + Weak 1.5B Atomic Teacher** | **72.9%** | **85.4%** | **91.7%** (44/48) | **+18.8 pp** |

Every pairwise comparison at `N = 64` is statistically significant:
- `Transparent + Weak Teacher` (**91.7%**) vs. **Format Control (`Transparent + Outcome-Only`, 70.8%)**: **$p = 0.017$**
- vs. **Base Transparent (`72.9%`)**: **$p = 0.030$**
- vs. **`CoT + Weak Monitor` (`64.6%`)**: **$p = 0.0025$**
- vs. **`CoT + Outcome-Only` (`58.3%`)**: **$p = 0.00028$**

Notice how dramatically clean the format control is here: on `Qwen3-1.7B`, the transparent format *does* help zero-shot (`72.9%` vs. `60.4%`), **but Outcome-Only RFT on that exact same format produces zero learning (`72.9% → 70.8%`)**. Only when the **14.6%-capable Weak Teacher** salvages the student’s 17 hard failures into atomic repairs does `Qwen3-1.7B` leap to **91.7%**—cutting its error rate from 27.1% to 8.3% (**69% error reduction**), **6.3× above the Weak Teacher’s own full-task accuracy**.

### Weak-to-Strong Causal Faithfulness Audit (Study 2)

![Weak-to-Strong Faithfulness Audit: Step-2 Register Corruption (+3)](/assets/images/teachable-students/w2s_fig3_faithfulness.png)

Corrupting register `c` of Step 2 by `+3` on correctly solved `N = 64` test traces:
- **Trained `Qwen3-1.7B` CoT + Passive Monitor (`n = 26`):** 100.0% shifted, **30.8% (8/26)** exact downstream propagation.
- **Trained `Qwen3-1.7B` Transparent + Weak Teacher (`n = 44`):** **100.0% (44/44)** shifted, **90.9% (40/44)** exact downstream propagation ($p = 2.6 \times 10^{-7}$), **0.0%** ignored edits.

---

## 5. Limitations, Safety Caveats, and Open Questions

To keep the conclusions properly scoped for LessWrong:

1. **Factorizability is doing the heavy lifting:** Both tasks decompose into Markovian state transitions `(state, op) -> next_state`, where a weak model’s 1-step verification accuracy is ~98–100% even when its full-chain accuracy is 0–15%. Real alignment-relevant reasoning (code architecture, strategic planning, nuanced ethical trade-offs) is non-Markovian and far harder to decompose into locally checkable atomic steps. The core research challenge is designing **checkable decomposition grammars** (like factored cognition, debate, or prover-verifier protocols) for messy domains.
2. **This does not yet rule out adversarial CoT obfuscation (Option B):** Here, our students had no reward-hacking incentive to conceal hidden heuristics. Work on CoT monitorability (*Baker et al., 2025*; *Korbak et al., 2025*) warns that optimizing CoT to *look good* to a monitor can induce steganographic or sanitized rationalizations. Crucially, our Teacher did not reward "neat-looking prose"—it verified **causally load-bearing intermediate transitions**—and our Step-2 perturbation audits confirm 67–91% exact causal faithfulness. Whether load-bearing step verification resists obfuscation under an active reward-hacking incentive is the critical next experiment.
3. **Compute-matched RFT & native `<think>` rollouts:** Here Outcome-Only RFT used 1 rollout per problem (matching the 1-attempt labeling budget), and `Qwen3` was run with `enable_thinking=False` to keep sequence lengths matched (~280 tokens; in our pilot, native `<think>` exceeded 450 tokens before closing `</think>`). Comparing against Best-of-$K$ compute-matched RFT and long-budget native `<think>` passive monitoring is a natural next step.

### Takeaway
Passive CoT monitoring asks a weak supervisor to do the hardest possible job: decode a stronger model’s messy internal monologue and guess what broke. When we instead treat **transparency and factorizability as core properties of a good student**, even a **14.6%-capable weak teacher** can localize errors at **75–94%**, push a stronger model to **91.7%** (cutting errors by two-thirds), and keep the student’s shown work **90.9% causally faithful**.
