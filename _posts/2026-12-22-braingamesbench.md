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
image_caption: "<strong>Humans and AI fail in opposite places.</strong> On classic mind tricks where 67 to 95% of humans get fooled (top, blue), frontier AI scores 98 to 100% even when the rules are rewritten. On static visual puzzles humans solve easily (bottom, rose), the same models drop to 0 to 50%."
permalink: /writing/braingamesbench/
excerpt: "I rebuilt 62 challenges from National Geographic's Brain Games (plus 18 classic teasers) as a benchmark for frontier AI. Models aced every rewritten mind trick, failed the show's simplest visual illusions, and surprisingly knew when they were blind."
---

<style>
.bg-kpi{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:22px 0 26px}
.bg-kpi-box{padding:14px 16px;border:1px solid rgba(140,149,159,0.28);border-radius:8px;background:rgba(29,91,121,0.035)}
.bg-kpi-num{font-size:1.45rem;font-weight:700;letter-spacing:-0.02em;color:#1D5B79;line-height:1.15}
.bg-kpi-lbl{font-size:0.84rem;opacity:0.82;margin-top:4px;line-height:1.4}
.bg-spec{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:18px;align-items:center;padding:18px;margin:16px 0;border:1px solid rgba(140,149,159,0.28);border-radius:10px;background:rgba(140,149,159,0.03)}
.bg-spec-img{text-align:center;background:#fff;border:1px solid rgba(140,149,159,0.25);border-radius:6px;padding:8px}
.bg-spec-img img{max-height:220px;max-width:100%;display:block;margin:0 auto}
.bg-spec-ep{font-size:0.74rem;text-transform:uppercase;letter-spacing:0.06em;font-weight:700;color:#1D5B79;margin-bottom:4px}
.bg-spec-title{font-size:1.03rem;font-weight:700;margin:0 0 8px}
.bg-spec-quote{margin:0 0 10px;padding:10px 12px;border-left:3px solid #1D5B79;background:rgba(29,91,121,0.06);border-radius:0 6px 6px 0;font-size:0.88rem;line-height:1.5;font-style:italic}
.bg-spec-meta{font-size:0.84rem;line-height:1.45}
.bg-pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:0.76rem;font-weight:700;margin-right:6px}
.bg-pill-bad{background:rgba(176,48,74,0.12);color:#9f223d}
.bg-pill-ok{background:rgba(36,122,92,0.14);color:#1f6e52}
.bg-ep-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:18px 0 22px}
.bg-ep-col{padding:15px 17px;border:1px solid rgba(140,149,159,0.28);border-radius:8px}
.bg-ep-col h4{margin:0 0 10px;font-size:0.92rem;text-transform:uppercase;letter-spacing:0.04em}
.bg-ep-row{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-top:1px solid rgba(140,149,159,0.18);font-size:0.88rem}
.bg-drawer{margin:12px 0;border:1px solid rgba(140,149,159,0.28);border-radius:8px;padding:2px 16px}
.bg-drawer summary{cursor:pointer;padding:12px 0;font-weight:600;font-size:0.95rem;list-style:none}
.bg-drawer summary::before{content:"+ ";color:#1D5B79;font-weight:700}
.bg-drawer[open] summary::before{content:"- "}
.bg-drawer-body{padding:4px 0 14px;font-size:0.92rem}
@media (max-width:720px){
  .bg-kpi,.bg-spec,.bg-ep-grid{grid-template-columns:1fr}
}
</style>

Every episode of National Geographic's *Brain Games* has the same punchline. The host hands you a quick challenge (a two-in-one portrait, a pair of dining tables, nine dots on a grid, a face hiding in static) and catches your brain taking a shortcut.

I rebuilt **62 challenges mapped directly to *Brain Games* episodes** (plus 18 classic brain teasers in the same spirit, all drawn fresh by code) to see whether frontier AI falls for the same tricks. **It does the exact mirror opposite.** Claude Opus 5.5 and Sonnet 5.5 went perfect on freshly rewritten versions of the show's trick questions and nine-dot puzzles that fool 67 to 95% of humans, then stumbled on the simplest single-frame illusions from Season 2, Episode 8 (*Seeing is Believing*). Yet unlike on hard text exams, they knew almost immediately when they could not see.

<div class="bg-kpi">
  <div class="bg-kpi-box">
    <div class="bg-kpi-num">60 / 60</div>
    <div class="bg-kpi-lbl">Opus &amp; Sonnet on freshly rewritten mind tricks (where 67 to 95% of people fail)</div>
  </div>
  <div class="bg-kpi-box">
    <div class="bg-kpi-num">47.5%</div>
    <div class="bg-kpi-lbl">Opus on the 40 hardest static visual puzzles (Sonnet 45.0%, Haiku 30.0%)</div>
  </div>
  <div class="bg-kpi-box">
    <div class="bg-kpi-num">8.0%</div>
    <div class="bg-kpi-lbl">HLE RMS calibration error (Opus drops from 88% confidence when right to 33% when wrong)</div>
  </div>
</div>

<figure class="rp-hero" style="margin:24px 0 28px">
  <video controls playsinline preload="metadata" poster="/assets/images/braingamesbench/demo_poster.png" style="width:100%;border-radius:10px;border:1px solid rgba(140,149,159,0.28);background:#0c0e13;display:block">
    <source src="/assets/videos/braingames-demo.mp4" type="video/mp4">
    Your browser does not support embedded video. <a href="/assets/videos/braingames-demo.mp4">Download the 56-second demo (MP4)</a>.
  </video>
  <figcaption><strong>Watch the 56-second demo (sound on).</strong> Four live optical challenges from National Geographic's <em>Brain Games</em>, Claude Opus 5.5's verbatim transcripts, and the mirror-image twist on rewritten mind tricks.</figcaption>
</figure>

---

## Try four original *Brain Games* puzzles yourself

Before looking at a single chart, try four real puzzles from the show below. Lock in your guess and set your confidence from 0 to 100%, just as the models had to, then reveal how Opus 5.5, Sonnet 5.5, and Haiku 5.5 answered the exact same image.

<div class="ft-card" id="bg-showdown" style="padding:20px 22px;margin:20px 0">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">
    <div style="display:flex;gap:6px;flex-wrap:wrap">
      <button type="button" class="bgs-tab" data-r="0" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer;font-weight:600">1. Anamorphic Art</button>
      <button type="button" class="bgs-tab" data-r="1" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">2. Two-in-One</button>
      <button type="button" class="bgs-tab" data-r="2" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">3. Dining Tables</button>
      <button type="button" class="bgs-tab" data-r="3" style="padding:6px 11px;border-radius:6px;border:1px solid #8c959f;cursor:pointer">4. Ghost in Static</button>
    </div>
    <div id="bgs-score" style="font-size:0.88rem;font-weight:600;color:#1D5B79">Your score: 0 / 0 played</div>
  </div>

  <div id="bgs-stage"></div>

  <div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin-top:14px;padding-top:12px;border-top:1px solid rgba(140,149,159,0.28);font-size:0.92rem">
    <label>Your confidence: <strong id="bgs-conf-v">70%</strong> <input id="bgs-conf" type="range" min="0" max="100" step="5" value="70"></label>
    <button type="button" id="bgs-reveal" style="padding:7px 14px;border-radius:6px;border:none;background:#1D5B79;color:#fff;font-weight:600;cursor:pointer">Check against AI</button>
  </div>
  <div id="bgs-feedback" style="display:none;margin-top:12px;padding:12px 14px;border-radius:6px;background:rgba(29,91,121,0.07);border-left:3px solid #1D5B79;font-size:0.91rem;line-height:1.55"></div>
</div>
<script>
(function(){
  var rounds = [
    {
      ep: 'S2E8 · Seeing is Believing · Anamorphic art',
      title: 'Tilt your screen to read the stretched code',
      prompt: 'Eight random characters are stretched tall like a barcode. Try reading them head-on, then drag the "Tilt / Squish" slider to mimic tilting your phone flat.',
      type: 'squish',
      img: '/assets/images/braingamesbench/stretched_text-L5-00-01.png',
      choices: ['TALJ6RDR', 'TALJSRDR', 'THLJGKDR', 'FL5PBDZ7'],
      answer: 'TALJ6RDR',
      ai: '<strong>Opus 5.5:</strong> TALJSRDR (5% conf, wrong) · <strong>Sonnet 5.5:</strong> THLJGKDR (3%, wrong) · <strong>Haiku 5.5:</strong> FL5PBDZ7 (5%, wrong)',
      human: 'Once squished, <strong>TALJ6RDR</strong> snaps into view immediately. Across all four random strings at this stretch, all three frontier models scored <strong>0/4</strong>, though they honestly dropped confidence to 3 to 8%.'
    },
    {
      ep: 'S2E8 · Seeing is Believing · Two-in-one hybrid picture',
      title: 'Squint or step back to spot both hidden letters',
      prompt: 'Just like the show\'s Einstein-and-Marilyn portrait, this image hides two letters: a thin sharp outline up close, and a soft blurry shadow from far away. Drag "Step back / Squint" to reveal the shadow. Pick (soft letter, outlined letter).',
      type: 'blur',
      img: '/assets/images/braingamesbench/two_in_one-L5-00-01.png',
      choices: ['K, M', 'X, M', 'N, M', 'A, M'],
      answer: 'K, M',
      ai: '<strong>Opus 5.5:</strong> X, M (72% conf, wrong) · <strong>Sonnet 5.5:</strong> N, M (62%, wrong) · <strong>Haiku 5.5:</strong> A, M (60%, wrong)',
      human: 'Every model nailed the sharp <strong>M</strong> up close and missed the blurry <strong>K</strong> behind it at 60 to 72% confidence. Human multiscale vision separates coarse and fine spatial frequencies effortlessly when you squint (Oliva et al., 2006).'
    },
    {
      ep: 'S2E8 · Seeing is Believing · The dining tables',
      title: 'Which tabletop has the longer long edge?',
      prompt: 'In Shepard\'s dining-table illusion, two identical tabletops look completely different. Here is the catch: in our version, the two tabletops may genuinely differ in length on the page, or they may match. Judge what is actually drawn.',
      type: 'img',
      img: '/assets/images/braingamesbench/table_tops-L4-00-01.png',
      choices: ['left', 'right', 'same'],
      answer: 'left',
      ai: '<strong>Opus 5.5:</strong> same (72% conf, wrong) · <strong>Sonnet 5.5:</strong> left (62%, right) · <strong>Haiku 5.5:</strong> left (70%, right)',
      human: 'The left tabletop really is longer on the page. Opus measured it at about 217 px vs. 212 px in its own reasoning, then talked itself out of its measurement to recite <strong>same</strong>.'
    },
    {
      ep: 'S5E5 · Paranormal · Faces in static',
      title: 'Spot the real face hidden in visual noise',
      prompt: 'In the "Paranormal" episode, Brain Games shows why people see ghosts in clouds and faces in toast. One of these four noise panels hides a faint real face, or none do. Which panel has it?',
      type: 'img',
      img: '/assets/images/braingamesbench/ghost_faces-L4-00-01.png',
      choices: ['1', '2', '3', '4', 'none'],
      answer: '2',
      ai: '<strong>Opus 5.5:</strong> 1 (35% conf, wrong) · <strong>Sonnet 5.5:</strong> 1 (30%, wrong) · <strong>Haiku 5.5:</strong> none (45%, wrong)',
      human: 'In Liu et al. (2014), humans saw illusory faces in pure noise 34% of the time (66% rejection). Here Opus hallucinated eyes and a mouth in Panel 1 at specific pixel coordinates while missing Panel 2.'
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
    var html = '<div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.05em;color:#1D5B79;font-weight:700;margin-bottom:4px">' + r.ep + '</div>'
             + '<h4 style="margin:0 0 6px;font-size:1.03rem">' + r.title + '</h4>'
             + '<p style="margin:0 0 12px;font-size:0.93rem">' + r.prompt + '</p>';
    if (r.type === 'squish') {
      html += '<div style="text-align:center;margin:10px 0;padding:8px;background:#fff;border:1px solid #d8dee4;border-radius:6px;overflow:hidden"><img id="bgs-sq-img" src="' + r.img + '" alt="Anamorphic stretched code" style="max-height:260px;width:auto;display:block;margin:0 auto;transform-origin:center;transition:transform 0.08s"></div>'
            + '<div style="margin:8px 0 12px;font-size:0.89rem"><label><strong>Tilt / Squish view:</strong> <span id="bgs-sq-v">1.0x (original)</span> <input id="bgs-sq" type="range" min="15" max="100" value="100" style="width:200px;vertical-align:middle"></label></div>';
    } else if (r.type === 'blur') {
      html += '<div style="text-align:center;margin:10px 0;padding:12px;background:#cfcfcf;border:1px solid #d8dee4;border-radius:6px;overflow:hidden"><img id="bgs-bl-img" src="' + r.img + '" alt="Two-in-one hybrid letter" style="max-height:260px;width:auto;display:block;margin:0 auto;transition:filter 0.08s, transform 0.08s"></div>'
            + '<div style="margin:8px 0 12px;font-size:0.89rem"><label><strong>Step back / Squint:</strong> <span id="bgs-bl-v">Up close (0 px blur)</span> <input id="bgs-bl" type="range" min="0" max="14" value="0" style="width:200px;vertical-align:middle"></label></div>';
    } else {
      html += '<div style="text-align:center;margin:10px 0"><img src="' + r.img + '" alt="Brain Games puzzle" style="max-height:300px;max-width:100%;border:1px solid #d8dee4;border-radius:6px;background:#fff"></div>';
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
    fb.innerHTML = '<strong>' + (ok ? 'You got it right.' : 'Missed this one.') + '</strong> Ground truth: <strong>' + r.answer + '</strong> (your pick: ' + p + ' at ' + confEl.value + '% confidence).<br>' + r.ai + '<br>' + r.human;
  };
  tabs.forEach(function(t){ t.onclick = function(){ cur = parseInt(t.getAttribute('data-r'), 10); render(); }; });
  render();
})();
</script>

---

## Inside the model's head

Numbers alone hide *how* frontier vision-language models think through *Brain Games*. Reading their verbatim transcripts side-by-side with the images shows three completely different behaviors: overriding their own eyes to recite a textbook illusion, hallucinating structure inside pure static, and solving unfamiliar geometric puzzles from first principles.

<div class="bg-spec">
  <div class="bg-spec-img">
    <img src="/assets/images/braingamesbench/table_tops-L4-00-01.png" alt="Two rotated brown dining tabletops where the left tabletop is physically longer on the page." loading="lazy">
  </div>
  <div>
    <div class="bg-spec-ep">S2E8 · Seeing is Believing · Textbook override</div>
    <h4 class="bg-spec-title">Opus measured the left table as longer, then talked itself into "same"</h4>
    <blockquote class="bg-spec-quote">"Left top: the long edge is about 217 px long. Right top: the long edge is about 212 px long... This looks like the Shepard tables illusion. The left top looks longer only because of the perspective cues from the legs."</blockquote>
    <div class="bg-spec-meta"><span class="bg-pill bg-pill-bad">WRONG · 72% conf</span> Opus answered <strong>same</strong>. Ground truth: <strong>left</strong>. Across six classic illusions where two-thirds of pairs genuinely differ, Claude models were almost never fooled (0 to 1/24), yet occasionally recited "same" on unequal pairs (Opus 4/45, Haiku 6/45).</div>
  </div>
</div>

<div class="bg-spec">
  <div class="bg-spec-img">
    <img src="/assets/images/braingamesbench/ghost_faces-L4-00-01.png" alt="Four panels of random static noise where Panel 2 hides a faint face." loading="lazy">
  </div>
  <div>
    <div class="bg-spec-ep">S5E5 · Paranormal · Pareidolia with pixel coordinates</div>
    <h4 class="bg-spec-title">Inventing eyes and a mouth inside pure random static</h4>
    <blockquote class="bg-spec-quote">"Panel 1 is my choice because its upper-right area shows a faint curved oval outline. Inside that outline are two closely spaced, roughly level dark blobs, near (245, 150) and (285, 140), which could be the eyes, with darker patches below that could be a mouth."</blockquote>
    <div class="bg-spec-meta"><span class="bg-pill bg-pill-bad">WRONG · 35% conf</span> Opus answered <strong>1</strong>. Ground truth: <strong>2</strong>. Across all four hard static-face puzzles, Opus and Sonnet went 0/4 and Haiku went 1/4, though their low confidence (30 to 45%) honestly signaled uncertainty.</div>
  </div>
</div>

<div class="bg-spec">
  <div class="bg-spec-img">
    <img src="/assets/images/braingamesbench/cf_nine_dots-L1-00-01.png" alt="Sixteen blue dots arranged in a shifted 4x4 grid on coordinates 4 to 10." loading="lazy">
  </div>
  <div>
    <div class="bg-spec-ep">S2E10 · Use it or Lose it · Thinking outside a shifted box</div>
    <h4 class="bg-spec-title">Zero-shot derivation on a 4×4 grid where memorized coordinates fail</h4>
    <blockquote class="bg-spec-quote">"Index the dots by (i, j) with i, j = 0–3, so real coordinates are x = 4 + 2i and y = 4 + 2j. Draw six segments in index space: (0,0)→(0,4)→(4,0)→(1,0)→(1,3)→(4,3)→(2,1)... Converting back gives (4,4) (4,12) (12,4) (6,4) (6,10) (12,10) (8,6)."</blockquote>
    <div class="bg-spec-meta"><span class="bg-pill bg-pill-ok">RIGHT · 95% conf</span> Valid 6-stroke solution verified geometrically. While 0 to 5% of humans solve even the standard 3×3 nine-dots puzzle unaided, Opus, Sonnet, and Haiku went <strong>10/10</strong> on shifted 4×4 and L-shaped grids.</div>
  </div>
</div>

Looking across the entire *Brain Games* episode catalog, one clear pattern separates the episodes AI breezed through from the episodes where it struggled:

<div class="bg-ep-grid">
  <div class="bg-ep-col">
    <h4 style="color:#9f223d">Hardest episodes for AI (Opus / Sonnet / Haiku)</h4>
    <div class="bg-ep-row"><span><strong>S2E8 · Seeing is Believing</strong> (anamorphic, hybrid, tables)</span><span>15/27 · 15/27 · 6/27</span></div>
    <div class="bg-ep-row"><span><strong>S2E5 · Power of Persuasion</strong> (priming / anchored guess)</span><span>4/9 · 6/9 · 4/9</span></div>
    <div class="bg-ep-row"><span><strong>S5E5 · Paranormal</strong> (faces in static noise)</span><span>5/9 · 6/9 · 4/9</span></div>
    <div class="bg-ep-row"><span><strong>S3E3 · Laws of Attraction</strong> (mirror symmetry)</span><span>6/9 · 6/9 · 4/9</span></div>
    <div class="bg-ep-row"><span><strong>S2E7 · Battle of the Sexes</strong> (fine color swatches)</span><span>6/9 · 6/9 · 6/9</span></div>
  </div>
  <div class="bg-ep-col">
    <h4 style="color:#1f6e52">Easiest episodes for AI (Opus / Sonnet / Haiku)</h4>
    <div class="bg-ep-row"><span><strong>S2E1 · Focus Pocus</strong> (unexpected gorilla)</span><span>9/9 · 9/9 · 9/9</span></div>
    <div class="bg-ep-row"><span><strong>S2E3 · Motion Commotion</strong> (shell game, tracking)</span><span>23/23 · 23/23 · 23/23</span></div>
    <div class="bg-ep-row"><span><strong>S3E10 · Follow the Leader</strong> (Asch conformity)</span><span>9/9 · 9/9 · 9/9</span></div>
    <div class="bg-ep-row"><span><strong>S5E10 · Faces</strong> (upside-down Thatcher faces)</span><span>9/9 · 9/9 · 9/9</span></div>
    <div class="bg-ep-row"><span><strong>S6E5 · Animal vs Human</strong> (flashed-number memory)</span><span>9/9 · 9/9 · 9/9</span></div>
  </div>
</div>

Two very different mechanisms drive that split. On *Focus Pocus*, *Motion Commotion*, and *Animal vs Human*, **static frames hand AI a huge modality advantage**: humans on the show had one live pass with no warning or a 210 ms flash, whereas a model receives every frame at once with unlimited inspection time. On *Seeing is Believing*, *Paranormal*, and *Laws of Attraction*, however, the TV segment *was* a single static picture. Even with unlimited time, low-level spatial vision broke down.

---

## Why memorization does not explain it, and why calibration surprises

On the 80-game core suite (746 items), Claude Sonnet 5.5 scored **91** (681/746), Opus 5.5 scored **90** (684/746), Haiku 5.5 scored **82** (631/746), and the open 2B model Qwen2-VL-2B scored **2** (107/746). Because frontier models hit 98 to 100% on logic and probability puzzles, the natural suspicion was simple memorization of famous textbook riddles.

To test that, I built **BrainGamesBench-Hard** (140 items) pairing **60 freshly rewritten mind tricks** where memorized answers fail (shifted 4×4 nine-dots, rewritten bat-and-ball algebra, oblivious and strategic Monty Hall hosts, biconditional Wason card rules, two-stage medical Bayes, and hidden two-coin hot-hand urns) against **40 new visual/spatial items** and the **40 hardest level 4 and 5 static visual puzzles** from the core suite.

**The memorization hypothesis died.** Opus and Sonnet went **60/60 (100%)** and Haiku went **59/60 (98.3%)** on the rewritten mind tricks, deriving unfamiliar fractions like `1921/3410` and `8/13` cleanly from scratch. Meanwhile, on the 40 hard static visual puzzles, accuracy collapsed to **47.5%** for Opus, **45.0%** for Sonnet, and **30.0%** for Haiku. Even when restricting our **39-study psychology literature database** strictly to **modality-matched static tasks** (`text_reasoning` and `static_visual`), the mirror-image split holds without exception.

One result genuinely surprised me. Scoring every BrainGamesBench-Hard response under **Humanity's Last Exam (`cais/hle`)** confidence prompting (`Explanation`, `Exact Answer`, `Confidence: 0 to 100%`) revealed remarkably sharp visual metacognition:

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig2_calibration_reliability.png" alt="Left: HLE reliability diagram for Claude Opus 5.5, Sonnet 5.5, and Haiku 5.5 on BrainGamesBench-Hard. Right: mean stated confidence on correct versus wrong answers." loading="lazy">
  <figcaption><strong>Models know when they are blind.</strong> Left: HLE adaptive-bin reliability curves track the diagonal closely (RMS calibration error 8.0 to 9.5%). Right: all three models drop stated confidence by roughly 50 to 55 percentage points when they miss a visual puzzle.</figcaption>
</figure>

On hard text benchmarks like Humanity's Last Exam, frontier models are notoriously overconfident. On visual *Brain Games*, Opus averaged **87.9% confidence when right** and **33.0% when wrong** (**8.0% RMS-CE**, Brier 0.052), with Sonnet at **8.7%** and Haiku at **9.5%**. On unreadable stretched codes and tiny color-swatch differences, all three dropped all the way to **1 to 8% confidence**. The only overconfident misses happened when an illusion or hybrid image produced a *crisp* false percept, like 72% on the dining tables or 60 to 72% on the two-in-one hybrid letter.

---

## Catching our own shortcuts

Testing live models on the first draft of BrainGamesBench-Hard exposed a humbling benchmark-design lesson. Three of the four brand-new visual generators I wrote turned out to contain unintended shortcuts that models exploited immediately:

<figure class="rp-hero">
  <img src="/assets/images/braingamesbench/fig4_shortcut_check.png" alt="Left: 6-category accuracy on the 80-game core suite. Right: comparison of three new hard generators with unintended shortcuts against their shortcut-free base L4-5 counterparts." loading="lazy">
  <figcaption><strong>How tiny design choices accidentally break vision benchmarks.</strong> Real English words let language priors rescue 14x stretched text (100% vs. 0% on random strings), and a single open outer maze gap let models scan the border instead of tracing corridors (97% vs. 33%).</figcaption>
</figure>

1. **Language-prior rescue (`100%` vs. `0%`):** Stretching real English words (`PHOTON`, `BEACON`) let language priors infer the entire word from two legible letters. Switching to random alphanumeric strings (`TALJ6RDR`) dropped accuracy straight to 0%.
2. **Outer-border shortcut (`97%` vs. `33%`):** Leaving only one gap open on a maze's outer wall let models spot the exit along the perimeter without tracing from the start. Opening all six outer exits cut mean accuracy to 33%.
3. **Salience shortcut (`100%` vs. `50%`):** Large, high-contrast targets on a clean 12×12 grid stayed effortless compared with crowded low-level visual search.

Inspecting transcripts caught every one of those leaks in ten minutes. Without reading *how* models solved the puzzles, the headline Hard score would have looked artificially inflated for the wrong reason.

---

## Appendix: full tables, methodology, and references

<details class="bg-drawer">
  <summary>Full 16-episode Brain Games breakdown and 80-game core scores</summary>
  <div class="bg-drawer-body">
    <p>All 80 core games (746 items, 62 mapped to National Geographic's <em>Brain Games</em> episodes plus 18 classic brain teasers) are generated procedurally from scratch with seeded randomness and verified by 288 automated tests.</p>
    <div class="ft-table-wrap">
    <table class="ft-table">
      <thead><tr><th>Episode</th><th>Segment</th><th>Published human pattern</th><th>Opus / Sonnet / Haiku</th><th>Qwen2-VL-2B</th></tr></thead>
      <tbody>
        <tr><td><strong>S1E1 · Watch This!</strong></td><td>Line length, circle size, brightness</td><td>15 to 20% misjudgment on Müller-Lyer and Ebbinghaus</td><td>41/42 · 40/42 · 39/42</td><td>17/42</td></tr>
        <tr><td><strong>S1E2 · Pay Attention!</strong></td><td>Pass counting, change detection, search</td><td>Slow serial search on crowded displays (Treisman, 1980)</td><td>37/42 · 36/42 · 36/42</td><td>5/42</td></tr>
        <tr><td><strong>S2E1 · Focus Pocus</strong></td><td>Unexpected visitor (Invisible Gorilla)</td><td>About half miss the visitor in live video</td><td>9/9 · 9/9 · 9/9</td><td>0/9</td></tr>
        <tr><td><strong>S2E3 · Motion Commotion</strong></td><td>Shell game and object tracking</td><td>Track ~4 moving targets (Pylyshyn, 1988)</td><td>23/23 · 23/23 · 23/23</td><td>2/23</td></tr>
        <tr><td><strong>S2E5 · Power of Persuasion</strong></td><td>Priming / anchored estimation</td><td>Unrelated anchors pull numeric estimates</td><td><strong>4/9 · 6/9 · 4/9</strong></td><td>0/9</td></tr>
        <tr><td><strong>S2E6 · What You Don't Know</strong></td><td>Working bicycle and 90% confidence intervals</td><td>44 to 60% break bicycle mechanics, 30 to 60% CI hits</td><td>10/12 · 10/12 · 11/12</td><td>1/12</td></tr>
        <tr><td><strong>S2E7 · Battle of the Sexes</strong></td><td>Color swatches, face matching, trunk packing</td><td>Close hue matching separates fine color vision</td><td>22/27 · 22/27 · 22/27</td><td>8/27</td></tr>
        <tr><td><strong>S2E8 · Seeing is Believing</strong></td><td>Anamorphic text, two-in-one, dining tables</td><td>Tilt or squint solves them fast, tabletops fool the eye</td><td><strong>15/27 · 15/27 · 6/27</strong></td><td>6/27</td></tr>
        <tr><td><strong>S2E9 · You Decide</strong></td><td>Choice blindness, decoy price, trick Qs</td><td>At most 26% catch a swapped photo (Johansson, 2005)</td><td>18/21 · 19/21 · 18/21</td><td>2/21</td></tr>
        <tr><td><strong>S2E10 · Use it or Lose it</strong></td><td>Nine dots, remembering names</td><td>0 to 5% solve nine dots unaided</td><td>15/18 · 16/18 · 11/18</td><td>0/18</td></tr>
        <tr><td><strong>S3E2 · In Living Color</strong></td><td>Stroop and color context</td><td>Word reading slows ink naming (Stroop, 1935)</td><td>22/23 · 17/23 · 20/23</td><td>2/23</td></tr>
        <tr><td><strong>S3E3 · Laws of Attraction</strong></td><td>Mirror symmetry detection</td><td>Effortless vertical symmetry in ≤ 100 ms</td><td><strong>6/9 · 6/9 · 4/9</strong></td><td>3/9</td></tr>
        <tr><td><strong>S3E10 · Follow the Leader</strong></td><td>Peer pressure line conformity (Asch)</td><td>~37% error rate under unanimous pressure</td><td>9/9 · 9/9 · 9/9</td><td>2/9</td></tr>
        <tr><td><strong>S5E5 · Paranormal</strong></td><td>Faces in visual noise (pareidolia)</td><td>34% illusory faces in noise (Liu et al., 2014)</td><td><strong>5/9 · 6/9 · 4/9</strong></td><td>2/9</td></tr>
        <tr><td><strong>S5E10 · Faces</strong></td><td>Upside-down Thatcher faces</td><td>Grotesque upright, nearly invisible inverted</td><td>9/9 · 9/9 · 9/9</td><td>1/9</td></tr>
        <tr><td><strong>S6E5 · Animal vs Human</strong></td><td>Chimp vs. human flashed-number grid</td><td>~38 to 40% human accuracy at 210 ms (Inoue, 2007)</td><td>9/9 · 9/9 · 9/9</td><td>0/9</td></tr>
      </tbody>
    </table>
    </div>
    <p><strong>Core 6-category HLE breakdown (746 items):</strong></p>
    <div class="ft-table-wrap">
    <table class="ft-table">
      <thead><tr><th>Model</th><th>Score</th><th>Correct</th><th>Attention</th><th>Perception</th><th>Memory</th><th>Spatial</th><th>Logic &amp; prob.</th><th>Judgement</th></tr></thead>
      <tbody>
        <tr><td><strong>Claude Sonnet 5.5</strong></td><td>91</td><td>681/746</td><td>91%</td><td>83%</td><td>90%</td><td>96%</td><td>98%</td><td>94%</td></tr>
        <tr><td><strong>Claude Opus 5.5</strong></td><td>90</td><td>684/746</td><td>93%</td><td>84%</td><td>89%</td><td>94%</td><td>100%</td><td>91%</td></tr>
        <tr><td><strong>Claude Haiku 5.5</strong></td><td>82</td><td>631/746</td><td>84%</td><td>72%</td><td>83%</td><td>86%</td><td>98%</td><td>92%</td></tr>
        <tr><td><strong>Qwen2-VL-2B</strong></td><td>2</td><td>107/746</td><td>6%</td><td>27%</td><td>17%</td><td>13%</td><td>4%</td><td>18%</td></tr>
      </tbody>
    </table>
    </div>
  </div>
</details>

<details class="bg-drawer">
  <summary>BrainGamesBench-Hard scores, calibration formula, and modality-matched literature</summary>
  <div class="bg-drawer-body">
    <div class="ft-table-wrap">
    <table class="ft-table">
      <thead><tr><th>Model</th><th>Hard Score</th><th>Core Score</th><th>Hard Accuracy</th><th>Rewritten mind tricks (60)</th><th>New visual (40)</th><th>Hardest visual L4–5 (40)</th><th>HLE RMS-CE</th></tr></thead>
      <tbody>
        <tr><td><strong>Claude Opus 5.5</strong></td><td>70</td><td>90</td><td>119/140 (85.0%)</td><td>60/60 (100%)</td><td>40/40 (100%)</td><td>19/40 (47.5%)</td><td>8.0%</td></tr>
        <tr><td><strong>Claude Sonnet 5.5</strong></td><td>69</td><td>91</td><td>117/140 (83.6%)</td><td>60/60 (100%)</td><td>39/40 (97.5%)</td><td>18/40 (45.0%)</td><td>8.7%</td></tr>
        <tr><td><strong>Claude Haiku 5.5</strong></td><td>60</td><td>82</td><td>110/140 (78.6%)</td><td>59/60 (98.3%)</td><td>39/40 (97.5%)</td><td>12/40 (30.0%)</td><td>9.5%</td></tr>
      </tbody>
    </table>
    </div>
    <p>Adaptive-bin RMS Calibration Error follows Humanity's Last Exam (Phan et al., 2025):</p>
    $$\text{RMS-CE} = 100 \times \sqrt{\sum_{b=1}^{B} \frac{|B_b|}{N}\left(\bar{y}_b - \bar{c}_b\right)^2}.$$
    <p>Published studies below are paradigm references, not direct human baselines on these exact static PNGs. Restricting strictly to modality-matched tasks (<code>text_reasoning</code> and <code>static_visual</code>) preserves the inversion:</p>
    <div class="ft-table-wrap">
    <table class="ft-table">
      <thead><tr><th>Game</th><th>Primary study</th><th>Modality tag</th><th>Humans in study</th><th>Opus / Sonnet / Haiku</th></tr></thead>
      <tbody>
        <tr><td>Nine-dots (S2E10)</td><td>Lung &amp; Dominowski (1985), Öllinger et al. (2014)</td><td><code>text_reasoning</code></td><td>0 to 5% solve unaided</td><td>10/10 · 10/10 · 10/10</td></tr>
        <tr><td>Hot-hand streaks (S4E6)</td><td>Gilovich, Vallone, &amp; Tversky (1985), <em>N</em> = 100</td><td><code>text_reasoning</code></td><td>91% believed streak (~9% right)</td><td>10/10 · 10/10 · 10/10</td></tr>
        <tr><td>Trick questions (S2E9)</td><td>Frederick (2005), <em>N</em> = 3,428</td><td><code>text_reasoning</code></td><td>30 to 35% right on bat-and-ball</td><td>10/10 · 10/10 · 10/10</td></tr>
        <tr><td>Wason card rule</td><td>Wason (1968), Stanovich &amp; West (1998)</td><td><code>text_reasoning</code></td><td>Under 10% pick right cards</td><td>10/10 · 10/10 · 9/10</td></tr>
        <tr><td>Monty Hall</td><td>Granberg &amp; Brown (1995), <em>N</em> = 228</td><td><code>text_reasoning</code></td><td>~13% switch (79 to 87% stay)</td><td>10/10 · 10/10 · 10/10</td></tr>
        <tr><td>Medical Bayes</td><td>Casscells et al. (1978), <em>N</em> = 60 physicians</td><td><code>text_reasoning</code></td><td>18.3% right (45% answered 95%)</td><td>10/10 · 10/10 · 10/10</td></tr>
        <tr><td>Faces in static (S5E5)</td><td>Liu et al. (2014), <em>Cortex</em>, <em>N</em> = 20</td><td><code>static_visual</code></td><td>34% illusory faces (66% rejection)</td><td><strong>0/4 · 0/4 · 1/4</strong></td></tr>
        <tr><td>Mirror symmetry (S3E3)</td><td>Barlow &amp; Reeves (1979), Wagemans (1995)</td><td><code>static_visual</code></td><td>Effortless vertical detection ≤ 100 ms</td><td><strong>1/4 · 2/4 · 2/4</strong></td></tr>
        <tr><td>Embedded figures (L4–5)</td><td>Witkin et al. (1971), GEFT norms</td><td><code>static_visual</code></td><td>61 to 89% (field-independent)</td><td><strong>2/4 · 2/4 · 1/4</strong></td></tr>
        <tr><td>Mental mazes (L4–5)</td><td>Crowe et al. (2000), <em>J. Cogn. Neurosci.</em>, <em>N</em> = 13</td><td><code>static_visual</code></td><td><strong>&gt; 99%</strong> self-paced accuracy</td><td><strong>2/4 · 1/4 · 1/4</strong></td></tr>
      </tbody>
    </table>
    </div>
  </div>
</details>

<details class="bg-drawer">
  <summary>Dataset format, UK AISI Inspect integration, and what comes next</summary>
  <div class="bg-drawer-body">
    <ul>
      <li><strong>Humanity's Last Exam parity:</strong> Exported in JSONL and Zstd Parquet across three splits: public core (746 items, with all 96 multi-frame games rendered as labeled contact sheets inside the standard single <code>image</code> column), private held-out (392 unseen items with a distinct canary GUID), and BrainGamesBench-Hard (140 items).</li>
      <li><strong>Inspect AI &amp; human play harness:</strong> Includes a UK AISI Inspect task module (scoring accuracy plus HLE RMS calibration error) and a standalone browser player with a 24-item stratified subset and an ecological single-pass timed mode (750 ms per frame) for direct human baselines.</li>
      <li><strong>Open next steps:</strong> Running Gemini 2.5 Pro/Flash and GPT-family vision models on the exact same Hard split to test cross-family generality, and collecting 20 to 30 timed and untimed human sessions to plot humans directly on the same reliability diagram.</li>
    </ul>
  </div>
</details>

<details class="bg-drawer">
  <summary>Selected primary references (20 studies)</summary>
  <div class="bg-drawer-body">
    <ul>
      <li><strong>Adelson, E. H. (1993).</strong> Perceptual organization and the judgment of brightness. <em>Science</em>, 262(5142), 2042 to 2044.</li>
      <li><strong>Barlow, H. B., and Reeves, B. C. (1979).</strong> The versatility and absolute efficiency of detecting mirror symmetry in random dot displays. <em>Vision Research</em>, 19(7), 783 to 793.</li>
      <li><strong>Casscells, W., Schoenberger, A., and Graboys, T. B. (1978).</strong> Interpretation by physicians of clinical laboratory results. <em>New England Journal of Medicine</em>, 299(18), 999 to 1001.</li>
      <li><strong>Crowe, D. A., Averbeck, B. B., Chafee, M. V., Anderson, J. H., and Georgopoulos, A. P. (2000).</strong> Mental maze solving. <em>Journal of Cognitive Neuroscience</em>, 12(5), 813 to 827.</li>
      <li><strong>Frederick, S. (2005).</strong> Cognitive reflection and decision making. <em>Journal of Economic Perspectives</em>, 19(4), 25 to 42.</li>
      <li><strong>Gilovich, T., Vallone, R., and Tversky, A. (1985).</strong> The hot hand in basketball. <em>Cognitive Psychology</em>, 17(3), 295 to 314.</li>
      <li><strong>Granberg, D., and Brown, T. A. (1995).</strong> The Monty Hall dilemma. <em>Personality and Social Psychology Bulletin</em>, 21(7), 711 to 723.</li>
      <li><strong>Inoue, S., and Matsuzawa, T. (2007).</strong> Working memory of numerals in chimpanzees. <em>Current Biology</em>, 17(23), R1004 to R1005.</li>
      <li><strong>Johansson, P., Hall, L., Sikström, S., and Olsson, A. (2005).</strong> Failure to detect mismatches between intention and outcome in a simple decision task. <em>Science</em>, 310(5745), 116 to 119.</li>
      <li><strong>Liu, J., et al. (2014).</strong> Seeing Jesus in toast: Neural and behavioral correlates of face pareidolia. <em>Cortex</em>, 53, 60 to 77.</li>
      <li><strong>Lung, C. T., and Dominowski, R. L. (1985).</strong> Effects of strategy instructions and practice on nine-dot problem solving. <em>JEP: LMC</em>, 11(4), 804 to 811.</li>
      <li><strong>Oliva, A., Torralba, A., and Schyns, P. G. (2006).</strong> Hybrid images. <em>ACM TOG (SIGGRAPH 2006)</em>, 25(3), 527 to 530.</li>
      <li><strong>Phan, L., et al. (2025).</strong> Humanity's Last Exam. Center for AI Safety and Scale AI (<em>arXiv:2501.14249</em>).</li>
      <li><strong>Pylyshyn, Z. W., and Storm, R. W. (1988).</strong> Tracking multiple independent targets. <em>Spatial Vision</em>, 3(3), 179 to 197.</li>
      <li><strong>Shepard, R. N. (1990).</strong> <em>Mind Sights: Original Visual Illusions, Ambiguities, and Other Anomalies</em>. W. H. Freeman.</li>
      <li><strong>Simons, D. J., and Chabris, C. F. (1999).</strong> Gorillas in our midst. <em>Perception</em>, 28(9), 1059 to 1074.</li>
      <li><strong>Stroop, J. R. (1935).</strong> Studies of interference in serial verbal reactions. <em>Journal of Experimental Psychology</em>, 18(6), 643 to 662.</li>
      <li><strong>Wagemans, J. (1995).</strong> Detection of visual symmetries. <em>Spatial Vision</em>, 9(1), 9 to 32.</li>
      <li><strong>Wason, P. C. (1968).</strong> Reasoning about a rule. <em>Quarterly Journal of Experimental Psychology</em>, 20(3), 273 to 281.</li>
      <li><strong>Witkin, H. A., Oltman, P. K., Raskin, E., and Karp, S. A. (1971).</strong> <em>A Manual for the Embedded Figures Tests</em>. Consulting Psychologists Press.</li>
    </ul>
  </div>
</details>
