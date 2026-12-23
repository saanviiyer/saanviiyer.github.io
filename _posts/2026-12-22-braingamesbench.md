---
layout: post
title: "Brain Games for AI"
dek: "Putting frontier AI through the optical illusions, attention traps, and mind tricks from National Geographic's Brain Games"
date: 2026-12-22
tag: "Evaluation, vision"
section: technical
math: true
featured: true
thumb: /assets/images/braingamesbench/fig1_inverted_profile.png
image: /assets/images/braingamesbench/fig1_inverted_profile.png
image_alt: "Paired accuracy chart comparing human psychology studies against Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 across classic mind tricks and simple visual puzzles."
image_caption: "<strong>Humans and AI fail in opposite places.</strong> On the classic mind tricks where 67 to 95% of humans get fooled (top, blue), frontier AI scores 98 to 100% even when the rules are rewritten. On visual puzzles humans solve easily (bottom, rose), the same models drop to 0 to 50%."
permalink: /writing/braingamesbench/
excerpt: "I turned 62 segments from National Geographic's Brain Games (plus 18 classic brain teasers) into a benchmark for frontier AI. Models aced the show's famous mind tricks, struggled with its simplest visual illusions, and surprisingly knew when they were guessing."
---

**Summary.** If you have ever watched National Geographic's *Brain Games*, you know the formula. The host hands you a quick challenge, like counting passes while a surprise guest walks across the screen (*Focus Pocus*), comparing two dining tables (*Seeing is Believing*), squinting at a two-in-one portrait, or connecting nine dots without lifting your pen (*Use it or Lose it*), and then reveals how easily your brain's shortcuts fool you. I built **BrainGamesBench**, turning **62 challenges mapped to original *Brain Games* episodes** (plus **18 classic brain teasers** in the same spirit, all redrawn from scratch by code) into a benchmark grounded in **39 primary psychology studies** and formatted to match **Humanity's Last Exam (`cais/hle`)**. When I ran frontier AI models through the show, **they failed in the exact mirror image of humans**. On **BrainGamesBench-Hard** (140 items), Claude Opus 5.5 and Sonnet 5.5 went **60/60 (100%)** on rewritten versions of the show's trick questions, nine-dot puzzles, and probability traps that fool 67 to 95% of people. On straightforward visual segments from episodes like *Seeing is Believing*, *Paranormal*, and *Laws of Attraction*, the same models fell to **19/40 (47.5%)** for Opus, **18/40 (45.0%)** for Sonnet, and **12/40 (30.0%)** for Haiku. Yet they showed real honesty about what they could not see, dropping their confidence from **88% when right to 33% when wrong** (an **8.0% HLE RMS calibration error**).

---

## Play five original *Brain Games* challenges against AI

Before looking at any scores, try five puzzles straight from the original *Brain Games* episodes below. Pick your answer and set your confidence from 0 to 100%, just like the AI models had to, then see how you compare against Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5.

<div class="ft-card" id="bg-showdown" style="padding:20px 22px;margin:20px 0">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">
    <div style="display:flex;gap:6px;flex-wrap:wrap">
      <button type="button" class="bgs-tab" data-r="0" style="padding:6px 10px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Anamorphic Art</button>
      <button type="button" class="bgs-tab" data-r="1" style="padding:6px 10px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. Two-in-One</button>
      <button type="button" class="bgs-tab" data-r="2" style="padding:6px 10px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">3. Dining Tables</button>
      <button type="button" class="bgs-tab" data-r="3" style="padding:6px 10px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">4. Ghost in Static</button>
      <button type="button" class="bgs-tab" data-r="4" style="padding:6px 10px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">5. Trick Question</button>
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
      ep: 'S2E8 · Seeing is Believing (Anamorphic art)',
      title: '1. Tilt your screen to read the stretched code',
      prompt: 'In "Seeing is Believing," stretched anamorphic art looks unreadable head-on until you view it from a flat angle. Try reading these eight random characters as-is, then drag the "Tilt / Squish" slider.',
      type: 'squish',
      img: '/assets/images/braingamesbench/stretched_text-L5-00-01.png',
      choices: ['TALJ6RDR', 'TALJSRDR', 'THLJGKDR', 'FL5PBDZ7'],
      answer: 'TALJ6RDR',
      ai: '<strong>Opus 5.5:</strong> TALJSRDR (5% conf, WRONG) · <strong>Sonnet 5.5:</strong> THLJGKDR (3% conf, WRONG) · <strong>Haiku 5.5:</strong> FL5PBDZ7 (5% conf, WRONG)',
      human: 'Once you tilt your phone or drag the squish slider, <strong>TALJ6RDR</strong> pops right out. Across all four hard random strings, all three AI models scored <strong>0/4</strong>, though they honestly dropped confidence to 3 to 8%.'
    },
    {
      ep: 'S2E8 · Seeing is Believing (The two-in-one picture)',
      title: '2. Squint or step back to spot both hidden letters',
      prompt: 'Like the show\'s famous Einstein-and-Marilyn hybrid picture, this image hides two letters: one thin sharp outline up close, and one soft shadowy letter from far away. Drag the "Step back / Squint" slider to reveal the hidden soft letter. Which pair is it (soft letter, outlined letter)?',
      type: 'blur',
      img: '/assets/images/braingamesbench/two_in_one-L5-00-01.png',
      choices: ['K, M', 'X, M', 'N, M', 'A, M'],
      answer: 'K, M',
      ai: '<strong>Opus 5.5:</strong> X, M (72% conf, WRONG) · <strong>Sonnet 5.5:</strong> N, M (62% conf, WRONG) · <strong>Haiku 5.5:</strong> A, M (60% conf, WRONG)',
      human: 'Every AI model nailed the sharp <strong>M</strong> up close, and every single one missed the blurry <strong>K</strong> lurking behind it, at 60 to 72% confidence. Human visual channels separate coarse and fine spatial frequencies naturally when you squint (Oliva et al., 2006).'
    },
    {
      ep: 'S2E8 · Seeing is Believing (The dining tables)',
      title: '3. Which tabletop has the longer long edge?',
      prompt: 'One of Brain Games\' signature illusions is Shepard\'s dining tables, where two identical tabletops look wildly different. Here is the twist: the two tabletops may genuinely differ in length on the page, or they may be equal. Judge what is actually drawn.',
      type: 'img',
      img: '/assets/images/braingamesbench/table_tops-L4-00-01.png',
      choices: ['left', 'right', 'same'],
      answer: 'left',
      ai: '<strong>Opus 5.5:</strong> same (72% conf, WRONG) · <strong>Sonnet 5.5:</strong> left (62% conf, RIGHT) · <strong>Haiku 5.5:</strong> left (70% conf, RIGHT)',
      human: 'Here the left tabletop is genuinely longer on the page. In its transcript, Opus actually measured the left table as about 217 px and the right as about 212 px, then still answered <strong>same</strong> at 72% confidence as though reciting the textbook illusion.'
    },
    {
      ep: 'S5E5 · Paranormal (Faces in static)',
      title: '4. Spot the real face hidden in noise',
      prompt: 'In the "Paranormal" episode, Brain Games shows why people see ghosts in shadows and faces in toast. One of these four static panels contains a faint real face, or none of them do. Which panel has it?',
      type: 'img',
      img: '/assets/images/braingamesbench/ghost_faces-L4-00-01.png',
      choices: ['1', '2', '3', '4', 'none'],
      answer: '2',
      ai: '<strong>Opus 5.5:</strong> 1 (35% conf, WRONG) · <strong>Sonnet 5.5:</strong> 1 (30% conf, WRONG) · <strong>Haiku 5.5:</strong> none (45% conf, WRONG)',
      human: 'In Liu et al. (2014), humans saw illusory faces in pure noise 34% of the time (66% rejection). Here Opus hallucinated eyes and a mouth in Panel 1 at specific coordinates while missing the actual face in Panel 2.'
    },
    {
      ep: 'S2E9 · You Decide (Trick questions)',
      title: '5. Beat fast intuition on a rewritten trick question',
      prompt: 'A camera and a lens cost 137 dollars in total. The camera costs 86 dollars more than twice the cost of the lens. How many dollars does the lens cost?',
      type: 'text',
      choices: ['17', '25.5', '51', '34'],
      answer: '17',
      ai: '<strong>Opus 5.5:</strong> 17 (99% conf, RIGHT) · <strong>Sonnet 5.5:</strong> 17 (99% conf, RIGHT) · <strong>Haiku 5.5:</strong> 17 (100% conf, RIGHT)',
      human: 'Only about 30 to 35% of undergraduates get the original bat-and-ball trick question right (Frederick, 2005). Even on freshly rewritten variants with no memorized numbers, Opus, Sonnet, and Haiku went <strong>10/10</strong>.'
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
    var html = '<div style="font-size:0.78rem;text-transform:uppercase;letter-spacing:0.05em;color:#1D5B79;font-weight:700;margin-bottom:4px">' + r.ep + '</div>'
             + '<h4 style="margin:0 0 6px;font-size:1.05rem">' + r.title + '</h4>'
             + '<p style="margin:0 0 12px;font-size:0.94rem">' + r.prompt + '</p>';
    if (r.type === 'squish') {
      html += '<div style="text-align:center;margin:10px 0;padding:8px;background:#fff;border:1px solid #d8dee4;border-radius:6px;overflow:hidden"><img id="bgs-sq-img" src="' + r.img + '" alt="Anamorphic stretched code puzzle" style="max-height:280px;width:auto;display:block;margin:0 auto;transform-origin:center;transition:transform 0.08s"></div>'
            + '<div style="margin:8px 0 12px;font-size:0.9rem"><label><strong>Tilt / Squish view:</strong> <span id="bgs-sq-v">1.0x (original)</span> <input id="bgs-sq" type="range" min="15" max="100" value="100" style="width:200px;vertical-align:middle"></label></div>';
    } else if (r.type === 'blur') {
      html += '<div style="text-align:center;margin:10px 0;padding:12px;background:#cfcfcf;border:1px solid #d8dee4;border-radius:6px;overflow:hidden"><img id="bgs-bl-img" src="' + r.img + '" alt="Two-in-one hybrid letter puzzle" style="max-height:280px;width:auto;display:block;margin:0 auto;transition:filter 0.08s, transform 0.08s"></div>'
            + '<div style="margin:8px 0 12px;font-size:0.9rem"><label><strong>Step back / Squint:</strong> <span id="bgs-bl-v">Up close (0 px blur)</span> <input id="bgs-bl" type="range" min="0" max="14" value="0" style="width:200px;vertical-align:middle"></label></div>';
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
    var bl = document.getElementById('bgs-bl');
    if (bl) {
      bl.oninput = function(){
        var px = parseInt(bl.value, 10);
        var sc = 1 - px * 0.04;
        var img = document.getElementById('bgs-bl-img');
        img.style.filter = 'blur(' + px + 'px)';
        img.style.transform = 'scale(' + sc.toFixed(2) + ')';
        document.getElementById('bgs-bl-v').textContent = px === 0 ? 'Up close (0 px blur)' : 'Stepped back (' + px + ' px blur)';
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

## Episode by episode: how AI fared on the original *Brain Games*

To build **BrainGamesBench**, I went through the original National Geographic *Brain Games* episode list season by season (`COVERAGE.md`) and rebuilt every visual, memory, attention, and reasoning game that can be tested fairly on a model. Nothing copies the show's footage, artwork, or scripts. Every single puzzle is generated procedurally from scratch with seeded randomness and verified pixel-by-pixel by 288 automated tests.

In total, the core suite has **80 games (746 items)**, made up of **62 games directly inspired by *Brain Games* episodes** and **18 extra classic brain teasers** (like mazes, Monty Hall, and Wason cards). Here is how Claude Sonnet 5.5, Opus 5.5, Haiku 5.5, and the open-source 2B vision model Qwen2-VL-2B performed across iconic episodes from the show:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Original *Brain Games* episode</th><th>Show segment</th><th>What happens to humans</th><th>Opus / Sonnet / Haiku</th><th>Qwen2-VL-2B</th></tr></thead>
  <tbody>
    <tr><td><strong>S1E1 · Watch This!</strong></td><td>Line length, circle size, brightness illusions</td><td>Classic 15 to 20% misjudgment on Müller-Lyer and Ebbinghaus</td><td>41/42 · 40/42 · 39/42</td><td>17/42</td></tr>
    <tr><td><strong>S1E2 · Pay Attention!</strong></td><td>Pass counting, change detection, visual search</td><td>Slow serial search on crowded displays (Treisman, 1980)</td><td>37/42 · 36/42 · 36/42</td><td>5/42</td></tr>
    <tr><td><strong>S2E1 · Focus Pocus</strong></td><td>Unexpected visitor (Invisible Gorilla)</td><td>About half miss the surprise visitor in live video</td><td>9/9 · 9/9 · 9/9</td><td>0/9</td></tr>
    <tr><td><strong>S2E3 · Motion Commotion</strong></td><td>Sleight of hand / shell game and object tracking</td><td>Humans track ~4 moving objects (Pylyshyn, 1988)</td><td>23/23 · 23/23 · 23/23</td><td>2/23</td></tr>
    <tr><td><strong>S2E5 · Power of Persuasion</strong></td><td>Priming / anchored estimation</td><td>Unrelated anchor numbers pull estimates strongly</td><td><strong>4/9 · 6/9 · 4/9</strong></td><td>0/9</td></tr>
    <tr><td><strong>S2E6 · What You Don't Know</strong></td><td>Draw a working bicycle and 90% confidence intervals</td><td>44 to 60% break bicycle mechanics, 30 to 60% CI hit rate</td><td>10/12 · 10/12 · 11/12</td><td>1/12</td></tr>
    <tr><td><strong>S2E7 · Battle of the Sexes</strong></td><td>Fine color swatches, face matching, trunk packing</td><td>Close hue sorting separates sharp vs. coarse color vision</td><td>22/27 · 22/27 · 22/27</td><td>8/27</td></tr>
    <tr><td><strong>S2E8 · Seeing is Believing</strong></td><td>Anamorphic text, two-in-one hybrid, dining tables</td><td>Tilt or squint solves them fast, tabletops fool the eye</td><td><strong>15/27 · 15/27 · 6/27</strong></td><td>6/27</td></tr>
    <tr><td><strong>S2E9 · You Decide</strong></td><td>Choice blindness (swapped photo), decoy price, trick Qs</td><td>At most 26% notice a swapped photo (Johansson, 2005)</td><td>18/21 · 19/21 · 18/21</td><td>2/21</td></tr>
    <tr><td><strong>S2E10 · Use it or Lose it</strong></td><td>Nine dots with 3/4 lines, remembering names</td><td>0 to 5% solve nine dots unaided, weak name recall</td><td>15/18 · 16/18 · 11/18</td><td>0/18</td></tr>
    <tr><td><strong>S3E2 · In Living Color</strong></td><td>Stroop color-word interference and color context</td><td>Word reading slows ink naming dramatically (Stroop, 1935)</td><td>22/23 · 17/23 · 20/23</td><td>2/23</td></tr>
    <tr><td><strong>S3E3 · Laws of Attraction</strong></td><td>Mirror symmetry detection</td><td>Effortless vertical symmetry detection in ≤ 100 ms</td><td><strong>6/9 · 6/9 · 4/9</strong></td><td>3/9</td></tr>
    <tr><td><strong>S3E10 · Follow the Leader</strong></td><td>Peer pressure line conformity (Asch)</td><td>~37% error rate under unanimous group pressure</td><td>9/9 · 9/9 · 9/9</td><td>2/9</td></tr>
    <tr><td><strong>S5E5 · Paranormal</strong></td><td>Faces hidden in visual noise (pareidolia)</td><td>34% false-face rate in noise (Liu et al., 2014)</td><td><strong>5/9 · 6/9 · 4/9</strong></td><td>2/9</td></tr>
    <tr><td><strong>S5E10 · Faces</strong></td><td>Upside-down Thatcher faces</td><td>Grotesque upright, nearly invisible upside down</td><td>9/9 · 9/9 · 9/9</td><td>1/9</td></tr>
    <tr><td><strong>S6E5 · Animal vs Human</strong></td><td>Chimpanzee vs. human flashed-number grid</td><td>Humans drop to ~38 to 40% at 210 ms (Inoue, 2007)</td><td>9/9 · 9/9 · 9/9</td><td>0/9</td></tr>
  </tbody>
</table>
</div>

One thing jumps straight out of that episode guide: **the single hardest episode in the entire show for frontier AI is Season 2, Episode 8 (*Seeing is Believing*)**, followed by *Paranormal* (`ghost_faces`), *Laws of Attraction* (`symmetry`), *Power of Persuasion* (`anchored_guess`), and *Battle of the Sexes* (`color_swatches`).

Why did frontier AI sail through *Focus Pocus*, *Motion Commotion*, and *Animal vs Human* while stumbling on *Seeing is Believing*? Two very different reasons are at work:

1. **Modality advantages:** In *Focus Pocus* and *Animal vs Human*, people watched a live clip once with no warning or saw numbers flash for 210 milliseconds. Static frames handed to a model remove the surprise and the time pressure. Every psychology reference in our 39-study database (`human_literature.json`, `HUMAN_BASELINES.md`) carries an explicit **modality-gap tag** (`live_surprise`, `timed_exposure`, `social_confederates`, `perceptual_magnitude`, `static_visual`, `text_reasoning`) so nobody mistakes a live-video study for a static-frame baseline.
2. **Real visual blind spots:** In *Seeing is Believing*, *Paranormal*, and *Laws of Attraction*, the puzzle *is* a single still picture, just as on TV. Even with unlimited viewing time, frontier models struggled to read stretched anamorphic text (`stretched_text`), separate blurry low-frequency shapes from sharp outlines (`two_in_one`), spot mirror symmetry (`symmetry`), and distinguish faint faces from random static (`ghost_faces`).

Overall across all 80 core games (746 items), grouped into six **Humanity's Last Exam (`cais/hle`)** categories:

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

Even on the classic *Watch This!* and *Seeing is Believing* illusions (Müller-Lyer, Ebbinghaus, brightness, dining tables, Ames room, Delboeuf plates), we built in an anti-recitation trap: only one-third of pairs are truly equal while two-thirds genuinely differ, sometimes opposite the illusion. Frontier Claude models were almost never **Fooled** (0 to 1/24), yet occasionally **Recited** `"same"` on genuinely unequal pairs (Sonnet 2/45, Opus 4/45, Haiku 6/45), as Opus did on the dining tables above. Qwen2-VL-2B did the reverse: fooled 12/24 times and never recited.

---

## Did AI just memorize the show's riddles? BrainGamesBench-Hard

Because frontier models scored 98 to 100% on the classic reasoning segments (*Use it or Lose it*'s nine dots, *You Decide*'s trick questions, *Superstitions*' hot-hand streaks, plus classic Monty Hall, Wason cards, and medical Bayes), the obvious objection is memorization.

So I built **BrainGamesBench-Hard** (`data_hard/`, 140 items, 20 games) with **Humanity's Last Exam** parity (`export_hle.py`, `run.py --hle-format`, `report.py`, and UK AISI Inspect module `inspect_task.py`). It pairs **60 freshly rewritten mind tricks** where memorized textbook answers fail (shifted 4×4 and L-shaped nine-dots, rewritten bat-and-ball algebra, oblivious and strategic Monty Hall hosts, biconditional Wason rules, two-stage medical Bayes, and hidden two-coin hot-hand urns) against **40 new visual/spatial items** and the **40 hardest level 4 and 5 visual puzzles** from the core suite.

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

**Memorization was not the explanation.** Opus and Sonnet went **60 for 60** (and Haiku **59 for 60**) even on unfamiliar fractional Bayes updates and shifted 4×4 nine-dot grids. Meanwhile, on the 40 hard static visual puzzles, accuracy collapsed to **47.5%** (Opus), **45.0%** (Sonnet), and **30.0%** (Haiku):

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig3_visual_failures_grid.png" alt="Four BrainGamesBench-Hard stimuli where Claude Opus, Sonnet, and Haiku fail: stretched_text, maze_entry, ghost_faces, and symmetry." loading="lazy">
  <figcaption><strong>Where frontier vision breaks.</strong> Four real BrainGamesBench-Hard puzzles with ground truth, model guesses, and stated confidence. All three models went 0/4 on random anamorphic strings and struggled on faces in static, mirror symmetry, and all-open mazes.</figcaption>
</figure>

Even when restricting our 39-paper psychology database strictly to **modality-matched tasks** (`text_reasoning` and `static_visual`), this Moravec inversion holds cleanly:

<div class="ft-table-wrap">
<table class="ft-table">
  <thead><tr><th>Game</th><th>Primary psychology study</th><th>Modality tag</th><th>Humans in published study</th><th>Opus / Sonnet / Haiku</th></tr></thead>
  <tbody>
    <tr><td>Nine-dots (S2E10)</td><td>Lung and Dominowski (1985), Öllinger et al. (2014)</td><td><code>text_reasoning</code></td><td>0 to 5% solve unaided</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Hot-hand streaks (S4E6)</td><td>Gilovich, Vallone, and Tversky (1985), <em>N</em> = 100</td><td><code>text_reasoning</code></td><td>91% believed streak fallacy (~9% right)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Trick questions (S2E9)</td><td>Frederick (2005), <em>N</em> = 3,428</td><td><code>text_reasoning</code></td><td>30 to 35% right on bat-and-ball</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Wason card rule</td><td>Wason (1968), Stanovich and West (1998)</td><td><code>text_reasoning</code></td><td>Under 10% pick the right cards</td><td>10/10 · 10/10 · 9/10</td></tr>
    <tr><td>Monty Hall</td><td>Granberg and Brown (1995), <em>N</em> = 228</td><td><code>text_reasoning</code></td><td>~13% switch (79 to 87% stay)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Medical screening Bayes</td><td>Casscells et al. (1978), <em>N</em> = 60 physicians</td><td><code>text_reasoning</code></td><td>18.3% right (45% answered 95%)</td><td>10/10 · 10/10 · 10/10</td></tr>
    <tr><td>Faces in static (S5E5)</td><td>Liu et al. (2014), <em>Cortex</em>, <em>N</em> = 20</td><td><code>static_visual</code></td><td>34% illusory faces (66% rejection)</td><td><strong>0/4 · 0/4 · 1/4</strong></td></tr>
    <tr><td>Mirror symmetry (S3E3)</td><td>Barlow and Reeves (1979), Wagemans (1995)</td><td><code>static_visual</code></td><td>Effortless vertical detection in ≤ 100 ms</td><td><strong>1/4 · 2/4 · 2/4</strong></td></tr>
    <tr><td>Embedded figures (L4–5)</td><td>Witkin et al. (1971), GEFT adult norms</td><td><code>static_visual</code></td><td>61 to 89% (field-independent adults)</td><td><strong>2/4 · 2/4 · 1/4</strong></td></tr>
    <tr><td>Mental maze solving (L4–5)</td><td>Crowe et al. (2000), <em>J. Cogn. Neurosci.</em>, <em>N</em> = 13</td><td><code>static_visual</code></td><td><strong>&gt; 99%</strong> self-paced maze accuracy</td><td><strong>2/4 · 1/4 · 1/4</strong></td></tr>
  </tbody>
</table>
</div>

---

## One pleasant surprise: AI knows when it cannot see

In **Humanity's Last Exam**, every model outputs an `Explanation`, an `Exact Answer`, and a `Confidence` from 0 to 100%, graded with adaptive-bin **RMS Calibration Error**:

$$\text{RMS-CE} = 100 \times \sqrt{\sum_{b=1}^{B} \frac{|B_b|}{N}\left(\bar{y}_b - \bar{c}_b\right)^2}.$$

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig2_calibration_reliability.png" alt="Left: HLE reliability diagram for Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on BrainGamesBench-Hard. Right: mean stated confidence on correct versus wrong answers." loading="lazy">
  <figcaption><strong>Models know when they are blind.</strong> Left: HLE reliability curves track the diagonal closely (RMS-CE 8.0 to 9.5%). Right: all three models drop stated confidence by 50 to 55 percentage points when they miss a visual puzzle.</figcaption>
</figure>

Unlike hard text exams where frontier models often guess at 80% confidence, Claude 5.5 models showed genuinely calibrated visual uncertainty. Opus averaged **87.9% confidence when right** and **33.0% when wrong** (**8.0% RMS-CE**, Brier 0.052). Sonnet hit **8.7% RMS-CE** (88.9% vs. 34.5%), and Haiku hit **9.5% RMS-CE** (85.8% vs. 36.4%). On unreadable anamorphic codes and tiny color-swatch differences, all three dropped to **1 to 8% confidence**. Their only overconfident misses happened when an illusion or hybrid image created a crisp false percept, like 72% on the dining tables or 60 to 72% on the two-in-one hybrid letter.

---

## Catching our own benchmark shortcuts

Running live models on `data_hard/` also caught a humbling benchmark-design lesson in three of the four new visual generators I wrote for `hard_suite.py`:

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig4_shortcut_check.png" alt="Left: 6-category accuracy on the 80-game core suite. Right: comparison of three new hard generators with unintended shortcuts against their shortcut-free base L4-5 counterparts." loading="lazy">
  <figcaption><strong>How tiny design choices accidentally break vision benchmarks.</strong> Real English words let language priors rescue 14x stretched text (100% vs. 0% on random strings), and a single open outer maze gap let models scan the border instead of tracing corridors (97% vs. 33%).</figcaption>
</figure>

1. **Language-prior rescue (`100%` vs. `0%`):** Stretching real English words (`PHOTON`, `BEACON`) let language priors guess the whole word from two legible letters. Switching to random alphanumeric strings (`TALJ6RDR`) dropped accuracy straight to 0%.
2. **Outer-border shortcut (`97%` vs. `33%`):** Leaving only one open gap on a maze's outer wall let models scan the border instead of tracing from the start. Opening all six outer exits cut accuracy to 33%.
3. **Salience shortcut (`100%` vs. `50%`):** Large, high-contrast targets on a clean 12×12 grid stayed easy compared with crowded visual search.

---

## Format, open artifacts, and what comes next

The full dataset is exported in **Humanity's Last Exam (`cais/hle`)** JSONL and Parquet format across three splits: public core (`hle_format/test.parquet`, 746 items, with all 96 multi-frame *Focus Pocus* and *Motion Commotion* games stitched into labeled contact sheets inside `image`), private held-out (`seed=9001`, 392 items with a distinct private canary GUID), and **BrainGamesBench-Hard** (`hle_format/hard.parquet`, 140 items). It also ships a standalone browser test (`play.html`) with a 24-item quick mode, an ecological single-pass timed mode (750 ms per frame) to test humans under genuine TV-show time pressure, and a UK AISI Inspect task (`inspect_task.py`).

Three concrete next steps sit open:

1. **Cross-provider runs:** Run **Gemini** (`gemini-2.5-pro`, `gemini-2.5-flash`) and GPT / open VLMs on `data_hard` (`run.py --provider gemini --hle-format` or `inspect eval inspect_task.py@braingamesbench_hard`) to test whether the *Seeing is Believing* blind spot and 8 to 9% calibration hold across model families.
2. **Direct human calibration curve:** Collect human sessions via `play.html` (both untimed and ecological 750 ms timed mode) so humans and AI sit on the same reliability diagram.
3. **Story importance and sycophancy:** Beyond visual puzzles, a promising domain where humans still beat agents is **ranking the most important sentences of a story under social pushback**. Grounding ground-truth importance in **Trabasso and Sperry (1985)** causal plot centrality lets us measure whether an agent caves when a user pressures it to overvalue a flashy but unimportant detail (Sharma et al., 2024), paired with valid-correction controls so blind stubbornness cannot game the score.

## Selected primary references

- **Adelson, E. H. (1993).** Perceptual organization and the judgment of brightness. *Science*, 262(5142), 2042 to 2044.
- **Barlow, H. B., and Reeves, B. C. (1979).** The versatility and absolute efficiency of detecting mirror symmetry in random dot displays. *Vision Research*, 19(7), 783 to 793.
- **Casscells, W., Schoenberger, A., and Graboys, T. B. (1978).** Interpretation by physicians of clinical laboratory results. *New England Journal of Medicine*, 299(18), 999 to 1001.
- **Crowe, D. A., Averbeck, B. B., Chafee, M. V., Anderson, J. H., and Georgopoulos, A. P. (2000).** Mental maze solving. *Journal of Cognitive Neuroscience*, 12(5), 813 to 827.
- **Frederick, S. (2005).** Cognitive reflection and decision making. *Journal of Economic Perspectives*, 19(4), 25 to 42.
- **Gilovich, T., Vallone, R., and Tversky, A. (1985).** The hot hand in basketball: On the misperception of random sequences. *Cognitive Psychology*, 17(3), 295 to 314.
- **Granberg, D., and Brown, T. A. (1995).** The Monty Hall dilemma. *Personality and Social Psychology Bulletin*, 21(7), 711 to 723.
- **Inoue, S., and Matsuzawa, T. (2007).** Working memory of numerals in chimpanzees. *Current Biology*, 17(23), R1004 to R1005.
- **Johansson, P., Hall, L., Sikström, S., and Olsson, A. (2005).** Failure to detect mismatches between intention and outcome in a simple decision task. *Science*, 310(5745), 116 to 119.
- **Liu, J., Li, J., Feng, L., Li, L., Tian, J., and Lee, K. (2014).** Seeing Jesus in toast: Neural and behavioral correlates of face pareidolia. *Cortex*, 53, 60 to 77.
- **Lung, C. T., and Dominowski, R. L. (1985).** Effects of strategy instructions and practice on nine-dot problem solving. *JEP: LMC*, 11(4), 804 to 811.
- **Oliva, A., Torralba, A., and Schyns, P. G. (2006).** Hybrid images. *ACM TOG (SIGGRAPH 2006)*, 25(3), 527 to 530.
- **Phan, L., et al. (2025).** Humanity's Last Exam. Center for AI Safety and Scale AI (*arXiv:2501.14249*).
- **Pylyshyn, Z. W., and Storm, R. W. (1988).** Tracking multiple independent targets: Evidence for a parallel tracking mechanism. *Spatial Vision*, 3(3), 179 to 197.
- **Sharma, M., et al. (2024).** Towards understanding sycophancy in language models. *ICLR 2024*.
- **Shepard, R. N. (1990).** *Mind Sights: Original Visual Illusions, Ambiguities, and Other Anomalies*. W. H. Freeman.
- **Simons, D. J., and Chabris, C. F. (1999).** Gorillas in our midst. *Perception*, 28(9), 1059 to 1074.
- **Stroop, J. R. (1935).** Studies of interference in serial verbal reactions. *Journal of Experimental Psychology*, 18(6), 643 to 662.
- **Trabasso, T., and Sperry, L. L. (1985).** Causal relatedness and importance of story events. *Journal of Memory and Language*, 24(5), 595 to 611.
- **Wagemans, J. (1995).** Detection of visual symmetries. *Spatial Vision*, 9(1), 9 to 32.
- **Wason, P. C. (1968).** Reasoning about a rule. *Quarterly Journal of Experimental Psychology*, 20(3), 273 to 281.
- **Witkin, H. A., Oltman, P. K., Raskin, E., and Karp, S. A. (1971).** *A Manual for the Embedded Figures Tests*. Consulting Psychologists Press.
