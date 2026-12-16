const $ = id => document.getElementById(id);
const still = matchMedia('(prefers-reduced-motion: reduce)');

/* ---- phone menu: close it after choosing a link or tapping elsewhere */
for (const menu of document.querySelectorAll('.menu')) {
  document.addEventListener('click', ev => { if (menu.open && (ev.target.closest('.menu a') || !menu.contains(ev.target))) menu.open = false; });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && menu.open) { menu.open = false; menu.firstElementChild.focus(); } });
}

/* ---- our apps: phones on a ring. Turns by itself until someone touches it */
if ($('stage')) {
  const phones = [...document.querySelectorAll('.phone')], texts = [...document.querySelectorAll('.case')], tabs = [...document.querySelectorAll('.tabs button')];
  const n = phones.length, two = x => String(x).padStart(2, '0');
  const place = (i, at) => { const r = ((i - at) % n + n) % n; return r > n / 2 ? r - n : r; };
  let at = 0, held = false, over = false, seen = false;
  function show(to) {
    const from = at; at = (to + n) % n;
    phones.forEach((p, i) => {
      const r = place(i, at), around = Math.abs(r - place(i, from)) > 1;
      /* the phone that goes round the back fades in on the other side, instead of crossing the front */
      if (around) { p.classList.add('jump'); p.style.setProperty('--r', r); p.offsetWidth; p.classList.remove('jump'); }
      p.style.setProperty('--r', r);
      p.classList.toggle('on', !r);
      p.classList.toggle('far', Math.abs(r) > 1);
      p.setAttribute('aria-label', r ? `Show ${p.dataset.name}` : `Open ${p.dataset.name} on the App Store`);
    });
    texts.forEach((t, i) => t.classList.toggle('on', i === at));
    tabs.forEach((t, i) => t.setAttribute('aria-pressed', i === at));
    $('case-n').textContent = `${two(at + 1)} / ${two(n)}`;
  }
  const pick = i => { held = true; show(i); };
  phones.forEach((p, i) => p.addEventListener('click', () => i === at ? window.open(p.dataset.url, '_blank', 'noopener') : pick(i)));
  tabs.forEach((t, i) => t.addEventListener('click', () => pick(i)));
  $('case-prev').addEventListener('click', () => pick(at - 1));
  $('case-next').addEventListener('click', () => pick(at + 1));
  const box = $('cases');
  box.addEventListener('pointerenter', () => { over = true; });
  box.addEventListener('pointerleave', () => { over = false; });
  box.addEventListener('focusin', () => { held = true; });
  /* swipe */
  let x0 = null;
  $('stage').addEventListener('touchstart', ev => { x0 = ev.touches[0].clientX; }, {passive: true});
  $('stage').addEventListener('touchend', ev => {
    const dx = x0 === null ? 0 : ev.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) pick(at + (dx < 0 ? 1 : -1));
  });
  new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; }, {threshold: .5}).observe($('stage'));
  setInterval(() => { if (seen && !held && !over && !still.matches && !document.hidden) show(at + 1); }, 5000);
  show(0);
}

/* ---- how it works: pinned while you scroll, if the screen has room. Otherwise it stays a list */
if ($('track')) {
  const room = matchMedia('(min-width: 1100px) and (min-height: 660px) and (prefers-reduced-motion: no-preference)');
  const how = $('how'), track = $('track'), panel = $('how-p'), steps = [...$('steps').children], tabs = [...$('step-tabs').children], n = steps.length;
  const travel = () => Math.max(1, track.offsetHeight - panel.offsetHeight);
  const top = () => parseFloat(getComputedStyle(panel).top) || 0;
  function move() {
    if (!room.matches) return;
    const p = Math.min(1, Math.max(0, (top() - track.getBoundingClientRect().top) / travel())), at = Math.min(n - 1, Math.floor(p * n));
    $('ruler').style.width = Math.max(2, p * 100) + '%';
    steps.forEach((s, i) => s.classList.toggle('on', i === at));
    tabs.forEach((t, i) => { t.classList.toggle('done', i < at); i === at ? t.setAttribute('aria-current', 'step') : t.removeAttribute('aria-current'); });
  }
  const fit = () => { how.classList.toggle('pin', room.matches); move(); };
  tabs.forEach((t, i) => t.addEventListener('click', () => scrollTo({top: scrollY + track.getBoundingClientRect().top - top() + travel() * (i + .5) / n, behavior: 'smooth'})));
  addEventListener('scroll', move, {passive: true});
  addEventListener('resize', move);
  room.addEventListener('change', fit);
  fit();
  /* pinning makes the page longer, so go back to the part the address asked for */
  if (location.hash.length > 1) document.getElementById(location.hash.slice(1))?.scrollIntoView({behavior: 'instant'});
}

/* ---- calculator */
if ($('sliders')) {
  const fmt = n => Math.round(n).toLocaleString('en-US'), usd = n => '$' + fmt(n);
  const F = {views: fmt, posts: fmt, price: n => '$' + n.toFixed(2), dl: n => n.toFixed(1) + '%', sub: n => n.toFixed(1) + '%'};
  const KEEP = .9, AFTER_FEE = .85; /* 10% of subscribers cancel a month; Apple keeps 15% */
  $('o-bars').innerHTML = '<i></i>'.repeat(12);
  function calc() {
    const v = {};
    for (const k in F) {
      const r = $('r-' + k); v[k] = +r.value;
      $('t-' + k).textContent = F[k](v[k]);
      r.style.setProperty('--f', (r.value - r.min) / (r.max - r.min) * 100 + '%');
    }
    const installs = v.views * v.posts * v.dl / 100, fresh = installs * v.sub / 100, net = v.price * AFTER_FEE;
    let subs = 0, year = 0; const hist = [];
    for (let m = 0; m < 12; m++) { subs = subs * KEEP + fresh; hist.push(subs); year += subs * net; }
    $('o-mrr').textContent = usd(subs * net);
    $('o-mrr').classList.toggle('long', subs * net >= 1e6);
    $('o-subs').textContent = fmt(subs); $('o-year').textContent = usd(year); $('o-inst').textContent = fmt(installs);
    [...$('o-bars').children].forEach((b, i) => { b.style.height = hist[i] / hist[11] * 100 + '%'; });
  }
  $('sliders').addEventListener('input', calc);
  $('sliders').addEventListener('submit', ev => ev.preventDefault());
  calc();
}

/* ---- choosing a time, until there is a Calendly link. It writes an email: nothing is booked until we answer */
if ($('cal')) {
  const cal = $('cal'), now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const say = (d, o) => d.toLocaleDateString('en-GB', o), long = {weekday: 'long', day: 'numeric', month: 'long'};
  const LAST = 3; let month = 0, day = null, slot = null;
  const button = (text, on, label) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = text; b.setAttribute('aria-pressed', on);
    if (label) b.setAttribute('aria-label', label);
    return b;
  };
  function drawMonth() {
    const first = new Date(today.getFullYear(), today.getMonth() + month, 1), box = $('cal-days');
    const count = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate();
    $('cal-month').textContent = say(first, {month: 'long', year: 'numeric'});
    $('cal-prev').disabled = month === 0; $('cal-next').disabled = month === LAST;
    box.replaceChildren(...Array.from({length: count}, (_, i) => {
      const d = new Date(first.getFullYear(), first.getMonth(), i + 1), b = button(i + 1, +d === +day, say(d, long));
      b.disabled = d <= today || d.getDay() % 6 === 0;
      b.addEventListener('click', () => { day = d; slot = null; drawMonth(); drawDay(); box.children[i].focus(); });
      return b;
    }));
    box.firstChild.style.gridColumnStart = (first.getDay() + 6) % 7 + 1;
  }
  function drawDay() {
    $('cal-day').textContent = day ? say(day, long) : 'Choose a day';
    $('cal-slots').replaceChildren(...(day ? ['10:00', '11:30', '14:00', '15:30', '17:00'] : []).map((t, i) => {
      const b = button(t, t === slot);
      b.addEventListener('click', () => { slot = t; drawDay(); $('cal-slots').children[i].focus(); });
      return b;
    }));
    $('cal-form').hidden = !slot;
    $('cal-sent').hidden = true;
  }
  $('cal-prev').addEventListener('click', () => { month--; drawMonth(); });
  $('cal-next').addEventListener('click', () => { month++; drawMonth(); });
  $('cal-form').addEventListener('submit', ev => {
    ev.preventDefault();
    const name = $('cal-name').value.trim(), link = $('cal-link').value.trim(), when = `${say(day, {...long, year: 'numeric'})} at ${slot}, UK time`;
    const body = `Hi,\n\nI’d like to book a call.\n\nTime: ${when}\nMy channel: ${link}\n\n${name}`;
    $('cal-sent').hidden = false;
    location.href = `mailto:${cal.dataset.email}?subject=${encodeURIComponent('Book a call: ' + when)}&body=${encodeURIComponent(body)}`;
  });
  drawMonth(); drawDay();
  cal.hidden = false;
}
