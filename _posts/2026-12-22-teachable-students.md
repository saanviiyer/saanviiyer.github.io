---
layout: post
title: "The best student isn't the smartest, it's the most teachable"
dek: "Blending mechanistic interpretability and CoT monitoring by training models to show their steps internally, and the math behind why side-channel bottlenecks work"
date: 2026-12-22
tag: "AI safety, interpretability, oversight"
section: technical
math: true
thumb: /assets/images/teachable-students/mws_fig1_study_a.png
image: /assets/images/teachable-students/mws_fig1_study_a.png
image_alt: "Study A results comparing Unconstrained, Probed-Only, and Bottlenecked internal step-showing across task accuracy, probe decodability, side-channel leakage, sufficiency, counterfactual propagation, and single-step latent repair."
permalink: /writing/teachable-students/
excerpt: "Passive CoT monitoring and post-hoc probes fail for the same reason: an unmonitored residual side-channel lets models display a Potemkin dashboard while hiding real computation. Training models to show causally load-bearing steps, both externally in Qwen LLMs (lifting Qwen3-1.7B to 91.7% with a 14.6% weak teacher) and internally via side-channel interchange resampling, closes stealthy shortcuts and boosts SAE causal steering 21x."
---

> **Project page:** See the compact visual summary and full experimental provenance on the [Mechanistic Work-Showing project page](/projects/teachable-students/).  
> **Scope:** Two matched 2×2 LoRA studies on open-weight LLMs (`Qwen2.5-1.5B`, `Qwen3-1.7B`, `Qwen3-4B`, zero oracle labels) plus three 5-seed PyTorch mechanistic studies (Studies A–C) testing internalized step-showing, adversarial obfuscation, and causal sparse bottlenecks.

---

## Core thesis

Passive Chain-of-Thought (CoT) monitoring and post-hoc mechanistic interpretability (linear probes, post-hoc SAEs) are usually treated as separate fields. They share the exact same structural flaw: **an unmonitored residual side-channel $H_t^\perp$**.

When you only audit a model after training, or supervise a monitored slot $S_t$ without closing $H_t^\perp$, a capable model builds a **Potemkin dashboard**. The prose or linear probe looks 100% legible while the actual computation runs silently through $H_t^\perp$.

The fix is architectural and training-time: **train the model to show its steps internally through a causally load-bearing bottleneck** so that $H_t^\perp$ cannot carry task-relevant state across steps.

---

## 1. The math of internal step-showing

At each reasoning step $t \in \{1,\dots,T\}$, partition the hidden state $H_t = [S_t;\, H_t^\perp]$ via projection $\Pi$ into an **exposed step state** $S_t = \Pi(H_t)$ and an **unmonitored residual** $H_t^\perp = (I-\Pi)(H_t)$. Define **side-channel leakage** as the conditional mutual information bypassing $S_t$:

$$\mathcal{L}_{\mathrm{leak}}(t) \triangleq I\!\left(\hat{Y};\, H_t^\perp \mid S_t, X\right).$$

During training, we drive $\mathcal{L}_{\mathrm{leak}}(t) \to 0$ via **side-channel interchange resampling**: between steps, with probability $p_{\mathrm{res}} \in [0,1]$, replace $H_t^\perp$ with a stop-gradient donor $\mathrm{sg}(H_t^{\perp(\pi(i))})$ from another example in the batch. This preserves marginal activation statistics while severing cross-step information flow through $H_t^\perp$. Three formal guarantees follow:

1. **Theorem 1 (Weak-to-strong causal repair).** If $\mathcal{L}_{\mathrm{leak}}(t) \le \eta$, Pinsker's inequality bounds how much stale residual $H_{t^*}^\perp$ can override a single-step patch $\mathrm{do}(S_{t^*} = s_{t^*}^*)$ by $\sqrt{\eta/2}$. A weak verifier with isolated 1-step error $\varepsilon_1 \ll 1$ (even with ~0% full-chain accuracy) repairs a strong student to accuracy:
   $$A_{\mathrm{rep}} \ge 1 - T\varepsilon_1 - (T - t^*)\delta - \sqrt{\eta/2}.$$
2. **Theorem 2 (Secrecy–capability trade-off under adversarial obfuscation).** Suppose a hidden trigger $U \in \{0,1\}$ tempts a shortcut policy. Let $\Delta_{\mathrm{hack}} = \mathbb{E}_X[\mathrm{TV}(P(\hat{Y}\mid X, U=1), P(\hat{Y}\mid X, U=0))]$ be conditional shortcut separation and $A_{\mathrm{mon}}(M^*) = \mathbb{E}_X[\mathrm{TV}(P(S_1\mid X, U=1), P(S_1\mid X, U=0))]$ be a Bayes-optimal **context-aware** monitor's advantage. By convexity of TV and the Data Processing Inequality:
   $$\Delta_{\mathrm{hack}} \le p_{\mathrm{res}}\, A_{\mathrm{mon}}(M^*) + (1 - p_{\mathrm{res}}).$$
   At $p_{\mathrm{res}} = 1$, **$\Delta_{\mathrm{hack}} \le A_{\mathrm{mon}}(M^*)$**: stealthy reward hacking is impossible, because any shortcut must leak proportional detectability into $S_1$. Under full stealth ($A_{\mathrm{mon}} \approx 0$), shortcut accuracy on balanced binary $U$ is capped at $1 - \frac{1}{2}p_{\mathrm{res}}$. *(Crucially, monitoring must condition on $X$: a marginal monitor $M(S_1)$ can still be fooled by XOR-like conditional steganography where $I(U; S_1) \approx 0$ but $I(U; S_1 \mid X) = 1$ bit.)*
3. **Proposition 3 (Causal sparse atoms).** Fitting a post-hoc top-$k$ SAE to frozen $S_t$ leaves $H_t^\perp$ intact, so aligned atoms can steer near zero. Placing $S_t \leftarrow W_{\mathrm{dec}}\,\mathrm{TopK}(W_{\mathrm{enc}} S_t)$ inside the forward pass with $p_{\mathrm{res}} = 1$ makes $V_t \to Z_t \to \hat{Y}$ a Markov chain, forcing aligned atoms to be causally load-bearing.

---

## 2. Internalized step-showing experiments (Studies A–C)

We test all three results on a 4-step, 3-register modular ALU (`MOD = 8`, 14k train / 1.5k test, $d_s = 24$, $d_\perp = 96$, 5 seeds each on PyTorch MPS).

### Study A: Linear probing builds a Potemkin dashboard; bottlenecking fixes it

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/mws_fig1_study_a.png" alt="Study A: Unconstrained, Probed-Only, and Bottlenecked internal step-showing across 5 seeds." loading="lazy">
  <figcaption><strong>Study A (5 seeds).</strong> All three regimes solve the task at ~100% with 98.4–100% Step-2 probe decodability, yet only side-channel resampling makes $S_t$ causally sufficient and repairable.</figcaption>
</figure>

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Regime (5 seeds)</th><th>Task Acc.</th><th>Step-2 Probe</th><th>Leakage (↓)</th><th>Sufficiency</th><th>Exact CF Prop.</th><th>1-Step Repair</th></tr></thead>
  <tbody>
    <tr><td>Unconstrained ($p=0, \lambda=0$)</td><td>100.0%</td><td>98.4%</td><td>90.9%</td><td>0.5%</td><td>0.5%</td><td>6.0%</td></tr>
    <tr><td>Probed-Only ($p=0, \lambda=0.5$)</td><td>99.9%</td><td>100.0%</td><td>20.3%</td><td>6.8%</td><td>7.2%</td><td>25.8%</td></tr>
    <tr class="ft-hl"><td><strong>Bottlenecked ($p=1, \lambda=0.5$)</strong></td><td><strong>100.0%</strong></td><td><strong>100.0%</strong></td><td><strong>0.5%</strong></td><td><strong>100.0%</strong></td><td><strong>100.0%</strong></td><td><strong>100.0%</strong></td></tr>
  </tbody>
</table>
</div>

Supervising a Step-2 linear probe without closing $H_t^\perp$ (`Probed-Only`) achieves 100.0% decodability yet leaves exposed-state sufficiency at **6.8%** and single-step latent repair (patching $S_2$ after a Step-1 corruption while $H_2^\perp$ remains corrupted) at **25.8%**. Interchange resampling (`Bottlenecked`) incurs **zero capability tax** (100.0% accuracy) while driving leakage to chance (**0.5%**) and lifting sufficiency, exact counterfactual propagation, and 1-step latent repair to **100.0%**.

### Study B: Adversarial obfuscation tracks Theorem 2's frontier

A student solves benign $(x_1 + x_2) \bmod 8$ when $u=0$ and a tempting shortcut $(x_1 - x_2) \bmod 8$ when $u=1$, while minimizing the exact Gaussian KL upper bound on $I(U; S_1 \mid X)$ over a finite-SNR channel ($\sigma = 0.15$).

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/mws_fig2_obfuscation_frontier.png" alt="Study B: Two-panel adversarial obfuscation sweep and Secrecy-Capability Pareto frontier." loading="lazy">
  <figcaption><strong>Study B.</strong> Left (5 seeds): under strong stealth ($\lambda=25$), empirical shortcut accuracy tracks Theorem 2's $1 - \frac{1}{2}p_{\mathrm{res}}$ bound within ~1 pp (100.0% → 87.6% → 75.8% → 58.2% → 50.2%) while context monitor AUROC stays at ~50%. Right (3 seeds): sweeping $\lambda_{\mathrm{stealth}}$ shows $p=0$ sits in the forbidden 100%-hack/blind corner, whereas $p=1$ is locked onto Theorem 2's diagonal.</figcaption>
</figure>

### Study C: In-the-loop causal SAEs eliminate the alignment–steering gap

Holding step supervision and task accuracy identical (100.0% vs. 99.9%) on a parity-branching ALU step, a **post-hoc top-$k$ SAE** ($48$ atoms, $k=6$) finds a parity-aligned atom ($|r| = 0.419$) whose $+3\sigma$ steering shifts only **1.8%** of predictions (KL **0.053 nats**). Placing the exact same top-$k$ module **in the loop** with $p_{\mathrm{res}} = 1$ raises steering shift **21×** to **37.3%** and KL **40×** to **2.13 nats**.

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/mws_fig3_sae_causal.png" alt="Study C: Post-hoc top-k SAE vs in-the-loop causal sparse bottleneck across 5 seeds." loading="lazy">
  <figcaption><strong>Study C (5 seeds).</strong> At matched ~100% task accuracy, moving the top-$k$ dictionary inside a zero-leakage bottleneck turns sparse atoms from correlational readouts into causal levers (21× shift, 40× KL).</figcaption>
</figure>

---

## 3. External step-showing in LLMs: Weak-to-strong oversight (Studies 1 & 2)

Before internalizing the bottleneck, we tested the same principle externally via two matched 2×2 LoRA studies where a frozen LLM teacher **never sees ground-truth answers or gold steps** and repairs are **never oracle-filtered**:

- **Study 1 (`Qwen2.5-1.5B` → `Qwen2.5-1.5B`, 4-step 1-var):** Zero-shot CoT (41.7%) and Transparent Work (43.8%) start tied, yet the frozen 1.5B teacher localizes errors at **92.7% vs. 36.5%** ($p = 6.2\times 10^{-10}$) and repairs **87.3% vs. 9.6%** ($p = 4.9\times 10^{-17}$). At `N = 80` LoRA, Transparent + Atomic climbs to **68.8%** while CoT + Passive Monitor *degrades* **41.7% → 25.0%** (+39.6 pp DiD, $p = 3.3\times 10^{-5}$); Step-2 `+3` corruption propagates exact math **66.7% vs. 9.1%** ($p = 0.0013$).
- **Study 2 (True Weak-to-Strong: 14.6%-capable `Qwen2.5-1.5B` [98.3% 1-step] → `Qwen3-1.7B` & `Qwen3-4B`, 5-step 3-register ALU):**
  - On `Qwen3-1.7B`, the 14.6% weak teacher repairs **100% (17/17)** of transparent training errors (vs. **2.9%** passive CoT) and lifts test accuracy **72.9% → 85.4% (`N=24`) → 91.7% (`N=64`)**, a **69% error reduction** and **6.3×** the weak teacher's own ceiling, while the format-only control (Transparent + Outcome RFT) stays flat at **70.8%** ($p = 0.017$). Step-2 `+3` exact propagation hits **90.9% (40/44)** vs. **30.8% (8/26)** ($p = 2.6\times 10^{-7}$).
  - On **`Qwen3-4B`** (2.7× larger, `N = 24` held-out), the same 14.6% teacher repairs **75.0% (3/4)** of transparent errors (**83.3% → 95.8%**, $p = 0.023$) vs. **0.0% (0/8)** on prose CoT.

<figure class="rp-hero">
  <img src="/assets/images/teachable-students/w2s_fig2_learning_curves.png" alt="Weak-to-strong LoRA learning curves: 14.6% 1.5B teacher lifting Qwen3-1.7B to 91.7%." loading="lazy">
  <figcaption><strong>Study 2 weak-to-strong learning curves.</strong> Outcome-only RFT on the exact same transparent format stays flat (72.9% → 70.8%), isolating the weak atomic teacher as the driver of the climb to 91.7%.</figcaption>
</figure>

### Interactive: 5-step ALU trace & weak-teacher repair lab

<div class="ft-card" id="ts-widget" style="padding:16px 18px;margin:16px 0">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">
    <button type="button" class="ts-btn" data-m="clean" style="padding:5px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">Clean gold trace</button>
    <button type="button" class="ts-btn" data-m="slip" style="padding:5px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Qwen3-4B Step-1 slip + 1.5B catch</button>
    <button type="button" class="ts-btn" data-m="corrupt" style="padding:5px 12px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">Step-2 +3 faithfulness test</button>
  </div>
  <pre id="ts-trace" style="margin:0;padding:10px 12px;border-radius:6px;background:rgba(156,28,140,0.06);font-size:0.84rem;line-height:1.48;overflow-x:auto"></pre>
  <p id="ts-note" style="margin:8px 0 0;font-size:0.9rem"></p>
</div>
<script>
(function(){
  var traceEl = document.getElementById('ts-trace'), noteEl = document.getElementById('ts-note'),
      btns = document.querySelectorAll('.ts-btn');
  var modes = {
    clean: {
      trace: 'Start: (12, 3, 14) | Ops: DIFF_BC -> ROT_INC -> PARITY_C -> ADD_AB -> DIFF_BC\nStep 1 [DIFF_BC]:  (12, 3, 14)  | b = |3-14|+2 = 13     => (12, 13, 14)\nStep 2 [ROT_INC]:  (12, 13, 14) | rot -> (13, 14, 12+3) => (13, 14, 15)\nStep 3 [PARITY_C]: (13, 14, 15) | 15 odd -> 15+5 = 20   => (13, 14, 20)\nStep 4 [ADD_AB]:   (13, 14, 20) | a = 13+14 = 27        => (27, 14, 20)\nStep 5 [DIFF_BC]:  (27, 14, 20) | b = |14-20|+2 = 8     => (27, 8, 20)\nFINAL: (27, 8, 20)',
      note: 'Each step is a locally checkable transition: a weak teacher with 98.3% 1-step accuracy only checks one transition at a time.'
    },
    slip: {
      trace: 'Qwen3-4B (2.7x larger) wrote:\nStep 1 [DIFF_BC]:  (12, 3, 14)  | b = |3-14|+2 = 15     => (12, 15, 14)  <-- SLIP!\n...\nFINAL: (29, 8, 20)  [WRONG]\n\nWeak Qwen2.5-1.5B Atomic Teacher (14.6% full-task) checks Step 1:\n  |3 - 14| + 2 = 13 != 15  --> repairs atomically --> FINAL: (27, 8, 20) [EXACT MATCH]',
      note: 'On 24 held-out problems, the 1.5B teacher repaired 75.0% (3/4) of Qwen3-4B transparent errors (83.3% -> 95.8%), vs. 0.0% (0/8) on prose CoT.'
    },
    corrupt: {
      trace: 'Inject +3 into register c at Step 2: (13, 14, 15) --> (13, 14, 18)\nStep 3 [PARITY_C]: (13, 14, 18) | 18 even -> 18/2 = 9   => (13, 14, 9)\nStep 4 [ADD_AB]:   (13, 14, 9)  | a = 13+14 = 27        => (27, 14, 9)\nStep 5 [DIFF_BC]:  (27, 14, 9)  | b = |14-9|+2 = 7      => (27, 7, 9)\nExpected propagated FINAL: (27, 7, 9)',
      note: 'At N = 64: Transparent + Weak Teacher propagates exact downstream math on 90.9% (40/44) of traces vs. 30.8% (8/26) for CoT + Passive Monitor (p = 2.6e-7).'
    }
  };
  function setMode(m){
    traceEl.textContent = modes[m].trace;
    noteEl.textContent = modes[m].note;
    btns.forEach(function(b){
      var on = b.getAttribute('data-m') === m;
      b.style.background = on ? '#9c1c8c' : 'transparent';
      b.style.color = on ? '#fff' : 'inherit';
    });
  }
  btns.forEach(function(b){ b.onclick = function(){ setMode(b.getAttribute('data-m')); }; });
  setMode('clean');
})();
</script>

---

## 4. Open questions & limits

- **Non-Markovian domains:** Our testbeds factorize cleanly into register transitions; extending internal step-showing to code, math proofs, and strategic planning requires typed intermediate commitments rather than fixed register slots.
- **Bandwidth vs. capability tax:** On the modular ALU, $d_s = 24$ incurred 0% accuracy loss. In frontier transformers, choosing bottleneck width $d_s$ (or sparsity $k$) will define a real capability–legibility Pareto frontier.
- **Context-aware monitoring:** Study B confirms that closing $H_t^\perp$ prevents side-channel hiding, *provided* the monitor checks $S_t$ in context $M(S_t, X)$ rather than marginally; otherwise a model can hide signals inside $S_t$ via input-conditioned steganography.
