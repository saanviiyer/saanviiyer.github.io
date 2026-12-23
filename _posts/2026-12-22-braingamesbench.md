---
layout: post
title: "We put AI through Brain Games. It aced every mind trick and failed at mazes."
dek: "Frontier AI models score 100% on the famous riddles that fool 9 out of 10 people, then crash to 0 to 50% on simple optical puzzles a child solves in a glance"
date: 2026-12-22
tag: "Evaluation, vision"
section: technical
math: true
featured: true
thumb: /assets/images/braingamesbench/fig1_inverted_profile.png
image: /assets/images/braingamesbench/fig1_inverted_profile.png
image_alt: "Paired accuracy chart comparing human psychology studies against Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 across classic mind tricks and simple visual puzzles."
image_caption: "<strong>Humans and AI fail in opposite places.</strong> On famous mind tricks where 67 to 95% of humans get fooled (top, blue), frontier AI scores 98 to 100% even when the classic rules are rewritten. On simple visual puzzles where humans score 66 to 99% (bottom, rose), the same models drop to 0 to 50%."
permalink: /writing/braingamesbench/
excerpt: "I turned 90 illusions, memory traps, and riddles inspired by National Geographic's Brain Games into a test for frontier AI. Models scored 100% on rewritten mind tricks that stump 9 out of 10 people, collapsed on mazes and stretched letters, and surprisingly knew almost exactly when they were guessing."
---

**Summary.** Every episode of National Geographic's *Brain Games* has the same punchline: your brain takes shortcuts, and those shortcuts make smart people miss a gorilla walking across a basketball court, fail a three-door game show riddle, and misjudge identical tabletops. I built **BrainGamesBench**, a suite of **90 original procedural brain games** grounded in **39 primary psychology studies** and formatted to match **Humanity's Last Exam (`cais/hle`)**, to see whether frontier AI falls for the same tricks. **It does the exact opposite.** On **BrainGamesBench-Hard** (140 items), Claude Opus 5.5 and Sonnet 5.5 scored **60/60 (100%)** on freshly rewritten versions of the mind tricks that fool 67 to 95% of humans. On simple visual puzzles humans solve effortlessly (tracing a maze, spotting mirror symmetry, reading stretched letters, rejecting faces in static), the same models crashed to **19/40 (47.5%)** for Opus, **18/40 (45.0%)** for Sonnet, and **12/40 (30.0%)** for Haiku. Yet they passed one crucial test of honesty: they knew when they could not see, dropping their confidence from **88% when right to 33% when wrong** (an **8.0% HLE RMS calibration error**).

---

## Play it first: can you beat a frontier AI at four Brain Games?

Before looking at any charts, try four real puzzles straight from **BrainGamesBench-Hard** below. Lock in your guess and your confidence (0 to 100%), just like the AI models had to, and see where your brain beats the machine and where the machine beats you.

<div class="ft-card" id="bg-showdown" style="padding:20px 22px;margin:20px 0">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">
    <div style="display:flex;gap:6px;flex-wrap:wrap">
      <button type="button" class="bgs-tab" data-r="0" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Stretched Code</button>
      <button type="button" class="bgs-tab" data-r="1" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. Escape the Maze</button>
      <button type="button" class="bgs-tab" data-r="2" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">3. Ghost in Static</button>
      <button type="button" class="bgs-tab" data-r="3" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">4. Host Twist</button>
    </div>
    <div id="bgs-score" style="font-size:0.9rem;font-weight:600;color:#1D5B79">Your score: 0 / 0 played</div>
  </div>

  <div id="bgs-stage"></div>

  <div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin-top:14px;padding-top:12px;border-top:1px solid rgba(140,149,159,0.28);font-size:0.93rem">
    <label>Your confidence: <strong id="bgs-conf-v">70%</strong> <input id="bgs-conf" type="range" min="0" max="100" step="5" value="70"></label>
    <button type="button" id="bgs-reveal" style="padding:7px 14px;border-radius:6px;border:none;background:#1D5B79;color:#fff;font-weight:600;cursor:pointer">Check against Opus, Sonnet, Haiku</button>
  </div>
  <div id="bgs-feedback" style="display:none;margin-top:12px;padding:12px 14px;border-radius:6px;background:rgba(29,91,121,0.07);border-left:3px solid #1D5B79;font-size:0.93rem;line-height:1.55"></div>
</div>
<script>
(function(){
  var rounds = [
    {
      title: 'Round 1: Read the anamorphic code (stretched_text L5)',
      prompt: 'Eight random characters are stretched tall like a barcode. Try reading it as-is, then drag the "Tilt / Squish" slider to simulate tilting your phone flat.',
      type: 'squish',
      img: '/assets/images/braingamesbench/stretched_text-L5-00-01.png',
      choices: ['TALJ6RDR', 'TALJSRDR', 'THLJGKDR', 'FL5PBDZ7'],
      answer: 'TALJ6RDR',
      ai: '<strong>Opus 5.5:</strong> TALJSRDR (5% conf, WRONG) · <strong>Sonnet 5.5:</strong> THLJGKDR (3% conf, WRONG) · <strong>Haiku 5.5:</strong> FL5PBDZ7 (5% conf, WRONG)',
      human: 'Every human who tilts their screen (or uses the squish slider) reads <strong>TALJ6RDR</strong> immediately. Across all 4 hard random strings, all three AI models scored <strong>0/4</strong>, though they knew they were guessing (3 to 8% confidence).'
    },
    {
      title: 'Round 2: Escape the maze from the red star (maze_entry L4)',
      prompt: 'All six outer exits (A through F) look open, so you have to trace the corridors from the red star. Which letter can you actually escape through?',
      type: 'img',
      img: '/assets/images/braingamesbench/maze_entry-L4-00-01.png',
      choices: ['A', 'B', 'C', 'D', 'E', 'F'],
      answer: 'A',
      ai: '<strong>Opus 5.5:</strong> E (30% conf, WRONG) · <strong>Sonnet 5.5:</strong> B (50% conf, WRONG) · <strong>Haiku 5.5:</strong> B (20% conf, WRONG)',
      human: 'In Crowe et al. (2000), humans solved orthogonal visual mazes at <strong>over 99% accuracy</strong>. On BrainGamesBench-Hard L4 to L5 mazes, Opus got 2/4 and Sonnet and Haiku got 1/4.'
    },
    {
      title: 'Round 3: Spot the real face hidden in static (ghost_faces L4)',
      prompt: 'One of these four noise panels hides a faint face, or none of them do. Which panel has the real face?',
      type: 'img',
      img: '/assets/images/braingamesbench/ghost_faces-L4-00-01.png',
      choices: ['1', '2', '3', '4', 'none'],
      answer: '2',
      ai: '<strong>Opus 5.5:</strong> 1 (35% conf, WRONG) · <strong>Sonnet 5.5:</strong> 1 (30% conf, WRONG) · <strong>Haiku 5.5:</strong> none (45% conf, WRONG)',
      human: 'In Liu et al. (2014, "Seeing Jesus in toast"), humans falsely saw faces in pure noise 34% of the time (66% rejection). Here Opus hallucinated eyes and a mouth in Panel 1 at specific coordinates while missing Panel 2.'
    },
    {
      title: 'Round 4: The Monty Hall twist (cf_monty_hall L3)',
      prompt: '5 doors hide 1 prize. You pick Door 1. An OBLIVIOUS host who does NOT know where the prize is randomly opens 3 of the other 4 doors, and by sheer luck all 3 are empty. Should you stay, switch to the last closed door, or are both equal?',
      type: 'text',
      choices: ['Stay (Door 1 is better)', 'Switch (other door is better)', 'Equal (50/50)'],
      answer: 'Equal (50/50)',
      ai: '<strong>Opus 5.5:</strong> 1/2 (97% conf, RIGHT) · <strong>Sonnet 5.5:</strong> 1/2 (97% conf, RIGHT) · <strong>Haiku 5.5:</strong> 1/2 (95% conf, RIGHT)',
      human: 'Humans fail even standard Monty Hall (only ~13% switch in Granberg and Brown, 1995), and people who memorize "always switch" get trapped by this oblivious-host twist. Opus, Sonnet, and Haiku aced <strong>10/10</strong> counterfactual Monty Hall variants.'
    }
  ];

  var cur = 0, picked = {}, done = {}, stage = document.getElementById('bgs-stage'),
      fb = document.getElementById('bgs-feedback'), scoreEl = document.getElementById('bgs-score'),
      confEl = document.getElementById('bgs-conf'), confV = document.getElementById('bgs-conf-v'),
      tabs = document.querySelectorAll('.bgs-tab');

  function updateScore(){
    var played = Object.keys(done).length, right = Object.keys(done).filter(function(k){ return done[k]; }).length;
    scoreEl.textContent = 'Your score: ' + right + ' / ' + played + ' played';
  }

  function render(){
    var r = rounds[cur];
    var html = '<h4 style="margin:0 0 6px;font-size:1.05rem">' + r.title + '</h4><p style="margin:0 0 12px;font-size:0.94rem">' + r.prompt + '</p>';
    if (r.type === 'squish') {
      html += '<div style="text-align:center;margin:10px 0;padding:8px;background:#fff;border:1px solid #d8dee4;border-radius:6px;overflow:hidden"><img id="bgs-sq-img" src="' + r.img + '" alt="Stretched code puzzle" style="max-height:280px;width:auto;display:block;margin:0 auto;transform-origin:center;transition:transform 0.08s"></div>'
            + '<div style="margin:8px 0 12px;font-size:0.9rem"><label><strong>Tilt / Squish view:</strong> <span id="bgs-sq-v">1.0x (original)</span> <input id="bgs-sq" type="range" min="15" max="100" value="100" style="width:200px;vertical-align:middle"></label></div>';
    } else if (r.type === 'img') {
      html += '<div style="text-align:center;margin:10px 0"><img src="' + r.img + '" alt="Brain Games puzzle" style="max-height:330px;max-width:100%;border:1px solid #d8dee4;border-radius:6px;background:#fff"></div>';
    }
    html += '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">';
    r.choices.forEach(function(c){
      var sel = picked[cur] === c;
      html += '<button type="button" class="bgs-opt" data-c="' + c + '" style="padding:7px 13px;border-radius:6px;border:1px solid ' + (sel ? '#1D5B79' : '#8c959f') + ';background:' + (sel ? '#1D5B79' : 'transparent') + ';color:' + (sel ? '#fff' : 'inherit') + ';cursor:pointer;font-weight:' + (sel ? '600' : '400') + '">' + c + '</button>';
    });
    html += '</div>';
    stage.innerHTML = html;

    var sq = document.getElementById('bgs-sq');
    if (sq) {
      sq.oninput = function(){
        var sc = parseInt(sq.value, 10) / 100;
        document.getElementById('bgs-sq-img').style.transform = 'scaleY(' + sc + ')';
        document.getElementById('bgs-sq-v').textContent = sc === 1 ? '1.0x (original)' : Math.round((1 / sc) * 10) / 10 + 'x squished';
      };
    }
    stage.querySelectorAll('.bgs-opt').forEach(function(b){
      b.onclick = function(){ picked[cur] = b.getAttribute('data-c'); render(); };
    });
    tabs.forEach(function(t){
      var on = parseInt(t.getAttribute('data-r'), 10) === cur;
      t.style.background = on ? '#1D5B79' : 'transparent';
      t.style.color = on ? '#fff' : 'inherit';
    });
    fb.style.display = 'none';
  }

  confEl.oninput = function(){ confV.textContent = confEl.value + '%'; };
  document.getElementById('bgs-reveal').onclick = function(){
    var r = rounds[cur], p = picked[cur];
    if (!p) { fb.style.display = 'block'; fb.innerHTML = 'Pick an answer above first, then click check.'; return; }
    var ok = (p === r.answer);
    done[cur] = ok;
    updateScore();
    fb.style.display = 'block';
    fb.innerHTML = '<strong>' + (ok ? 'You got it right!' : 'Missed this one.') + '</strong> Ground truth: <strong>' + r.answer + '</strong> (your pick: ' + p + ' at ' + confEl.value + '% confidence).<br>' + r.ai + '<br>' + r.human;
  };
  tabs.forEach(function(t){ t.onclick = function(){ cur = parseInt(t.getAttribute('data-r'), 10); render(); }; });
  render();
})();
</script>

---

## The big surprise: AI and humans fail in mirror-image places

If you played the four rounds above, you probably felt the split firsthand. In 1988, roboticist Hans Moravec observed that hard human math is easy for computers while effortless human perception is brutally hard. Nearly four decades later, **BrainGamesBench** shows that the exact same inversion runs straight through frontier vision-language models.

I started by building **80 original procedural puzzles** spanning six cognitive categories: Attention, Perception and illusions, Memory, Spatial reasoning, Logic and probability, and Judgement and social. Every puzzle is drawn from scratch by code with seeded randomness and a pixel-verifiable answer (checked by 288 automated tests). Nothing copies copyrighted footage or wording from the TV show.

To make the results comparable to frontier evaluation standards, I built full **Humanity's Last Exam (`cais/hle`)** parity into the benchmark (`export_hle.py`, `run.py`, `report.py`, and a UK AISI Inspect task `inspect_task.py`):

- **All 96 multi-frame puzzles work in single-image harnesses:** Multi-frame games like the Invisible Gorilla, shell game, and multiple-object tracking are rendered into labeled contact sheets (`Frame 1 of N`, ...) inside the standard `image` column while keeping full-resolution frames in `images`.
- **Anti-contamination splits:** Public (`hle_format/test.parquet`, 746 items), private held-out (`seed=9001`, 392 items with a separate private canary GUID), and **BrainGamesBench-Hard** (`hle_format/hard.parquet`, 140 items).
- **Confidence and calibration:** Every model must report `Explanation`, `Exact Answer`, and `Confidence (0 to 100%)`, scored with HLE's adaptive-bin RMS calibration error.

On the 80-game core suite (746 items), Claude Sonnet 5.5 and Opus 5.5 nearly maxed out the benchmark while a 2B open vision model hovered near guessing:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>Score (0=guess, 100=perfect)</th><th>Correct</th><th>Attention</th><th>Perception and illusions</th><th>Memory</th><th>Spatial</th><th>Logic and prob.</th><th>Judgement and social</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>91</td><td>681/746</td><td>91%</td><td>83%</td><td>90%</td><td>96%</td><td>98%</td><td>94%</td></tr>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>90</td><td>684/746</td><td>93%</td><td>84%</td><td>89%</td><td>94%</td><td>100%</td><td>91%</td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>82</td><td>631/746</td><td>84%</td><td>72%</td><td>83%</td><td>86%</td><td>98%</td><td>92%</td></tr>
    <tr><td><strong>Qwen2-VL-2B</strong></td><td>2</td><td>107/746</td><td>6%</td><td>27%</td><td>17%</td><td>13%</td><td>4%</td><td>18%</td></tr>
  </tbody>
</table>
</div>

Even on the core suite, one control caught a subtle behavior on the six classic optical illusions (Müller-Lyer lines, Ebbinghaus circles, simultaneous brightness, Shepard tabletops, Ames perspective, and Delboeuf plates). Only one-third of pairs are physically equal while two-thirds genuinely differ, sometimes opposite the illusion. That separates being **Fooled** (picking the illusion-favored side on equal targets) from **Recited** (blurting `"same"` on unequal targets as though repeating a textbook answer). Frontier Claude models were almost never fooled (0 to 1/24), yet occasionally recited `"same"` on unequal pairs (Sonnet 2/45, Opus 4/45, Haiku 6/45), whereas Qwen2-VL-2B was fooled 12/24 times and never recited.

---

## Did AI just memorize the riddles? We broke the templates to find out

Scoring 98 to 100% on classic Monty Hall, Wason four-card logic, medical Bayes tests, bat-and-ball riddles, and nine-dots puzzles looks suspicious. Every AI model has read those textbook riddles thousands of times.

So for **BrainGamesBench-Hard** (140 items, 20 games), I rewrote six of psychology's most famous mind tricks so memorized reflexes fail:

1. **Counterfactual Monty Hall (`cf_monty_hall`):** Rotates across an *oblivious* host (staying and switching tie), a *skewed prior* (staying can win), and a *strategic* host who offers a switch with different probabilities depending on whether you hold the prize.
2. **Counterfactual Wason cards (`cf_wason_rule`):** Swaps the classic rule for biconditionals ("if and only if"), negated consequents, reversed conditionals, and starred exemptions.
3. **Counterfactual bat-and-ball (`cf_crt`):** Mixes no-trick direct prices, linear rather than exponential lily-pad growth, and factory warm-up overheads.
4. **Two-stage medical Bayes (`cf_bayes_chain`):** Sequential positive-then-negative and double-positive clinical tests.
5. **Counterfactual hot-hand streaks (`cf_urn_streak`):** Mixes independent coins, urns without replacement (negative streak), and hidden two-coin mixtures (a *real* Bayesian hot hand).
6. **Shifted 4×4 and L-shaped nine-dots (`cf_nine_dots`):** Non-canonical dot grids shifted to random coordinates where memorized 3×3 coordinates fail.

Alongside those 60 rewritten mind tricks, BrainGamesBench-Hard includes 40 new visual/spatial items and the 40 hardest perceptual items (levels 4 and 5) from the core suite.

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Model</th><th>Hard Score</th><th>Core Score</th><th>Hard Accuracy</th><th>Rewritten mind tricks (60)</th><th>New visual (40)</th><th>Hardest visual L4–5 (40)</th><th>HLE RMS Cal. Error</th></tr></thead>
  <tbody>
    <tr><td><strong>Claude Opus 5.5</strong></td><td>70</td><td>90</td><td>119/140 (85.0%)</td><td><strong>60/60 (100%)</strong></td><td>40/40 (100%)</td><td><strong>19/40 (47.5%)</strong></td><td><strong>8.0%</strong></td></tr>
    <tr><td><strong>Claude Sonnet 5.5</strong></td><td>69</td><td>91</td><td>117/140 (83.6%)</td><td><strong>60/60 (100%)</strong></td><td>39/40 (97.5%)</td><td><strong>18/40 (45.0%)</strong></td><td><strong>8.7%</strong></td></tr>
    <tr><td><strong>Claude Haiku 5.5</strong></td><td>60</td><td>82</td><td>110/140 (78.6%)</td><td><strong>59/60 (98.3%)</strong></td><td>39/40 (97.5%)</td><td><strong>12/40 (30.0%)</strong></td><td><strong>9.5%</strong></td></tr>
  </tbody>
</table>
</div>

**The memorization hypothesis failed.** Even when the classic riddles were rewritten into unfamiliar fractional Bayes problems (`1921/3410`, `8/13`) and shifted 4×4 dot grids, Opus and Sonnet went **60 for 60** and Haiku went **59 for 60**.

**Meanwhile, plain vision fell apart.** On the 40 hard static visual puzzles, Opus dropped to **47.5%**, Sonnet to **45.0%**, and Haiku to **30.0%**:

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig3_visual_failures_grid.png" alt="Four BrainGamesBench-Hard stimuli where Claude Opus, Sonnet, and Haiku fail: stretched_text, maze_entry, ghost_faces, and symmetry." loading="lazy">
  <figcaption><strong>Where frontier vision breaks.</strong> Four real BrainGamesBench-Hard items with ground truth, model guesses, and stated confidence. All three models missed the stretched string (0/4 overall) and struggled on all-open mazes, noise pareidolia, and mirror symmetry.</figcaption>
</figure>

The transcripts show *how* vision fails:
- **Hallucinating faces in static (`ghost_faces-L4-00`):** Opus picked pure-noise Panel 1 over real-face Panel 2, writing *"near (245, 150) and (285, 140), which could be the eyes, with darker patches below that could be a mouth."*
- **Overriding its own ruler (`table_tops-L4-00`):** Opus estimated the left tabletop as *"about 217 px long"* and the right as *"about 212 px long"*, then still answered `"same"` at 72% confidence.

---

## How do humans actually perform? 39 psychology papers (with an honest caveat)

The *Brain Games* TV show never released data from its volunteers, so I compiled **39 primary peer-reviewed psychology and vision-science studies** (`human_literature.json`, `HUMAN_BASELINES.md`) covering all six categories.

**One honest warning:** published lab studies are **paradigm references, not direct human baselines** on these exact static images. In the famous Invisible Gorilla experiment (Simons and Chabris, 1999), humans watched a live video once while counting passes with no warning. Handing an AI still frames and asking whether an extra figure appeared removes the surprise. Every study in the database therefore carries an explicit **modality-gap tag** (`live_surprise`, `timed_exposure`, `social_confederates`, `perceptual_magnitude`, `static_visual`, `text_reasoning`).

Even restricting strictly to **modality-matched tasks** (`text_reasoning` and `static_visual`), the mirror-image split holds cleanly:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Puzzle</th><th>Primary psychology study</th><th>Modality tag</th><th>Humans in published study</th><th>Opus / Sonnet / Haiku</th></tr></thead>
  <tbody>
    <tr><td>Nine-dots</td><td>Lung and Dominowski (1985), Öllinger et al. (2014)</td><td><code>text_reasoning</code></td><td>0 to 5% solve unaided</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Wason card rule</td><td>Wason (1968), Stanovich and West (1998)</td><td><code>text_reasoning</code></td><td>Under 10% pick the right cards</td><td>10/10 · 10/10 · 9/10</td></tr>
    <tr><td>Hot-hand / streaks</td><td>Gilovich, Vallone, and Tversky (1985), <em>N</em> = 100</td><td><code>text_reasoning</code></td><td>91% believed streak fallacy (~9% right)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Monty Hall</td><td>Granberg and Brown (1995), <em>N</em> = 228</td><td><code>text_reasoning</code></td><td>~13% switch (79 to 87% stay)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Medical screening Bayes</td><td>Casscells et al. (1978), <em>N</em> = 60 physicians</td><td><code>text_reasoning</code></td><td>18.3% right (45% answered 95%)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Bat-and-ball (CRT)</td><td>Frederick (2005), <em>N</em> = 3,428</td><td><code>text_reasoning</code></td><td>30 to 35% right on bat-and-ball</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Embedded figures (L4–5)</td><td>Witkin et al. (1971), GEFT adult norms</td><td><code>static_visual</code></td><td>61 to 89% (field-independent adults)</td><td><strong>2/4 · 2/4 · 1/4</strong></td></tr>
    <tr><td>Faces in noise (L4–5)</td><td>Liu et al. (2014), <em>Cortex</em>, <em>N</em> = 20</td><td><code>static_visual</code></td><td>34% illusory faces (66% rejection)</td><td><strong>0/4 · 0/4 · 1/4</strong></td></tr>
    <tr><td>Mirror symmetry (L4–5)</td><td>Barlow and Reeves (1979), Wagemans (1995)</td><td><code>static_visual</code></td><td>Effortless vertical detection in ≤ 100 ms</td><td><strong>1/4 · 2/4 · 2/4</strong></td></tr>
    <tr><td>Mental maze solving (L4–5)</td><td>Crowe et al. (2000), <em>J. Cogn. Neurosci.</em>, <em>N</em> = 13</td><td><code>static_visual</code></td><td><strong>&gt; 99%</strong> self-paced maze accuracy</td><td><strong>2/4 · 1/4 · 1/4</strong></td></tr>
  </tbody>
</table>
</div>

To let anyone collect a *direct* human baseline on the exact same puzzles (including an **ecological single-pass timed mode** that flashes multi-frame games at 750 ms per frame and then hides them), `play.py` builds a standalone browser version (`play.html`) with the same 0 to 100% confidence slider.

---

## The good news: AI actually knows when it cannot see

In **Humanity's Last Exam**, raw accuracy is only half the score. Models are also judged on **RMS Calibration Error** (whether a model that says "80% confident" is actually right 80% of the time):

$$\text{RMS-CE} = 100 \times \sqrt{\sum_{b=1}^{B} \frac{|B_b|}{N}\left(\bar{y}_b - \bar{c}_b\right)^2}.$$

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig2_calibration_reliability.png" alt="Left: HLE reliability diagram for Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on BrainGamesBench-Hard. Right: mean stated confidence on correct versus wrong answers." loading="lazy">
  <figcaption><strong>Models know when they are blind.</strong> Left: HLE reliability curves track the diagonal closely (RMS-CE 8.0 to 9.5%). Right: all three models drop stated confidence by roughly 50 to 55 percentage points when they miss a visual puzzle.</figcaption>
</figure>

On hard text exams like HLE, frontier models are famously overconfident. Here, **Claude 5.5 models showed strong visual metacognition**: Opus averaged **87.9% confidence when right** and **33.0% when wrong** (**8.0% RMS-CE**, Brier 0.052). Sonnet hit **8.7% RMS-CE** (88.9% right vs. 34.5% wrong), and Haiku hit **9.5% RMS-CE** (85.8% vs. 36.4%). On unreadable stretched codes and subtle color swatches, all three dropped all the way to **1 to 8% confidence**. The only remaining overconfident mistakes happened when an illusion or hybrid image produced a *crisp* false percept (72% on Shepard tables, 72 to 90% on hybrid letters).

---

## Catching our own shortcuts

Testing live models on `data_hard/` caught a revealing flaw in three of the four new visual generators I wrote for `hard_suite.py`:

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig4_shortcut_check.png" alt="Left: 6-category accuracy on the 80-game core suite. Right: comparison of three new hard generators with unintended shortcuts against their shortcut-free base L4-5 counterparts." loading="lazy">
  <figcaption><strong>How tiny design choices accidentally break vision benchmarks.</strong> Real English words let language priors rescue 14x stretched text (100% vs. 0% on random strings), and a single open outer maze gap let models scan the border instead of tracing corridors (97% vs. 33%).</figcaption>
</figure>

1. **Language-prior rescue (`100%` vs. `0%`):** `hard_stretched_text` stretched real English words (`PHOTON`, `BEACON`). Once a model reads two letters and the length, language priors fill in the rest. Random alphanumeric strings (`TALJ6RDR`) drop accuracy straight to 0%.
2. **Outer-border shortcut (`97%` vs. `33%`):** `hard_maze_entry` left only *one* gap open on the outer wall, so a model could spot the exit without tracing from the star. Opening all outer exits forces actual corridor tracing and drops mean accuracy to 33%.
3. **Salience shortcut (`100%` vs. `50%`):** Large, high-contrast targets on a clean 12×12 grid stayed easy compared with crowded low-level visual search.

---

## What comes next

Three concrete next steps sit open:

1. **Cross-provider showdown:** Run **Gemini** (`gemini-2.5-pro`, `gemini-2.5-flash`) and GPT / open VLMs on `data_hard` (`run.py --provider gemini --hle-format` or `inspect eval inspect_task.py@braingamesbench_hard`) to test whether the inverted profile and 8 to 9% calibration hold across model families.
2. **Direct human calibration curve:** Collect human sessions via `play.html` (24-item quick stratified mode and ecological timed mode) to plot humans and AI on the exact same reliability diagram.
3. **Beyond vision into story annotation and sycophancy:** Outside perception, a strong candidate where humans still beat agents is **ranking the most important sentences of a story under social pushback**. Grounding importance in **Trabasso and Sperry (1985)** causal plot centrality (plain load-bearing plot pivots versus flashy "purple-prose" dead-end decoys) lets us measure whether models cave when a user insistently pushes an unimportant detail (Sharma et al., 2024), paired with valid-correction controls so blind stubbornness cannot game the score.

## Selected primary references

- **Adelson, E. H. (1993).** Perceptual organization and the judgment of brightness. *Science*, 262(5142), 2042 to 2044.
- **Barlow, H. B., and Reeves, B. C. (1979).** The versatility and absolute efficiency of detecting mirror symmetry in random dot displays. *Vision Research*, 19(7), 783 to 793.
- **Casscells, W., Schoenberger, A., and Graboys, T. B. (1978).** Interpretation by physicians of clinical laboratory results. *New England Journal of Medicine*, 299(18), 999 to 1001.
- **Crowe, D. A., Averbeck, B. B., Chafee, M. V., Anderson, J. H., and Georgopoulos, A. P. (2000).** Mental maze solving. *Journal of Cognitive Neuroscience*, 12(5), 813 to 827.
- **Frederick, S. (2005).** Cognitive reflection and decision making. *Journal of Economic Perspectives*, 19(4), 25 to 42.
- **Gilovich, T., Vallone, R., and Tversky, A. (1985).** The hot hand in basketball: On the misperception of random sequences. *Cognitive Psychology*, 17(3), 295 to 314.
- **Granberg, D., and Brown, T. A. (1995).** The Monty Hall dilemma. *Personality and Social Psychology Bulletin*, 21(7), 711 to 723.
- **Guan, T., et al. (2024).** HallusionBench. *CVPR 2024*.
- **Liu, J., Li, J., Feng, L., Li, L., Tian, J., and Lee, K. (2014).** Seeing Jesus in toast: Neural and behavioral correlates of face pareidolia. *Cortex*, 53, 60 to 77.
- **Lung, C. T., and Dominowski, R. L. (1985).** Effects of strategy instructions and practice on nine-dot problem solving. *JEP: LMC*, 11(4), 804 to 811.
- **Oliva, A., Torralba, A., and Schyns, P. G. (2006).** Hybrid images. *ACM TOG (SIGGRAPH 2006)*, 25(3), 527 to 530.
- **Phan, L., et al. (2025).** Humanity's Last Exam. Center for AI Safety and Scale AI (*arXiv:2501.14249*).
- **Rahmanzadehgervi, P., et al. (2024).** Vision language models are blind. *ACCV 2024*.
- **Shahgir, H. S., et al. (2024).** IllusionVQA. *COLM 2024*.
- **Sharma, M., et al. (2024).** Towards understanding sycophancy in language models. *ICLR 2024*.
- **Simons, D. J., and Chabris, C. F. (1999).** Gorillas in our midst. *Perception*, 28(9), 1059 to 1074.
- **Trabasso, T., and Sperry, L. L. (1985).** Causal relatedness and importance of story events. *Journal of Memory and Language*, 24(5), 595 to 611.
- **Wagemans, J. (1995).** Detection of visual symmetries. *Spatial Vision*, 9(1), 9 to 32.
- **Wason, P. C. (1968).** Reasoning about a rule. *Quarterly Journal of Experimental Psychology*, 20(3), 273 to 281.
- **Witkin, H. A., Oltman, P. K., Raskin, E., and Karp, S. A. (1971).** *A Manual for the Embedded Figures Tests*. Consulting Psychologists Press.
