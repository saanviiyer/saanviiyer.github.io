# Prose of the five research project pages

Extracted from the live site source. Headings, paragraphs and list items only;
figures, scripts and styling stripped. Links are kept inline.

---

## Multimodality in medical AI

`saanviiyer.github.io/projects/clinical-ml/`

When a clinical model reports a gain, is it a gain a clinician could obtain in practice, or one that exists only because the evaluation already assumed part of the answer?

The same worry follows me into the clinic, where a number that looks like a gain can point a radiologist at the wrong part of the brain. A clinical model is usually judged by one benchmark number, and that number can be correct while the conclusion drawn from it is wrong. I build and evaluate clinical models against the decision they would actually support at the bedside. The main study asks whether an anatomical localization prior helps a 3D detector recover epileptogenic lesions it would otherwise miss. Restricting the search to the suspected lobe and looking for several candidate peaks recovers 14 of 25 missed lesions, 56%, against 1.4 expected by chance, with P below 0.001. That number is an upper bound reported under oracle localization, which means it assumes the correct lobe is already known, so I report it as a ceiling rather than an achievable EEG-guided result. Two further threads carry the same standard: a routing policy that decides per patient whether to wait, predict, or defer, and a catalogue of seven ways a clinical evaluation can report the right number and still support the wrong conclusion.

**01 The Challenge**

### The slide number and the bedside number are different things

A clinical model is usually judged by a single benchmark number, and that number can be right while the conclusion drawn from it is wrong. A detector can look strong on average and still miss the hard cases a clinician actually needs help with, and a result that quietly assumes the answer is already known can read as if the model found it. In this work I measure a clinical model against the decision it would really support, and say out loud which assumptions each number rests on.

When a clinical model reports a gain, is that a gain a clinician could obtain in practice, or a gain that only exists because the evaluation already assumed part of the answer?

These lesions can be small and low-contrast, so a detector that works on obvious cases can still fail on the subtle ones that bring a patient to imaging in the first place. The subtle ones are what I care about here, because the obvious lesions do not need a model.

When a method is told which lobe to search, its recovery numbers are an upper bound on what a deployable pipeline could achieve, because a deployable pipeline has to find the region first. Reporting the oracle number is useful, as long as it is read as the ceiling it is.

**02 The Approach**

### Report the achievable number, and label the assumptions

I separate what a method could do under ideal information from what it could do in practice, and I say which is which every time a number appears. Where a result depends on a region being known in advance, I report it as an upper bound under oracle localization, and I put the failure cases next to the gains. The standard is the same across all three threads: a number is only as trustworthy as the assumption printed beside it.

**03 Results**

### Three threads, one standard of evidence

### Detecting subtle epileptic lesions

Structural-functional integration for enhanced detection of subtle epileptogenic lesions

I wanted to know whether anatomical localization can help a 3D detector recover epileptogenic lesions it would otherwise miss. The intuition is simple: a detector that scores every voxel with one global threshold either sets the bar high and loses faint lesions, or sets it low and fills up with false positives. If you already suspect which lobe the lesion is in, you can lower the bar there and raise it everywhere else, so a faint lesion in the right place survives while noise elsewhere is suppressed. The method does that, and then searches for several candidate peaks inside the restricted region rather than trusting a single maximum. The recovery numbers below are upper bounds under oracle localization, which means they assume the correct region is already known rather than derived from EEG.

The zones come from clinical annotations and anatomical parcels, so the pipeline is told where to look. It works from those annotations rather than an EEG trace, which is why every recovery number here is an upper bound rather than an achievable EEG-guided result. Naming that gap is the part that matters.

- Zone-conditioned threshold Lower the bar inside the suspected zone, raise it outside. The method adjusts a 3D nnU-Net detection threshold by anatomical zone defined on SynthSeg parcels, lowering it inside the zone and raising it to 0.90 outside, so a faint lesion in the right place is kept while false positives elsewhere are suppressed.
- Lobe-restricted multi-peak search Look for several candidate peaks within the lobe. Inside the restricted lobe, the method searches for multiple peaks rather than a single maximum, which is what recovers lesions that a single-threshold detector places just below its cutoff.
As an upper bound under perfect (oracle) localization, the lobe-restricted multi-peak search recovered 14 of 25 missed lesions, which is 56%, against 1.4 expected by chance, with P < 0.001. This is an oracle ceiling rather than an achievable EEG-guided result.

Finer subregional restriction added no significant improvement over the lobe, so the lobe is the level at which the localization prior helps, and the right granularity for it.

The failure case worth stating is a wrong prior. Pointing the search at the opposite-side lobe drops recovery from 14 of 25 to 1, below the 9 the model recovers with no prior at all, so a wrong localization actively suppresses true lesions. Tightening the zone also costs, since the subregional zone dropped two cases the lobe had recovered. The prior has to be right, and no finer than the lobe.

The recovery of 14 of 25 assumes the correct lobe is already known. A deployable pipeline would have to find the lobe from data first, so the achievable number is lower than this oracle number. That is why I report it as an upper bound every time it appears, and why the next step is removing the assumption rather than tuning it.

This matters because the lesions that reach imaging are the subtle ones, and a prior that recovers 14 of 25 of the misses would change a patient's path only if a deployable pipeline can supply the lobe without being told it. The oracle number shows the ceiling is high enough to aim for, and the next step is reaching it from measured data.

Limitations. The localization zone is simulated from the confirmed lesion lobe, not from a measured EEG report or raw signal, so every recovery number is a ceiling a measured prior would approach. The recovery hyperparameters, the fusion scale, the flood-fill thresholds, the 0.90 out-of-zone threshold, and the 10 mm margin, were fixed a priori rather than tuned, and the recovered count is stable at 14 of 25 across a sweep of them, though they were set on this cohort with no held-out split and there is no external test set yet. The recovery step still needs a specificity check on healthy controls. The next step is a pipeline that takes localization from measured EEG, which removes the oracle assumption that makes these numbers an upper bound.

### Routing EEG localization decisions

Wait, predict, or defer? Evaluating an offline sequential routing policy for EEG localization

A model forced to answer every patient will answer the hard ones too, and a confident wrong localization is worse at the bedside than no answer, because it can send attention to the wrong region. So I evaluated a different design on 166 patients. Instead of always predicting, a policy watches the localizer's output as 10-second EEG segments arrive and decides, at each step, whether to report the current hemisphere, wait for another segment, or defer the patient after a fixed observation budget. Nothing is retrained, the policy replays held-out predictions, and I choose every threshold on training patients only. The policies are compared at 40% coverage, which means each answers the 40% of patients it is most willing to commit to and defers the rest.

What surprised me is that the signal that knows when to answer is agreement across segments rather than the model's own confidence. At 40% coverage, a policy that routes on cross-segment self-agreement, how often the separate segments point to the same hemisphere, answers its patients at 88.4% accuracy, against 70.0% for the model's own confidence, 67.3% for random routing, and 68.7% for answering every patient. The bootstrap gap between self-agreement and confidence is 18.7 points [95% CI +7.3, +30.6] over 4,000 resamples. The sequential policy reaches that accuracy on about 7.9 segments per answered patient, and reading all of a patient's segments before deciding gains almost nothing, 89.0%, while spending about three times as many observations. The tradeoff holds across segment orderings and observation budgets.

At 40% coverage, routing on cross-segment self-agreement answers patients at 88.4% accuracy against 70.0% for the model's own confidence and 68.7% for answering everyone, a bootstrap gap of 18.7 points [CI +7.3, +30.6], so the signal that knows when to answer is agreement across segments rather than confidence.

The useful quantity in the clinic is not average accuracy, it is how often the model is confidently wrong on a case a clinician would have caught. A policy that knows when to abstain can be worth more than one that is slightly more accurate on average, and the way to see that is to evaluate the decision, not the raw score.

This matters because it applies the same standard as thread 1 to deployment, that a model should be judged on the action it supports. Here the action is a triage choice, and the question is whether the policy improves that choice rather than whether it posts a higher number.

Limitations. This is an offline replay of a routing policy rather than an observed clinician-agent team, and a deferral has no measured downstream clinician outcome. Segment order is tested against random within-patient reorderings but is not a prospective arrival log, and the policy runs on cached out-of-fold predictions from a single clinical corpus.

### Seven failures in clinical ML evaluation

Right number, wrong conclusion: seven failures in clinical ML evaluation

This thread is the standard behind the other two, written down. It catalogues seven corrections to my own EEG-localization work where a statistic was computed correctly and still invited a conclusion that was wrong, each with the one worked number that changed and the claim it would have licensed. The oracle upper bound in thread 1 is the same kind of error these are about, a number that is right but assumes part of the answer, which is why that bound is labeled every time it appears. The catalogue gives a checklist a result has to pass before its number means what it seems to, applied first to my own.

- A denominator that flattered every model 2.00× over chance, but a spatial-blind model still clears 1.57×. A density-matched chance baseline corrects for how many channels a window labels, not which are a priori likely, so a read-out with the spatial structure removed still beats it by learning the class-frequency prior. The corrected floor is a model-free prior-only predictor at 1.37×. It would have licensed reading a chance-denominated margin as spatial skill.
- A threshold that moved when I added seeds A 90% prior beat no-prior at 3 seeds, and the effect reverses at 8. At 8 seeds a 90%-accurate prior is indistinguishable from no prior (p = 0.55), so break-even sits at or above 90%, and the derived claim that the localizer clears the bar does not survive. This one had no cheap diagnostic.
- An ablation that could not fail Coordinates looked inert (2.30→2.13×) because identity reached the head anyway. The read-out indexed tokens by channel position, so sensor identity survived however the coordinates were corrupted. With identity removed first, the same corruption costs 1.53→1.22×. Phrased as a mechanism rather than a measurement, this is the one that would have done the most downstream damage.
- A comparison missing one of its controls Pretraining credited the full 1.604, worth +0.072 against its own twin. I compared two pretrained encoders with only one random-init control. Giving EEGPT its own twin shows its pretrained 1.604 sits against a random-init 1.532, so pretraining is worth +0.072, not the whole number.
- Two ablations at incomparable granularities Sensor dominance (0.068 vs 0.80) is a tie once matched (0.300 vs 0.295). The two costs came from different read-outs at different severities, mid-range on one axis against the extreme of the other, so the dominance claim was an artifact of the comparison rather than the representation.
- The previous correction was also wrong The axes cannot be ranked becomes the sensor axis winning by 14.9 sd. Block permutation whitens rather than removing order, its cost collinear with spectral distortion at r = 0.998, and clean order-only and identity-only probes separate the axes decisively. The first and last claims would have read as a stable finding, with no sign that neither analysis behind them held.
- A single-site result I called cohort-wide A 262-case hurt column was 25 cases, all one site. The sweep capped at a sorted-filename prefix, which was one site. Re-run on the full cohort it is 259 of 262 with signs unchanged, but only then is it the multi-site statement the original number asserted.
Across seven self-reported corrections the value was computed correctly each time and the check changed what it licensed. Six were cheap to notice, a single run or count or question, and the seventh, the break-even threshold, had no cheap diagnostic, which is why I report it as an ordering rather than a threshold.

Each failure is a trap the rest of this work is built to avoid, and naming them turns a set of habits into a standard someone else can apply. A reader can take the catalogue to a result, mine included, and ask which of the seven it might be making.

This matters because a correct number with a wrong conclusion is the hardest kind of clinical result to catch, since it passes review on its arithmetic. The catalogue is the review the arithmetic does not get.

Takeaways

### What the threads add up to

Limitations

Limitations across the line. The strongest detection result is an oracle upper bound that a deployable pipeline has not yet reached, the routing result is an offline replay rather than a clinician-agent study, and the failure-mode catalogue is a set of self-reported corrections to my own EEG-localization work rather than a general audit of the field. None of these numbers should be quoted outside the papers until the appendices are complete.

Cite

---

## Action identifiability in protein-design agents

`saanviiyer.github.io/pages/projects/action-identifiability/`

Molecular design agents choose interventions by scoring predicted outcomes, which only works if the scorer distinguishes the actions available to the policy. I test that requirement directly, using 78 COSMIC mutational processes as the action space and distance in ESM-2 representation space as the score. Median pairwise distance falls from 0.815 between native mutational spectra to 0.0068 between ESM-2 outcome regions, a 120× compression, and a composition-matched control reproduces the destinations. A learned policy names the true action in 7.55% of held-out cases, and split-conformal prediction reaches 92.2% coverage only by returning 66.8 of 78 actions on average. At 100 scorer calls, adaptive action selection reaches mean target distance 0.177, against 0.165 for a fixed policy and 0.173 for a random one, and an independent Pfam profile HMM finds no PF17041 hits at the curated threshold. Biological admissibility and scorer-level action identifiability are different properties. An agent should test whether its scorer separates candidate actions before it reports a mechanism.

### the setup

A closed-loop molecular agent proposes an intervention, scores the molecule it produces, and uses that score to choose the next action. The loop searches large spaces efficiently, but only when the scorer resolves the actions available to the policy. If several interventions produce indistinguishable scored outcomes, the agent cannot tell which one caused a result, and the mechanism it reports afterwards is a guess. I call this requirement action identifiability: whether the agent's own scoring model distinguishes the outcomes of competing actions.

Identifiability is not biological admissibility. An action can represent a valid biological process while the scorer discards exactly the information that separates it from the others. The two properties come apart, and most pipelines check only one of them.

the testbed needs an action space whose ground-truth distinctions are known independently of any learned model. COSMIC single-base-substitution signatures give that. each signature is a distribution over 96 trinucleotide substitution types, catalogued from a real mutational process, in its own model-free parameterization. an action is a signature. executing it on a coding sequence samples compatible substitutions and produces a mutant, which i translate, embed with ESM-2, and score by cosine distance to a target Pfam-domain centroid, lower being better. that gives both halves of the comparison: how far apart two actions are as processes, and how far apart their outcomes are after scoring. the score measures movement in representation space. it does not measure protein function or acquisition of the target domain, and that distinction turns out to carry the paper.

### distinct processes reach the same place

across all 3,003 pairs of the 78 signatures, median distance between native 96-channel spectra is 0.815 and median distance between their ESM-2 outcome regions is 0.0068. the scored action space is roughly two orders of magnitude tighter than the space the actions actually live in. 1,780 pairs, 59.3%, are more than 0.5 apart in COSMIC space and fall within 0.011 of each other after scoring. SBS1 and SBS7a, clock-like ageing and UV exposure, are 0.952 apart as spectra and 0.0055 apart as outcomes.

scrambling trinucleotide context and mutation placement while preserving the realized substitution composition reproduces each action's ESM-2 destination to within cosine 0.02. at the four-signature scale the same control moves the destination by 0.0081 ± 0.0016 against a seed-to-seed floor of 0.0014 ± 0.0005, so context does register, 5.8× above the sampling floor, but the effect is 3.6 to 7.3× smaller than the separation between signatures with different substitution composition. the three collapsed processes are all C>T dominated and SBS17a is T>C dominated, which is the composition axis rather than the biology.

across all 3,003 pairs, biologically distinct mutational processes often reach similar ESM-2 destinations, and the separation that survives tracks broad substitution composition rather than the trinucleotide context that defines a signature. an agent in this representation should return the compatible set or abstain, not name one process.

the measurement procedure did much of the work. stop-at-first-stop translation turns 524 of 2,028 simulated mutants, 25.8%, into one-residue placeholders, and per-signature placeholder count alone explains R² = 0.683 of pairwise destination distance at 8M and 0.870 at 650M. a length control removes the artifact, but the binary collapse rate is then strongly scale-dependent, 23.8% of pairs at or below the 0.011 threshold at 8M against 72.5% at 650M. i report both and do not pick one as a catalogue-wide rate.

### controls remove the gains

on the PF17041 target the structured action looks like it works. it reduces ESM-2 distance by 0.0736 ± 0.0030 across five seeds against 0.0218 ± 0.0051 for edit-count-matched random mutation, an improvement of 0.0519 with paired-bootstrap 95% CI [0.0477, 0.0573]. that is the result a design paper would report and stop. then composition matching erases it.

the paired difference between the structured action and its composition-matched control is −0.0027, 95% CI [−0.0063, 0.0012]. there is no evidence that trinucleotide context or mutation placement, the things that actually define a mutational signature, add steering power beyond the substitution composition ESM-2 already preserves.

scorer feedback adds nothing either. an unselected-drift control scores every proposal and accepts it regardless of the score. it improves target distance by 0.0737 against 0.0736 under Metropolis selection, and for the random arm 0.0236 unselected against 0.0218 selected. whatever the loop gains, it gains from the proposal distribution rather than from the feedback.

### adaptive selection does not pay for itself

giving the agent more candidates to evaluate does not rescue it. at 100 ESM-2 scorer calls, five-action one-step lookahead reaches mean target distance 0.177 against 0.165 for a fixed action and 0.173 for random selection. adaptive is worse than fixed by +0.0113, 95% CI [+0.0082, +0.0143], and worse than random by +0.0042, 95% CI [+0.0021, +0.0057]. lookahead spends scorer calls on comparisons the scorer cannot resolve and pays for them in lost transitions. evaluating more candidate actions does not improve optimization when the feedback carries too little usable information.

every apparent gain in this loop survives only until a matched control is added. composition matching removes the advantage of the structured action, unselected drift removes the advantage of scorer feedback, and an equal scorer-call budget removes the advantage of adaptive selection. the arm that looks like steering is doing the work of its own substitution composition.

### what the policy can and cannot do

a supervised policy trained on 35,403 realized Pfam-domain transitions predicts which of the 78 signatures produced a given transition. on a protein-grouped split it reaches 7.55% top-1, against 6.12% for a nearest-neighbor baseline and 1.28% for uniform chance. measured against a train-only per-(origin, target) frequency lookup the edge is +0.93 percentage points, 95% CI [+0.71, +1.27], and top-5 is 19.65% against 16.93%. the policy carries real information about action choice and still predicts the wrong action in 92.45% of held-out cases.

it also does not generalize to unseen actions. holding out complete COSMIC processes drops top-1 to 0.8%, below the 1.3% uniform baseline, and holding out SBS17a yields 0% recovery. the model interpolates among action classes it saw in training rather than learning what a signature is.

set-valued prediction raises coverage by returning most of the catalogue. a direct ESM-2 neighborhood reaches 82.6% coverage at mean set size 58.2. adaptive prediction sets reach 92.2% coverage and return 66.8 actions on average, with median size 78, the entire catalogue. abstention produces smaller outputs, but retaining 8.6% of test cases yields only 33.0% conditional accuracy. this is what a non-identifiable action space looks like from the inside: the uncertainty quantification is not malfunctioning, it is correctly reporting that the evidence does not single out an action.

### decoding is not identifiability

the representation is not empty, and it is worth being precise about that. a probe that reads an ESM-2 displacement and names which of five processes produced it reaches 66% five-way accuracy against 20% chance, and 89% on SBS17a. the structure of the errors is the finding. the confusions are not random, and SBS1 is confused with SBS2 even though their COSMIC spectra are near-orthogonal at cosine 0.02. the representation decodes a real signal and still merges processes the catalogue separates.

a readable signal is not a separable action. the probe reads the enacting process at 66%, yet the agent's own loop merges processes the catalogue holds apart, and the interface at the end of this is a compatible set or an abstention rather than a named mechanism.

### validating outside the objective

the optimization moves proteins measurably closer to the PF17041 centroid, and the obvious question is whether that means anything biologically. an independent Pfam profile HMM, evaluated with HMMER 3 against the PF17041.11 SasG E profile, answers it: no evaluated sequence passes Pfam's curated gathering threshold. under a permissive reporting threshold none of the five structured-action sequences produces a match at all, and other arms produce only weak, non-significant hits with best E = 0.34.

The objective is also exploitable. An agent making unconstrained single-residue edits drives cosine distance to the PF17041 centroid from 0.26 to 0.009 over 200 edits. I report that against the minimum rather than the mean of a natural-protein reference set, because the standard deviation is not identified here: the reference set behind the figure I previously reported cannot be reconstructed, and recomputing the band on every available input gives 0.227 ± 0.084, 0.216 ± 0.078 and 0.281 ± 0.073, which would place the endpoint 2.6, 2.7 or 3.7 standard deviations below depending on a choice nobody recorded. The endpoint does sit below the closest approach of all 247 natural proteins I can measure, 0.105, and an order of magnitude below their mean of 0.216. ESM-2 naturalness falls over the same trajectory from −0.406 to −0.474, which is 0.9 standard deviations from that reference mean and therefore inside the natural band, not below it. The plausibility signal I removed does detect the departure, but the objective and that self-check both live in ESM-2, so passing a check in the same representation is not independent evidence.

movement under the ESM-2 objective is supported; acquisition of PF17041-like sequence properties is not. these are different claims, and only the first is measured by the thing the agent optimizes.

because it was defined from the SBS1 to SBS7a distance in the original four-signature 8M uncontrolled experiment, and it does not carry the same meaning elsewhere. it contains the SBS1, SBS7a and SBS2 reference cluster in two of the four model-by-readout conditions and splits it in the other two. picking the condition where it behaves after seeing the result would overstate collapse, so the catalogue-wide conclusions rest on continuous distances and within-process spread instead.

### what it adds up to

### the three-step evaluation this implies

- measure whether the scorer distinguishes the actions available to the policy. compare distances in the action's own parameterization against distances between scored outcomes. it is cheap and it is diagnostic.
- compare optimization against controls matched for proposal distribution, edit count, sequence length and scorer-call budget. each of these removed a result that would otherwise have been reported.
- validate the molecular claim with a measurement independent of the optimization objective. if the objective and the check share a representation, passing the check is not evidence.
if the scorer cannot resolve competing actions, the right behavior is to return a useful uncertainty set or abstain, not to name a mechanism.

### Next steps

- Advance PRISM into a deployable RL environment. The design loop already has what most biological RL environments lack: an objective I have shown to be gameable, and a referee that does not share the objective's representation. That makes it a benchmark for reward hacking rather than a design tool, and the negative result above is what validates it. The scope decision comes first, because an environment that accepts an arbitrary target is a different artifact from a measurement with a fixed one.
- Test at larger scale, with more compute and more data. Every result here rests on ESM-2 8M and 650M, which share training data and tokenisation, so the scale comparison is not an independent replication. Whether the collapse persists in a model family trained differently is the open question, and it is the one that decides how far these conclusions travel.
Limitations. the steering and decoding experiments cover a subset of signatures while the destination analysis covers all 78, so catalogue-wide overlap is established and per-signature steering specificity is not. ESM-2 8M and 650M share training data and tokenisation, so the scale comparison is not an independent-model replication. the 0.011 collapse bar is inherited from an earlier four-signature experiment and does not carry identical meaning across every model-by-readout condition, so the catalogue-wide conclusions rest on continuous distances rather than on that threshold. the unconstrained optimisation result shows this objective can be exploited under single-residue search, not that every constrained design objective fails the same way. conclusions apply to the action–scorer pair studied here; other molecular actions or scorers may preserve more mechanistic information, which is the point of making it a measurable question rather than an assumption. methods that steer protein representations are dual-use, so the action space is restricted to characterised processes and the work audits failure modes rather than claiming successful molecular design.

### Related writing

I have written this line of work up at greater length in the technical writing: the [evaluation and measurement posts](/writing/) cover the trivial-baseline result, the verifier red-teaming, and what I now require of a result before I report it.

Cite

---

## PRISM: Towards RL environments for de novo protein design

`saanviiyer.github.io/projects/prism/`

If a protein model's embedding moves the same way every time you apply a mutational process, does that mean the process changed the protein's biology?

I expected a mutational process to leave a clean trace in a protein model, and the controls taught me the opposite: a clean number earns trust only after it clears its controls. A mutational signature is the fingerprint a mutational process leaves on DNA, a specific pattern of base changes. A protein language model turns a protein sequence into a vector, and a lab can read a lot about a protein off that vector instead of measuring it. PRISM asks whether a mutational process, applied to the DNA that codes for a protein, moves that protein in a consistent direction through the model's vector space, which would be a readout of the functional change the process causes from sequence alone. Across all 78 cancer single-base-substitution signatures, one signature, SBS17a, moves proteins toward the same family, PF17041, and ranks first of 78 in two independent groups of families, which looks like an effect. The controls change the reading: a scramble that keeps amino-acid composition but destroys the signature's structure reproduces 72% of the movement, protein length alone explains 94.1% of how far proteins move, and a probe that names signatures at an AUC of 0.94 on familiar ones drops to 0.775% on signatures it never saw. A repeatable movement in a model's representation is a fact about the model, and it becomes a fact about biology only after it clears controls for composition, length, and transfer.

**01 The Challenge**

### Why it matters where a model's embedding moves

Most protein machine learning now runs through embeddings. A protein language model is trained on millions of natural protein sequences, and it learns to map any sequence to a vector, called an embedding, that packs in much of what the model knows about proteins. Because that vector is so informative, labs increasingly read function, stability, and family membership off it rather than measuring those things in an experiment. That habit raises a direct question: if you take a biological process that changes DNA, apply it to the gene for a protein, and watch where the protein's embedding moves, does the movement tell you what the process did to the protein?

A mutational signature is a clean way to ask this. A mutational process, such as a kind of DNA damage or a faulty repair pathway, leaves a characteristic pattern of base changes behind, and the COSMIC catalogue lists 78 of these single-base-substitution signatures. If applying one signature to a gene consistently pushes the protein toward a single family of proteins in the model's space, that would be a readout of functional consequence from sequence alone, with no experiment needed. If instead the plainest properties of the sequence reproduce it, that is a warning that reading biology off the geometry of an embedding is easy to get wrong. The reason to care either way is that the same move, reading a conclusion off where an embedding sits, now sits under a lot of protein and drug design, and it is only as trustworthy as the controls behind it. PRISM runs that test and then runs the controls that decide which of the two it is.

**02 The Approach**

### The setup, before any result

I want to start with what the pipeline measures, in plain terms, because every claim later depends on it. A mutational signature gives, for each possible base change in its local three-letter context, how likely that change is under some process. For each signature I walk a protein-coding sequence and draw substitutions from those probabilities, which gives a set of mutants that the process would tend to produce. I translate each mutant into protein and embed both the wild type, the original protein, and the mutants with ESM-2, a protein language model that turns a sequence into a fixed vector. I then compare each cloud of mutant vectors against a library of Pfam family centroids, where Pfam is a catalogue of protein families and a centroid is the average vector of a family, so a shift toward a centroid means the mutants look more like that family to the model.

Writing it with a little notation keeps the rest disciplined. For a signature and a starting protein, let the mutant embeddings be a cloud whose mean is m, and let the wild-type embedding be w. For a Pfam family with centroid c, the displacement is the reduction in cosine distance from the protein to c when I move from w to m, so a positive displacement means the signature moved the protein toward that family. Cosine distance is just a measure of how different two vectors point, so reducing it means the mutant mean points more like the family than the wild type did. A second model, a recommender, reads the origin family, the target family, their difference, and the signature's profile, and predicts which signature produced a requested move. The trajectory work runs on ESM-2 8M against a library of 27,481 Pfam centroids.

**03 Results**

### Three questions, asked in order

### One signature moves proteins toward one family, in two independent groups

The first question is whether any signature has a consistent destination. Of the 78 signatures, SBS17a is the one that most moves sequences toward the Pfam family PF17041, the SasG_E domain, and it ranks first on that family in two independent Pfam clans, where a clan is a group of related families. I focused on the two-clan result because a direction that shows up once could be noise, while a direction that shows up in two unrelated groups of proteins is more likely to reflect a mechanism, so it is the one I put through the controls that follow.

SBS17a is the top-ranked signature of 78 for moving proteins toward PF17041, and it holds that rank in two independent clans. The rank survives the read-through rerun, while uniqueness changes: once stop codons are decoded through rather than truncating the sequence, six signatures pick PF17041 as their modal target and hub-corrected enrichment falls from 60.7× to 18.7×, so SBS17a is first among several rather than the only signature that lands there.

### Composition and length account for most of that movement

A movement is biological only if it needs the signature at all, so I try to reproduce it without one. Composition is the first thing to rule out. A protein is a string of amino acids, and the model's embedding depends heavily on which amino acids are present, so two proteins with the same makeup in a different order can land near each other in the model's space for no functional reason. I build a composition-matched scramble, which keeps the amino-acid makeup of the mutants but shuffles away the signature's specific structure, and I measure how much of the steering survives. The measured SBS17a direction reduces cosine distance to the PF17041 centroid by 0.0425, the scrambled direction keeps 0.0306 of that, and the ratio is 72% over five seeds, so most of the movement needed only the composition.

Length is the second thing to rule out. Signatures differ in how often they create a stop codon, which ends translation early and makes a shorter protein, and shorter proteins move differently in the model's space for reasons unrelated to the mutational process. So I fit how far each signature moves proteins against the length of the translated protein, one point per signature across all 78, and length alone explains 94.1% of the variation. Between the two controls, the piece of the movement specific to the signature, rather than to composition or length, is small.

When the plainest properties of a sequence reproduce an effect, the effect is not evidence about the mutational process, and calling it a functional finding is the mistake a reader makes by default when an embedding moves in a clean direction. The controls turn an interesting picture into a bounded claim.

A composition-matched control reproduces 72% of the steering on the layer-5 steering readout, and about 34% of the excess over uniform on the trajectory readout, while protein length explains 94.1% of the displacement, so the signature-specific residual is small and on this evidence SBS17a is a candidate rather than a validated functional driver.

### A probe decodes familiar signatures; held-out ones are the real test

The last question is about a different kind of claim. A natural way to argue a model understands a signature is to show that you can read the signature back out of its embedding, with a probe, which is a small classifier trained on the model's internal vectors. That argument is weaker than it sounds, and this is where it breaks. I train an inverse probe to read an embedding shift and name the signature that produced it, and on signatures it saw in training it reaches an AUC of 0.94, where AUC near 1 means the shifts are cleanly separable. Then I hold out whole signatures and ask the probe to name mechanisms it never saw, and its top-1 accuracy falls to 0.775%, below the 1.28% a blind guess over the classes would give.

Decodability is the evidence people cite most often for a model understanding a concept, and here it is fully present while the model has learned nothing that carries to a new case. A probe that works on familiar examples and fails on unseen ones has memorized a fingerprint rather than a mechanism, and only the held-out test tells the two apart.

The probe reaches an AUC of 0.94 on seen signatures and 0.775% top-1 accuracy on held-out ones, so a decodable signal is evidence of in-distribution memorization rather than portable understanding.

Takeaways

### What the three findings add up to

Limitations

PRISM measures geometry inside one protein model's representation, so every number here is a statement about the model rather than about biological function. The trajectory results run on ESM-2 8M, and a 650M centroid library exists but covers too few clan-restricted families for a catalogue-wide comparison, so the results are untested at a larger model scale. The audit is demonstrated on one framework and one signature-domain finding, and its generality to other frameworks and signatures is open. There is no residue-level attribution yet, so nothing here isolates which positions carry whatever signature-specific residual survives the composition and length controls, and that is the experiment this points at next.

Cite

---

## Recurrent learning in robot world models

`saanviiyer.github.io/robot-world-models/`

A world model is a recurrent model trained to predict its own next observation, and to predict well when the world is partly hidden it has to hold an internal state. The interesting question is what that state becomes. If it becomes a clean variable that lines up with something concrete, like which way the agent is facing, you can read it, trust it, and steer it. If it stays a tangle, the model can still predict while carrying nothing you can use. I train action-conditioned world models on a robot's range sensors with no access to its heading, and a steerable heading variable appears only under partial observability: the lowest-fidelity blackout model tracks true heading at a ring-coordinate fidelity of 0.860 while the best control reaches only 0.613, so the two groups separate with no overlap, and the variable behaves like a continuous attractor that is steered causally. A companion study pushes the same question further, showing that a probe can read a coordinate out of the latent state that the dynamics set aside, and that the coordinates the dynamics do use are set by what the observation makes separable, not by the number of actuators.

**01 The Challenge**

### Why an internal variable is the thing to measure

Most work reads structure off a hidden state and calls it understanding, but structure is cheap. A ring can appear in a model whose dynamics ignore heading, so the shape alone leaves the question open. The deciding test is whether the model's own dynamics use the variable, and whether that variable stays faithful at the steps where the model has to integrate without seeing anything. Both studies here hold the measurement to one standard: a ring counts as evidence only once fidelity separates the conditions, and a decodable variable counts as a used one only once the dynamics act on it.

**02 Results**

### Two findings

### A steerable heading variable emerges only under partial observability

I train 36 action-conditioned world models on egocentric range observations from a robot moving in a plane, with no pose in the input and none in the loss, and ask whether a heading variable appears on its own. Hidden states form a ring in nearly every condition, and persistent homology finds one in 7 of 8 always-observed models and 7 of 8 shuffled-action controls, which have no way to integrate heading, so ring shape alone leaves the question open. The deciding test is fidelity, how closely the coordinate around the ring follows physical heading at the steps where the model has to integrate without seeing anything. Withholding observations during training lifts that fidelity by 0.421 on average over a matched shuffled-action null, with all 12 paired differences positive and the smallest of them 0.293, and the lowest-fidelity blackout model, at 0.860, still beats the highest-fidelity control, at 0.613, so the 36 models separate with no overlap.

The steerable ring behaves like a continuous attractor, which is the structure neuroscience proposes for head-direction cells. A perturbation off the ring decays back to it, while a shift in position along the ring is held rather than erased. Rotating the ring plane changes the model's predicted observation to the one for the rotated heading, at a gain of 0.897 and an R-squared of 0.998, so the variable is used causally, beyond mere correlation with heading. The shuffled-action null also steers, at a gain of 0.735, so the separation between the conditions rests on fidelity rather than on steering alone.

With no pose supervision, a predictive world model builds a heading variable that tracks true heading only under partial observability, where the lowest blackout model reaches 0.860 against 0.613 for the best control and the 36 models separate with no overlap, and the variable is a causally steerable continuous attractor.

### Decoding and use are separate properties

The heading result raised a sharper question. A probe can read a variable out of a model's latent state even when the model's own transition dynamics act on a different one, so decoding and use are different properties. To tell them apart I built a label-free test that uses only actions and the frozen model's own predictions: a candidate coordinate is a plane in the latent space, and the test asks whether rotating the state inside that plane reproduces the effect of an extra action, judged against a variance-matched null. A coordinate the dynamics use passes; a coordinate that is only decodable stays within the null. In the shuffled-action control from the heading study, heading decodes to within 20 to 24 degrees, yet the conjugate plane sits 69 to 83 degrees away, so the variable lives in a decaying trace of the last observation while the dynamics act elsewhere.

Which coordinates a model builds is decided by the observation, not the actuators. I trained the same model on three two-joint arms that differ only in how the image depends on the joints, with dynamics, action space, image size, sensor noise, architecture, training budget, and the estimator held fixed. The coordinate the model builds follows what the image makes separable.

Decoding and use come apart: a coordinate can be read from a world model's latent state while its dynamics act on a different one, and the coordinates the dynamics do use are set by what the observation makes separable, a serial arm gives one coordinate, a parity arm one, and a decoupled arm two. Both joint angles decode in every case, but the proximal joint's conjugacy margin is six times the distal joint's, so the observation, not the actuator count, sets the number of coordinates.

Takeaways

### What both studies share

Limitations

The heading study is in simulation on a planar robot with range sensors, so whether the same faithful variable appears from richer sensing or on hardware remains for later work. The coordinates study is established for 16x32 synthetic RGB, small convolutional GRUs, and two degrees of freedom, and the criterion as implemented tests a planar rotation, one group action among many, so non-circular coordinates, a comparison with the probing or activation-patching literature, and real robots and real video stay out of scope.

Cite

---

## Information over time in continual learners

`saanviiyer.github.io/continual-learners/`

What happens to an old skill when a model keeps training on new ones? The same training that teaches a new task can quietly overwrite an old one, and in a deployed model that is catastrophic forgetting with a cost attached, since the behavior being overwritten can be a capability or a safety property the model had before. Biologically inspired learning rules are often reported to forget less than backpropagation, so I tested whether the advantage survives a fair comparison on class-incremental Split-CIFAR-10. A rule that learns each new task less well also has less to forget, so I first calibrated an instrument, then scored each rule against backpropagation at the same learning accuracy, tuning the baseline as hard as the rule. Feedback alignment and direct feedback alignment matched backpropagation, predictive coding retained 0.21 points more, and replay added 10.6. Any retention advantage from locality on this protocol stays under a third of a point.

**01 The Challenge**

### Why a retention gain needs a matched baseline

A rule that learns each new task less well also has less to forget, so a retention number read on its own confounds how much a method protects old knowledge with how little it learned in the first place. A fair comparison has to hold learning accuracy fixed before it reads off forgetting. Most reports of biologically inspired rules forgetting less than backpropagation skip this step, which is the gap this project closes.

**02 The Approach**

### Calibrate an instrument, then compare at matched learning

I never let a strong rule compete against a weak baseline, so I match the learning accuracy of every method before comparing how much it forgets. Weakening backpropagation along a ladder of settings makes backward transfer almost a deterministic function of learning accuracy, with an R-squared of 0.995, which sets how small a difference I can resolve: a held-out error of 1.09 points. I then score each rule against backpropagation at the same learning accuracy, so a retention gain counts as evidence only once the baseline is tuned as hard as the rule.

**03 Results**

### One finding, and its boundary

### A fair baseline erases the retention advantage of local learning rules

Scored against backpropagation at the same learning accuracy, feedback alignment and direct feedback alignment matched backpropagation, predictive coding retained 0.21 points more with a 95% interval of [+0.11, +0.31], about a fifth of the instrument's own error, and replay added 10.6 points. Any retention advantage from locality on this protocol stays under a third of a point, while an explicit replay buffer is worth about fifty times as much.

Once learning accuracy is matched and the baseline is tuned fairly, the retention advantage of local rules stays under a third of a point while replay adds 10.6, so on this protocol retention tracks learning accuracy rather than locality.

Continued training of a deployed model, whether fine-tuning or reinforcement learning from human feedback, can erase capabilities and safety behaviors the model had before. That is catastrophic forgetting with a deployment address, and the one constraint this work adds is that any method claiming to protect earlier behavior has to be compared at matched learning of the new task.

Takeaways

### What it adds up to

Limitations

This result is scoped to class-incremental Split-CIFAR-10 with a growing head, which sits near a retention floor, and a wider-window replication is the next step. The architectures compared are feedforward convolutional networks, so this speaks to credit-assignment rules under this protocol and leaves recurrent or sequential architectures for later. The code will be released, and the Code link is held until then.
