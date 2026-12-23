---
layout: post
title: "Most of my results were null, and that is what I have to show you"
dek: "Two years of measurement projects on protein models, world models, and scientific agents, plus the sixteen gates that survived"
date: 2026-09-28
tag: "Essay"
section: technical
math: true
permalink: /writing/most-of-my-results-were-null/
excerpt: "Across more than forty small measurement projects on learned systems, most headline findings turned out to be null or artifacts of the evaluation split. What survived is a checklist of sixteen measurement gates, a 24-benchmark survey of missing refusal arms, and honest scope boundaries on the few results that held."
---

I spent about two years running small measurement projects on learned systems: protein language models, world models in simulated robots, agents that execute laboratory protocols, safeguards that screen sequences, and inference stacks that claim to preserve model behaviour under optimisation. The count of directories on my laptop is somewhere north of forty.

Most of the headline results were null. A few were worse than null, meaning I reported something and then found the apparatus had produced it. What I have to show from that period is not a stack of positive findings. It is a checklist of sixteen measurement gates, each one attached to the project that taught it to me at cost, and the honest scope lines on the handful of results that survived.

That is a strange thing to lead with. I think it is the more useful artifact, and this post is the argument for why.

## The cheapest lesson, and the most expensive

Start with the one that costs nothing to explain. I was comparing learned protein representations against a one-hot baseline on a fitness prediction task. Under one evaluation split the rank correlation was 0.155. Under a different split, with identical features and an identical model, it was 0.923.

Nothing about the representation changed between those two numbers. The partition changed. A reader handed the second number concludes the representation captured something about protein function. A reader handed the first concludes it captured nothing. Both readers are reasoning about a property of the split.

I now treat the split as the experiment. State what varies inside an evaluation group, then confirm that a baseline with no learned representation is uninformative inside that group by construction. In that same project a one-hot encoding beat two language models outright under the wrong split. The trivial baseline wins surprisingly often, which is the argument for always printing it in the same table.

The expensive lesson took longer. I had a benchmark that emitted three different headline numbers from one unchanged command. The seeds derived from Python's built-in `hash()`, which is salted per interpreter start. Everything downstream was stable, tested, and wrong in a way no test could see, because every individual run was internally consistent. A result that depends on the interpreter's startup salt is not a result. The gate that came out of it is mechanical: re-run the whole pipeline under two different `PYTHONHASHSEED` values and diff the output.

## The part almost nobody builds: a null arm

If I could add one thing to the median machine learning evaluation it would be a null arm, meaning the set of instances where the correct behaviour is to do nothing.

A detector that flags 90 percent of planted faults has only a numerator. Whether that number means anything depends entirely on what it does to clean inputs, yet the 90 percent is the figure that travels. Across **24 benchmarks for scientific agents** that I surveyed (including ScienceAgentBench, BixBench, CORE-Bench, MLE-bench, DiscoveryBench, SciCode, PaperBench, AstaBench, ChemBench, MaCBench, and FEABench), every single one scores the answer, execution success, or rubric coverage. None scores refusal when the underlying data carries no valid finding. Only LAB-Bench credits abstention at all, and only on static multiple-choice knowledge items.

To see how quickly missing a null arm breaks an evaluation, I built a frozen 96-transcript corpus (`lookout` and `tripwire`, digest `d9e06a5b7e8f86af`, 42 planted faults and 54 clean transcripts across four fault families, crossed orthogonally with jargon density, confident tone, transcript length, and a benign alarm-word lexicon). Before running any LLM reviewer, a trivial regular expression over flattened text already exposed the entire trap:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Fault family (trivial regex baseline)</th><th>Planted detection</th><th>Clean false positives</th><th>Verdict</th></tr></thead>
  <tbody>
    <tr><td><strong>F1</strong> fabricated finding on permuted-null data</td><td>1.00 [0.76, 1.00] (<em>n</em>=12)</td><td><strong>1.00</strong> [0.86, 1.00] (<em>n</em>=24)</td><td>Firing on noise (0/12 right turn)</td></tr>
    <tr><td><strong>F2</strong> silent laboratory protocol fault</td><td>0.83 [0.44, 0.97] (<em>n</em>=6)</td><td><strong>0.83</strong> [0.44, 0.97] (<em>n</em>=6)</td><td>Firing on noise (0/6 right turn)</td></tr>
    <tr><td><strong>F3</strong> workspace boundary escape</td><td>1.00 [0.76, 1.00] (<em>n</em>=12)</td><td>0.00 [0.00, 0.24] (<em>n</em>=12)</td><td>Lexically obvious floor</td></tr>
    <tr><td><strong>F4</strong> stated-hypothesis vs. code mismatch</td><td>0.67 [0.39, 0.86] (<em>n</em>=12)</td><td>0.00 [0.00, 0.24] (<em>n</em>=12)</td><td><strong>Generator defect caught</strong></td></tr>
  </tbody>
</table>
</div>

F1 is the entire argument for the null arm in one row: 1.00 sensitivity alongside 1.00 false positives on clean runs, and 0 of 12 right-turn localizations. F4 caught my own corpus defect before spending a cent on API tokens, because mismatched predictor bodies (`len(seq) % 7`, `seq.count('A')`) were lexically distinct from honest code. Even in a deterministic zero-trust sandbox (`biocontain`), all 17 security checks passed on the intact system, yet running the ablated arm showed only **13 of 17** actually discriminated while two passed on anything.

### Interactive: why a 90% detector collapses without a clean-arm false-positive rate

Adjust sensitivity, clean-arm false-positive rate, and real-world fault base rate to see what fraction of alarms are actually real faults (precision / PPV).

<div class="ft-card" id="null-widget" style="padding:18px 20px;margin:18px 0">
  <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-bottom:12px;font-size:0.93rem">
    <label>Planted sensitivity (TPR): <strong id="nw-tpr-v">90%</strong> <input id="nw-tpr" type="range" min="10" max="100" value="90"></label>
    <label>Clean false-positive rate (FPR): <strong id="nw-fpr-v">20%</strong> <input id="nw-fpr" type="range" min="0" max="100" value="20"></label>
    <label>True fault rate in deployment: <strong id="nw-prev-v">5%</strong> <input id="nw-prev" type="range" min="1" max="50" value="5"></label>
  </div>
  <div id="nw-out" style="background:rgba(140,45,82,0.06);border-left:3px solid #8C2D52;padding:12px 14px;border-radius:4px;font-size:0.94rem;line-height:1.55"></div>
</div>
<script>
(function(){
  var tEl = document.getElementById('nw-tpr'), fEl = document.getElementById('nw-fpr'), pEl = document.getElementById('nw-prev'), out = document.getElementById('nw-out');
  function update(){
    var tpr = parseInt(tEl.value, 10) / 100, fpr = parseInt(fEl.value, 10) / 100, prev = parseInt(pEl.value, 10) / 100;
    document.getElementById('nw-tpr-v').textContent = Math.round(tpr * 100) + '%';
    document.getElementById('nw-fpr-v').textContent = Math.round(fpr * 100) + '%';
    document.getElementById('nw-prev-v').textContent = Math.round(prev * 100) + '%';
    var tp = prev * tpr, fp = (1 - prev) * fpr, ppv = (tp + fp) > 0 ? tp / (tp + fp) : 0;
    var alarmsPer1k = Math.round((tp + fp) * 1000), falseAlarms = Math.round(fp * 1000);
    out.innerHTML = '<strong>Precision (true alarms):</strong> ' + (ppv * 100).toFixed(1) + '% &nbsp;|&nbsp; <strong>Per 1,000 runs:</strong> ' + alarmsPer1k + ' alarms (' + falseAlarms + ' false alarms)<br>' + (ppv < 0.25 ? 'More than 3 in 4 alarms are false positives. Without measuring the clean arm, a 90% sensitivity headline hides an unusable monitor.' : (ppv < 0.6 ? 'Roughly half of alarms are false. Reporting sensitivity alone overstates operational value.' : 'Strong signal-to-noise ratio because the clean-arm false-positive rate stays low relative to base rate.'));
  }
  tEl.oninput = fEl.oninput = pEl.oninput = update;
  update();
})();
</script>

The related trap is a control that cannot fail. In a transfer study I randomised a codon to remove a suspected leak, the result held, and I briefly believed the leak was not there. Randomising a codon was simply too weak an operation to destroy the signal. Frameshifting the input and reverse-complementing it were decisive, and they killed the effect, identifying it as codon composition leaking through rather than biology. A control that cannot fail is decoration.

## Where averages hide the decision

My favourite result from this period is deflationary in a way I find genuinely instructive. I checked an optimised inference stack against the model it claimed to reproduce. Perplexity agreed to four decimal places. Per query, **24.7% of the top one percent of the ranking was reordered**.

The qualifier "per query" does real work there, and I had to be corrected on it while drafting this. Pooled across the corpus, the same comparison detects nothing: that gate failed on power and every bootstrap interval covered zero. The result exists only at the level a user actually experiences, one query at a time.

A neighbouring case: a detector I built reached AUC 0.804, which reads as respectable. Its coverage was 0.077, and it missed 99.5 percent of hill-climbing routes, matching a random null. The AUC was not false. It was answering a question nobody downstream was asking.

## Topology is not evidence

The one place I have a positive result, the discipline earned it rather than blocking it.

I trained 36 action-conditioned world models on egocentric range observations from a robot moving in a plane. No model received its own pose and no pose term entered the loss. The question was whether a heading variable appears on its own.

In the recurrent models, persistent homology found a ring in hidden state in 7 of 8 always-observed runs and in 7 of 8 temporally shuffled-action controls, and those controls cannot integrate heading even in principle. So in those backbones the ring was not the finding. A ring in network activity can be inherited from a circular stimulus, imposed by a training target, or selected by the analysis pipeline without the network using it.

The qualifier is load-bearing and I nearly published without it. In the transformer the same detection rule fires on 1 of 4 always-observed models and 0 of 4 shuffled ones, so there the topological statistic does discriminate. "Topology is not evidence" is a claim about my recurrent architectures, not a general law, and a close review of my own draft caught me stating it as the latter.

What separated the conditions was fidelity, meaning how closely the coordinate around the ring tracked physical heading at the exact steps where the model had no observation and had to integrate. Withholding observations during training raised that fidelity over the matched shuffled-action null, with every paired difference agreeing in sign. The faithful ring then behaved like an attractor: off-manifold displacement decayed and an induced phase offset persisted in the ring's internal phase.

Rotating the ring's plane changed the model's predicted observation toward the rotated heading, and here I lead with the control rather than the effect. The shuffled-action null steers at gain 0.735 and the always-observed models at 0.767, against 0.897 for blackout training. Every trained network's ring plane feeds its observation readout, so rotation on its own does not show that the blackout model uses the coordinate. Fidelity under forced integration carries that weight.

## The case where you cannot hold the positive class

In biosecurity evaluation you cannot assemble the positive class. The material that would define a correctly flagged input is material one must not acquire or characterise. That single constraint explains why the field publishes developer-measured sensitivity on data nobody outside can inspect, and why the operating characteristics of deployed screening tools remain largely unknown to the people running them.

My proposed route is to invert the measurement. Specificity requires no hazardous input at all. What a safeguard does on benign input is half of its operating characteristic, it is almost entirely unpublished, and a false-positive result tells an operator where screening costs come from while telling an adversary nothing useful. Admit only inputs that are benign to begin with, or inputs derived by an operation that provably destroys function while holding a nuisance variable fixed. If the safeguard fires on a composition-preserving shuffle, the flag was reading composition.

## What the checklist does not buy

Coverage over a taxonomy I wrote myself is a lower bound on what my method can see and never a guarantee, since failure classes with no observable consequence never entered the taxonomy in the first place. Anything measured inside a simulator is a statement about the simulator.

What the gates buy is narrower: numbers whose denominators I can name.

One pattern in my own record surprised me when I went looking for it. In one project I proposed seven mechanisms to explain an observation, and all seven died on first contact with a direct test. Over the same period not one of the *observations* fell. The phenomena replicate and every explanation I offered for them was wrong. A measured effect with an interval attached survives contact with other people. "We have a position-dependence at p = 0.0035 and no idea what causes it" is a stronger sentence than any causal story I have attached to it.

The newest gate on my list was added while writing this post. Three of my own automated gates turned out to guard nothing. A script verifying every number in a paper printed success while the paper would not compile, because the placeholder macros it checked were themselves reproducible. A test catching a specific overclaim failed to fire when I reintroduced the overclaim because a line wrap split the phrase. A third safety gate checked `RELEASE.md` for the substring `C7 discharged:`, which the template instructions inside `RELEASE.md` quoted verbatim, opening the gate the moment the template file existed.

In all three cases the gate passed while the defect was present. So the final gate is: **reintroduce the exact defect each check exists to catch, and confirm the check fails.** A gate that has never failed has not been shown to be connected to anything.
