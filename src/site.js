const $ = id => document.getElementById(id);
const still = matchMedia('(prefers-reduced-motion: reduce)');

/* ---- phone menu: close it after choosing a link or tapping elsewhere */
for (const menu of document.querySelectorAll('.menu')) {
  document.addEventListener('click', ev => { if (menu.open && (ev.target.closest('.menu a') || !menu.contains(ev.target))) menu.open = false; });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && menu.open) { menu.open = false; menu.firstElementChild.focus(); } });
}

/* ---- our apps: an endless row of phones. Moves by itself until someone touches it */
if ($('stage')) {
  const stage = $('stage'), phones = [...document.querySelectorAll('.phone')], texts = [...document.querySelectorAll('.case')], tabs = [...document.querySelectorAll('.tabs button')];
  const n = phones.length, two = x => String(x).padStart(2, '0'), mod = x => (x % n + n) % n;
  const away = (i, from) => mod(i - from + n / 2) - n / 2; /* how far phone i is from the front, the short way round */
  let at = 0, pos = 0, frame = 0, step = 1, held = false, over = false, seen = false;
  function measure() {
    const w = phones[0].offsetWidth;
    /* the second phone out always runs off the edge, so the row looks like it goes on */
    step = Math.max(w * 1.02, (stage.clientWidth / 2 - w * .12) / 2);
    stage.classList.add('live'); paint();
  }
  function paint() {
    phones.forEach((p, i) => {
      const r = away(i, pos), d = Math.abs(r), turn = -Math.sign(r) * (Math.min(d, 1) * 13 + Math.max(0, d - 1) * 5);
      p.style.transform = `translateX(${r * step}px) perspective(1500px) rotateY(${turn}deg) scale(${1 - Math.min(d, 1) * .1 - Math.max(0, d - 1) * .06})`;
      p.style.zIndex = 100 - Math.round(d * 10);
      p.style.setProperty('--dim', Math.min(.6, d * .32));
      p.style.opacity = Math.min(1, Math.max(0, (n / 2 - d) * 2.5)); /* invisible while it goes round the back */
    });
  }
  function glide() {
    cancelAnimationFrame(frame);
    if (still.matches) { pos = at; paint(); return; }
    const from = pos, start = performance.now(), ms = 750;
    const go = now => {
      const t = Math.min(1, Math.max(0, (now - start) / ms));
      pos = from + (at - from) * (1 - (1 - t) ** 4); paint();
      if (t < 1) frame = requestAnimationFrame(go);
    };
    frame = requestAnimationFrame(go);
  }
  function show(to) {
    at = to; const front = mod(at);
    phones.forEach((p, i) => {
      p.classList.toggle('on', i === front);
      p.tabIndex = i === front ? 0 : -1; /* the names below do the same for the keyboard */
      p.setAttribute('aria-label', i === front ? `Open ${p.dataset.name} on the App Store` : `Show ${p.dataset.name}`);
    });
    texts.forEach((t, i) => t.classList.toggle('on', i === front));
    tabs.forEach((t, i) => t.setAttribute('aria-pressed', i === front));
    $('case-n').textContent = `${two(front + 1)} / ${two(n)}`;
    glide();
  }
  const pick = i => { held = true; show(at + away(i, at)); };
  const move = by => { held = true; show(at + by); };
  /* drag or swipe */
  let x0 = null, p0 = 0, dragged = false;
  stage.addEventListener('pointerdown', ev => { if (ev.button || !ev.isPrimary) return; x0 = ev.clientX; p0 = pos; dragged = false; });
  addEventListener('pointermove', ev => {
    if (x0 === null || !ev.isPrimary) return;
    const dx = ev.clientX - x0;
    if (!dragged && Math.abs(dx) < 6) return;
    if (!dragged) { dragged = held = true; cancelAnimationFrame(frame); stage.classList.add('drag'); }
    pos = p0 - dx / step; paint();
  });
  const drop = ev => {
    if (x0 === null || !ev.isPrimary) return;
    const dx = ev.clientX - x0; x0 = null; stage.classList.remove('drag');
    if (dragged) show(ev.type === 'pointercancel' || Math.abs(dx) < 40 ? Math.round(pos) : Math.round(pos - Math.sign(dx) * .35));
  };
  addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  phones.forEach((p, i) => p.addEventListener('click', () => {
    if (dragged) { dragged = false; return; }
    i === mod(at) ? window.open(p.dataset.url, '_blank', 'noopener') : pick(i);
  }));
  tabs.forEach((t, i) => t.addEventListener('click', () => pick(i)));
  $('case-prev').addEventListener('click', () => move(-1));
  $('case-next').addEventListener('click', () => move(1));
  const box = $('cases');
  box.addEventListener('pointerenter', ev => { over = ev.pointerType === 'mouse'; });
  box.addEventListener('pointerleave', () => { over = false; });
  box.addEventListener('focusin', () => { held = true; });
  new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; }, {threshold: .5}).observe(stage);
  setInterval(() => { if (seen && !held && !over && !still.matches && !document.hidden) show(at + 1); }, 5000);
  show(0);
  /* Safari can get here before the stylesheet does, so measure on every change of size and once all is loaded */
  const sizes = new ResizeObserver(measure); sizes.observe(stage); sizes.observe(phones[0]);
  document.readyState === 'complete' ? measure() : addEventListener('load', measure);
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
