const $ = id => document.getElementById(id);

/* ---- the example app in the hero */
if ($('try')) {
  const kinds = {
    Fitness:   {app: n => `${n} Fit`,    h: 'Today’s workout',  rows: [['Warm up', '4 min'], ['Full body', '18 min'], ['Stretch', '6 min']]},
    Cooking:   {app: n => `${n} Cooks`,  h: 'Dinner tonight',   rows: [['Lemon chicken', '25 min'], ['Green salad', '10 min'], ['Shopping list', '9 items']]},
    Music:     {app: n => `${n} Plays`,  h: 'Today’s lesson',   rows: [['Four open chords', '8 min'], ['Strumming', '6 min'], ['Play along', '5 min']]},
    Languages: {app: n => `${n} Speaks`, h: 'Today’s words',    rows: [['At the café', '12 words'], ['Say it back', '5 min'], ['Quick quiz', '3 min']]},
  };
  let kind = 'Fitness';
  const draw = () => {
    const name = $('try-name').value.trim() || 'Maya', k = kinds[kind];
    $('p-init').textContent = [...name][0].toUpperCase();
    $('p-app').textContent = k.app(name);
    $('p-h').textContent = k.h;
    $('p-list').replaceChildren(...k.rows.map(([a, b]) => {
      const li = document.createElement('li'), s = document.createElement('span');
      s.textContent = b; li.append(a, s); return li;
    }));
    for (const b of $('try-chips').children) b.setAttribute('aria-pressed', b.textContent === kind);
  };
  for (const k in kinds) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = k;
    b.addEventListener('click', () => { kind = k; draw(); });
    $('try-chips').append(b);
  }
  $('try').addEventListener('submit', ev => ev.preventDefault());
  $('try-name').addEventListener('input', draw);
  draw();
}

/* ---- loops in the app wall: load when near, play while on screen, stay still if motion is reduced */
{
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const io = new IntersectionObserver(es => es.forEach(({target: v, isIntersecting}) => {
    if (!isIntersecting || still.matches) return v.pause();
    if (!v.src) v.src = v.dataset.src;
    v.play().catch(() => {});
  }), {rootMargin: '100px'});
  document.querySelectorAll('video[data-src]').forEach(v => io.observe(v));
}

/* ---- calculator */
if ($('sliders')) {
  const fmt = n => n.toLocaleString('en-US', {maximumFractionDigits: 0}), usd = n => '$' + fmt(n);
  /* fields with a `bench` can't leave the usual range, so nobody over-estimates */
  const F = [
    {k: 'fol',   l: 'Your followers',                 min: 10000, max: 5000000, step: 10000, v: 500000},
    {k: 'views', l: 'Average views per post',         min: 1000,  max: 3000000, step: 1000,  v: 125000},
    {k: 'posts', l: 'Posts about the app a month',    min: 1,     max: 20,      step: 1,     v: 4},
    {k: 'price', l: 'App price a month',              min: 0.99,  max: 29.99,   step: 0.5,   v: 9.99, pre: '$', dec: 2},
    {k: 'inst',  l: 'Viewers who download',           min: 0.1,   max: 1.5,     step: 0.1,   v: 0.8,  suf: '%', dec: 1, bench: 'Usually 0.5% to 1.5%. Capped at 1.5%.'},
    {k: 'conv',  l: 'Downloads who subscribe',        min: 0.5,   max: 6,       step: 0.5,   v: 4,    suf: '%', dec: 1, bench: 'Usually 2% to 6%. Capped at 6%.'},
    {k: 'churn', l: 'Subscribers who cancel a month', min: 8,     max: 20,      step: 1,     v: 10,   suf: '%', bench: 'Usually 8% to 15%. Can’t go below 8%.'},
  ];
  const V = Object.fromEntries(F.map(f => [f.k, f.v]));
  const show = f => f.dec ? V[f.k].toFixed(f.dec).replace(/\.0$/, '') : fmt(V[f.k]);
  $('sliders').innerHTML = F.map(f => `<div>
    <div class="slh"><label for="${f.bench ? 'r' : 't'}-${f.k}">${f.l}</label><span class="val">${f.pre || ''}${
      f.bench ? `<output id="t-${f.k}" for="r-${f.k}">${show(f)}</output>` : `<input id="t-${f.k}" type="text" inputmode="${f.dec ? 'decimal' : 'numeric'}" maxlength="13" value="${show(f)}">`}${f.suf || ''}</span></div>
    <input id="r-${f.k}" type="range" min="${f.min}" max="${f.max}" step="${f.step}" value="${f.v}"${f.bench ? ` aria-describedby="h-${f.k}"` : ` aria-label="${f.l}"`}>
    ${f.bench ? `<span class="hint" id="h-${f.k}">${f.bench}</span>` : ''}</div>`).join('');

  const fill = f => { const r = $('r-' + f.k); r.style.setProperty('--f', (r.value - f.min) / (f.max - f.min) * 100 + '%'); };
  let viewsEdited = false;
  function set(f, n, from) {
    V[f.k] = n;
    if (from !== 'range') $('r-' + f.k).value = n;
    if (from !== 'text') $('t-' + f.k).value = show(f);
    fill(f);
    if (!from) return;
    if (f.k === 'views') viewsEdited = true;
    /* until someone sets views themselves, assume a quarter of followers see a post */
    if (f.k === 'fol' && !viewsEdited) set(F[1], Math.round(V.fol * 0.25 / 1000) * 1000);
    calc();
  }
  function calc() {
    const net = V.price * 0.85, reach = V.views * V.posts, installs = reach * V.inst / 100, fresh = installs * V.conv / 100;
    let subs = 0, year = 0; const series = [];
    for (let m = 0; m < 12; m++) { subs = subs * (1 - V.churn / 100) + fresh; series.push(subs * net); year += subs * net; }
    $('o-mrr').textContent = usd(series[11]);
    $('o-mrr').classList.toggle('long', series[11] >= 1e6);
    $('o-subs').textContent = fmt(subs); $('o-year').textContent = usd(year); $('o-new').textContent = fmt(fresh);
    $('o-reach').textContent = fmt(reach); $('o-inst').textContent = fmt(installs);
    const max = Math.max(...series, 1);
    [...$('o-bars').children].forEach((b, i) => { b.style.height = series[i] / max * 100 + '%'; });
  }
  $('o-bars').innerHTML = '<i></i>'.repeat(12);
  $('sliders').addEventListener('submit', ev => ev.preventDefault());
  for (const f of F) {
    fill(f);
    $('r-' + f.k).addEventListener('input', ev => set(f, parseFloat(ev.target.value), 'range'));
    if (f.bench) continue;
    const t = $('t-' + f.k);
    t.addEventListener('input', () => {
      const n = Math.min(1e9, Math.max(0, parseFloat(t.value.replace(/[^0-9.]/g, '')) || 0));
      if (!f.dec) { /* live commas, keeping the caret in place */
        const fromEnd = t.value.length - t.selectionStart;
        t.value = n ? fmt(Math.floor(n)) : '';
        const pos = Math.max(0, t.value.length - fromEnd); t.setSelectionRange(pos, pos);
      }
      set(f, f.dec ? n : Math.floor(n), 'text');
    });
    t.addEventListener('blur', () => { t.value = show(f); });
  }
  calc();
}
