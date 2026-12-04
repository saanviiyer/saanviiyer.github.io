# What the five "coming soon!" research rows used to say

Recovered from git history. These are the five rows on `/projects/` that now
show only a title and the year with "coming soon!" underneath.

Nothing was lost in one commit. The content came off in four passes between
8 and 26 October 2026, and the italic "coming soon!" line was added last, on
top of rows that were already stripped.

| commit | what it removed |
| --- | --- |
| `413ffce` | PRISM's venue line |
| `b46e73e` | the links and venue on action identifiability and PRISM, and made both rows unclickable |
| `1b5a0a5` | every remaining venue line, and the three-paper listing under the clinical row |
| `0367f14` | the links on the clinical, world-models and continual-learners rows, unlinking all three |
| `a9383ff` | added "coming soon!" to all five |

The richest version was `413ffce^`. Here is each row as it stood then.

---

## 1. Multimodality in medical AI: evaluating and simulating multiclinician workflow for brain lesions

**Venue line:** **oral**, AI4M3D @ ECCV 2026, **oral**, RCMLR @ NeurIPS 2026, HAIC @ NeurIPS 2026

**Papers listed under it:**

- "Structural-Functional Integration for Enhanced Detection of Subtle Epileptogenic Lesions: A Region-Localized, Clinically-Informed Multimodal EEG-MRI Framework" — oral, AI4M3D @ ECCV 2026
- "Right Number, Wrong Conclusion: Seven Failures in Clinical ML Evaluation" — oral, RCMLR @ NeurIPS 2026
- "Wait, Predict, or Defer? Evaluating an Offline Sequential Routing Policy for EEG Localization" — HAIC @ NeurIPS 2026

**Links:** project page → `/projects/clinical-ml/`

**Thumbnail linked to:** `/projects/clinical-ml/`

---

## 2. Action identifiability in protein-design agents, and evaluating biological agents

**Venue line:** MoML 2026 (MIT), AgenticLS, WiML, AI for Science, Trust-AI-Eval, GEM-Bio, Verify-Agents @ NeurIPS 2026

**Links:** project page → `/action-identifiability/`
(a later commit repointed this to `/pages/projects/action-identifiability/`)

**Thumbnail linked to:** the same project page

---

## 3. PRISM: Towards RL environments for de novo protein design

**Venue line:** oral, IEEE CIBCB 2026

**Links:** project page → `/projects/prism/`, code → `https://github.com/saanviiyer/PRISM`

**Thumbnail linked to:** `/projects/prism/`

---

## 4. Recurrent learning in robot world models

**Venue line:** RoBoWoMo @ IEEE IROS 2026, Robotics World Modeling @ NeurIPS 2026

**Links:** project page → `/robot-world-models/`, code → `https://github.com/saanviiyer/used_coordinates`

**Thumbnail linked to:** `/robot-world-models/`

---

## 5. Information over time in continual learners

**Venue line:** NeurReps, DevAI @ NeurIPS 2026

**Links:** project page → `/continual-learners/`, blog → `/writing/brain-like-learning/`

**Thumbnail linked to:** `/continual-learners/`

---

## Two things to check before any of this goes back up

**GEM-Bio.** The action identifiability venue line names it. Your own notes
record GEM-Bio as a venue that does not exist, so that entry should not return
as written.

**NeurReps.** The continual learners line names it, and it also appears in the
"things I'm proud of" list. It is not in `_data/awards.yml`, your resume, or the
publications page. Worth confirming before it is published in two places.

The five project pages themselves are all still live and unchanged. Only the
index rows were stripped, so restoring is a matter of putting the venue lines
and links back, not rebuilding any content.
