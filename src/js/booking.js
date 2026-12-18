/* Elementa Farms booking wizard: choose -> date & guests -> details -> send on WhatsApp / email.
   Runs fully in the browser; the request reaches the team as a pre-filled WhatsApp message or email. */
(() => {
  const app = document.getElementById('booking');
  if (!app) return;
  const $ = (s, el = app) => el.querySelector(s);
  const $$ = (s, el = app) => [...el.querySelectorAll(s)];
  // Rooms and Dine In go to Reception, celebrations to the banquet team
  const WA = { stay: '919138740110', dine: '919138740110', celebrate: '919138740108' }, MAIL = 'sales@elementafarms.com';
  const store = (window.EF && window.EF.store) || { get: () => null, set: () => {} };

  const TYPE = { stay: 'Room stay', dine: 'Dine In table', celebrate: 'Celebration / event' };
  const ICON = { stay: '🛏', dine: '🍽', celebrate: '💍' };
  const VENUE = {
    superdeluxe: 'Super Deluxe Room', deluxe: 'Deluxe Room', any: 'Any room (help me choose)',
    restaurant: 'Restaurant', pdr: 'Private Dining Room', club: 'Hypnosis Club',
    hall1: 'Banquet Hall 1', hall2: 'Banquet Hall 2', lawn: 'Lawn & outdoor', rooftop: 'Rooftop',
    celebration: 'Celebration space', unsure: 'Not sure yet',
  };
  const VALID = { stay: ['superdeluxe', 'deluxe', 'any'], dine: ['restaurant', 'pdr', 'club'], celebrate: ['hall1', 'hall2', 'lawn', 'rooftop', 'pdr', 'celebration', 'unsure'] };
  const DEF_VENUE = { stay: 'any', dine: 'restaurant', celebrate: 'unsure' };
  const IMG = { stay: 'room-1', dine: 'courtyard-dining', celebrate: 'hall', superdeluxe: 'room-1', deluxe: 'room-tv', hall1: 'hall', hall2: 'hall-upper', lawn: 'lawn', restaurant: 'courtyard-dining', rooftop: 'rooftop', club: 'club' };
  const SLOTS = {
    day: ['12:30 PM', '1:30 PM', '2:30 PM', '4:00 PM', '6:00 PM', '7:00 PM', '8:00 PM', '9:00 PM', '10:00 PM'],
    club: ['8:00 PM', '9:00 PM', '10:00 PM', '11:00 PM'],
  };

  const S = { type: null, venue: null, occasion: null, date: null, end: null, time: null, session: null,
    adults: 2, children: 0, rooms: 1, people: 2, guests: 200, name: '', phone: '', email: '', notes: '', id: '' };
  let step = 1;

  /* ---------- helpers ---------- */
  const today = (() => { const d = new Date(); d.setHours(0, 0, 0, 0); return d; })();
  const fmt = d => d.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
  const same = (a, b) => a && b && a.getTime() === b.getTime();
  const nights = () => (S.date && S.end ? Math.round((S.end - S.date) / 864e5) : 0);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parseISO = s => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); if (!m) return null; const d = new Date(+m[1], +m[2] - 1, +m[3]); return isNaN(d) ? null : d; };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const cleanPhone = p => { let d = p.replace(/\D/g, ''); if (d.length === 12 && d.startsWith('91')) d = d.slice(2); if (d.length === 11 && d.startsWith('0')) d = d.slice(1); return d; };

  /* ---------- step 1: type + options ---------- */
  function setType(t, keepVenue) {
    S.type = t;
    $$('.tile').forEach(b => { const on = b.dataset.type === t; b.classList.toggle('on', on); b.setAttribute('aria-checked', on); });
    $$('.sub').forEach(s => s.classList.toggle('on', s.dataset.for === t));
    if (!keepVenue || !VALID[t].includes(S.venue)) S.venue = DEF_VENUE[t];
    if (t !== 'celebrate') S.occasion = null;
    S.time = null;
    syncOpts(); buildSlots(); applyOnly(); renderCal(); summary(); err(1, '');
  }
  $$('.tile').forEach(b => b.addEventListener('click', () => setType(b.dataset.type)));
  $$('.opts').forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const name = g.dataset.name;
    S[name] = S[name] === b.dataset.v && name !== 'venue' ? null : b.dataset.v;
    if (name === 'venue' && S.type === 'dine') { S.time = null; buildSlots(); }
    syncOpts(); summary(); err(2, '');
  }));
  function syncOpts() {
    $$('.opts').forEach(g => { const name = g.dataset.name; $$('button', g).forEach(b => b.classList.toggle('on', S[name] === b.dataset.v)); });
  }
  function applyOnly() {
    $$('[data-only]').forEach(el => { el.hidden = !el.dataset.only.split(' ').includes(S.type); });
    const t = $('[data-when-title]');
    t.textContent = S.type === 'stay' ? 'Choose your check-in and check-out' : S.type === 'celebrate' ? 'When is the big day?' : 'Pick a date and time';
  }
  function buildSlots() {
    const box = $('.slots');
    const list = S.venue === 'club' ? SLOTS.club : SLOTS.day;
    box.innerHTML = list.map(t => `<button type="button" data-v="${t}">${t}</button>`).join('');
    syncOpts();
  }

  /* ---------- step 2: calendar ---------- */
  let view = new Date(today.getFullYear(), today.getMonth(), 1);
  const maxDate = new Date(today.getFullYear() + 1, today.getMonth() + 6, 0);
  function renderCal() {
    const grid = $('[data-cal-grid]');
    $('[data-cal-title]').textContent = view.toLocaleDateString('en-IN', { month: 'long', year: 'numeric' });
    const first = (view.getDay() + 6) % 7; // Monday first
    const days = new Date(view.getFullYear(), view.getMonth() + 1, 0).getDate();
    let h = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(d => `<span class="dow">${d}</span>`).join('');
    for (let i = 0; i < first; i++) h += '<span></span>';
    for (let d = 1; d <= days; d++) {
      const dt = new Date(view.getFullYear(), view.getMonth(), d);
      const past = dt < today || dt > maxDate;
      const cls = ['day'];
      if (same(dt, today)) cls.push('today');
      if (same(dt, S.date)) cls.push('sel', 'start');
      if (S.type === 'stay' && same(dt, S.end)) cls.push('sel', 'end');
      if (S.type === 'stay' && S.date && S.end && dt > S.date && dt < S.end) cls.push('range');
      if (S.type === 'celebrate' && [11, 0, 1].includes(dt.getMonth()) && !past) cls.push('season');
      const wk = dt.getDay(); if (wk === 0 || wk === 6) cls.push('wkend');
      h += `<button type="button" class="${cls.join(' ')}" data-d="${iso(dt)}" ${past ? 'disabled' : ''} aria-label="${fmt(dt)}">${d}</button>`;
    }
    grid.innerHTML = h;
    $('[data-cal="-1"]').disabled = view <= new Date(today.getFullYear(), today.getMonth(), 1);
    $('[data-cal="1"]').disabled = new Date(view.getFullYear(), view.getMonth() + 1, 1) > maxDate;
    hint();
  }
  function hint() {
    const el = $('[data-cal-hint]');
    if (S.type === 'stay') el.textContent = !S.date ? 'Select your check-in date.' : !S.end ? 'Now select your check-out date.' : `${nights()} night${nights() > 1 ? 's' : ''}: ${fmt(S.date)} → ${fmt(S.end)}`;
    else if (S.type === 'celebrate') el.innerHTML = S.date ? `Selected: <b>${fmt(S.date)}</b>` : '<i class="dot"></i> Banquet bookings are open for December, January and February.';
    else el.innerHTML = S.date ? `Selected: <b>${fmt(S.date)}</b>` : 'Select a date.';
  }
  $$('[data-cal]').forEach(b => b.addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() + +b.dataset.cal, 1); renderCal(); }));
  $('[data-cal-grid]').addEventListener('click', e => {
    const b = e.target.closest('button.day'); if (!b || b.disabled) return;
    const d = parseISO(b.dataset.d);
    if (S.type === 'stay') {
      if (!S.date || S.end || d <= S.date) { S.date = d; S.end = null; }
      else S.end = d;
    } else S.date = d;
    renderCal(); summary(); err(2, '');
  });

  /* guests */
  const LIM = { adults: [1, 20], children: [0, 10], rooms: [1, 10], people: [1, 40] };
  $$('.qty').forEach(q => q.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const k = q.dataset.q, [lo, hi] = LIM[k];
    S[k] = Math.min(hi, Math.max(lo, S[k] + +b.dataset.d));
    $('output', q).textContent = S[k];
    q.classList.remove('bump'); void q.offsetWidth; q.classList.add('bump');
    summary();
  }));
  const range = $('[data-range]');
  const paintRange = () => { range.style.setProperty('--p', ((S.guests - range.min) / (range.max - range.min) * 100) + '%'); $('[data-guests-out]').textContent = S.guests >= 1200 ? '1200+' : S.guests; };
  range.addEventListener('input', () => { S.guests = +range.value; paintRange(); summary(); });

  /* ---------- step 3: details ---------- */
  const F = { name: $('#b-name'), phone: $('#b-phone'), email: $('#b-email'), notes: $('#b-notes') };
  const remember = $('[name=remember]');
  try { const saved = JSON.parse(store.get('ef-details') || 'null'); if (saved) { F.name.value = saved.name || ''; F.phone.value = saved.phone || ''; F.email.value = saved.email || ''; } } catch (e) { /* ignore */ }
  Object.entries(F).forEach(([k, el]) => el.addEventListener('input', () => { S[k] = el.value.trim(); el.closest('.field').classList.remove('err'); $('.msg', el.closest('.field')) && ($('.msg', el.closest('.field')).textContent = ''); summary(); }));

  /* ---------- validation + navigation ---------- */
  function err(n, msg) { const el = $(`[data-err="${n}"]`); if (el) el.textContent = msg; }
  function fieldErr(el, msg) { el.closest('.field').classList.add('err'); $('.msg', el.closest('.field')).textContent = msg; }
  function validate(n) {
    if (n === 1 && !S.type) { err(1, 'Please choose what you would like to book.'); return false; }
    if (n === 2) {
      if (!S.date) { err(2, S.type === 'stay' ? 'Please choose your check-in date.' : 'Please choose a date.'); return false; }
      if (S.type === 'stay' && !S.end) { S.end = new Date(S.date.getTime() + 864e5); renderCal(); }
      if (S.type === 'dine' && !S.time) { err(2, 'Please choose a time.'); return false; }
    }
    if (n === 3) {
      Object.entries(F).forEach(([k, el]) => { S[k] = el.value.trim(); });
      let ok = true;
      if (S.name.length < 2) { fieldErr(F.name, 'Please enter your name.'); ok = false; }
      if (cleanPhone(S.phone).length !== 10) { fieldErr(F.phone, 'Please enter a 10-digit mobile number.'); ok = false; }
      if (S.email && !/^\S+@\S+\.\S+$/.test(S.email)) { F.email.closest('.field').classList.add('err'); ok = false; }
      if (!ok) return false;
      if (remember.checked) store.set('ef-details', JSON.stringify({ name: S.name, phone: S.phone, email: S.email }));
    }
    return true;
  }
  function go(n) {
    step = n;
    $$('.bstep').forEach(s => s.classList.toggle('on', +s.dataset.step === n));
    $$('.stepper li').forEach((li, i) => { li.classList.toggle('on', i + 1 === n); li.classList.toggle('done', i + 1 < n); });
    $('[data-back]').style.visibility = n === 1 ? 'hidden' : 'visible';
    $('[data-next]').hidden = n === 4;
    $('.bk-nav').hidden = n === 4 && !$('.done').hidden;
    if (n === 4) ticket();
    const top = app.getBoundingClientRect().top + scrollY - 90;
    if (scrollY > top) scrollTo({ top, behavior: 'smooth' });
  }
  $('[data-next]').addEventListener('click', () => { if (validate(step)) go(step + 1); });
  $('[data-back]').addEventListener('click', () => go(Math.max(1, step - 1)));
  $$('.stepper li').forEach((li, i) => li.addEventListener('click', () => { if (i + 1 < step) go(i + 1); }));

  /* ---------- summary + ticket ---------- */
  function lines() {
    const L = [];
    if (!S.type) return L;
    L.push(['Booking', `${ICON[S.type]} ${TYPE[S.type]}`]);
    if (S.type === 'celebrate' && S.occasion) L.push(['Occasion', S.occasion]);
    if (S.venue) L.push([S.type === 'stay' ? 'Room' : 'Venue', VENUE[S.venue]]);
    if (S.type === 'stay') {
      if (S.date) L.push(['Check-in', fmt(S.date)]);
      if (S.end) L.push(['Check-out', `${fmt(S.end)} (${nights()} night${nights() > 1 ? 's' : ''})`]);
      L.push(['Guests', `${S.adults} adult${S.adults > 1 ? 's' : ''}${S.children ? `, ${S.children} child${S.children > 1 ? 'ren' : ''}` : ''} · ${S.rooms} room${S.rooms > 1 ? 's' : ''}`]);
    } else {
      if (S.date) L.push(['Date', fmt(S.date)]);
      if (S.time) L.push(['Time', S.time]);
      if (S.session) L.push(['Session', S.session]);
      L.push(['Guests', S.type === 'celebrate' ? `About ${S.guests >= 1200 ? '1200+' : S.guests}` : `${S.people} ${S.people > 1 ? 'people' : 'person'}`]);
    }
    return L;
  }
  function summary() {
    const L = lines();
    $('[data-sum]', document).innerHTML = L.length ? L.map(([k, v]) => `<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join('') + (S.name ? `<div><dt>Name</dt><dd>${esc(S.name)}</dd></div>` : '') : '<div><dt>Booking</dt><dd>Choose an option</dd></div>';
    const img = document.querySelector('[data-side-img]');
    const key = IMG[S.venue] || IMG[S.type] || 'portico';
    const src = img.src.replace(/[^/]+$/, `${key}-m.jpg`);
    if (img.src !== src) { img.classList.add('swap'); setTimeout(() => { img.src = src; img.classList.remove('swap'); }, 220); }
  }
  function message() {
    const L = lines();
    let m = `Hello Elementa Farms! I'd like to make a booking request.\n\n` + L.map(([k, v]) => `• ${k}: ${v.replace(/^[^\w\d]+\s/, '')}`).join('\n');
    m += `\n\n• Name: ${S.name}\n• Mobile: ${S.phone}` + (S.email ? `\n• Email: ${S.email}` : '') + (S.notes ? `\n• Notes: ${S.notes}` : '') + (window.EFsource && window.EFsource() ? `\n• Found us on: ${window.EFsource()}` : '') + `\n\nRequest ID: ${S.id}`;
    return m;
  }
  function ticket() {
    if (!S.id) S.id = 'EF-' + Date.now().toString(36).slice(-5).toUpperCase();
    const L = lines();
    $('[data-ticket]').innerHTML = `<div class="t-head"><span>Booking request</span><b>${S.id}</b></div>` +
      L.map(([k, v]) => `<div class="t-row"><span>${k}</span><b>${esc(v)}</b></div>`).join('') +
      `<div class="t-cut"></div><div class="t-row"><span>Name</span><b>${esc(S.name)}</b></div><div class="t-row"><span>Mobile</span><b>${esc(S.phone)}</b></div>` +
      (S.email ? `<div class="t-row"><span>Email</span><b>${esc(S.email)}</b></div>` : '') + (S.notes ? `<div class="t-row"><span>Notes</span><b>${esc(S.notes)}</b></div>` : '');
    const msg = message();
    $('[data-send="wa"]').href = `https://wa.me/${WA[S.type] || WA.stay}?text=${encodeURIComponent(msg)}`;
    $('[data-send="email"]').href = `mailto:${MAIL}?subject=${encodeURIComponent(`Booking request ${S.id}: ${TYPE[S.type]}`)}&body=${encodeURIComponent(msg)}`;
  }
  $$('[data-send]').forEach(a => a.addEventListener('click', () => setTimeout(done, 350)));
  function done() {
    $('.review').hidden = true; $('.done').hidden = false; $('.bk-nav').hidden = true;
    $$('.stepper li').forEach(li => { li.classList.remove('on'); li.classList.add('done'); });
    confetti($('.done'));
  }
  $('[data-again]').addEventListener('click', () => {
    Object.assign(S, { type: null, venue: null, occasion: null, date: null, end: null, time: null, session: null, notes: '', id: '' });
    F.notes.value = '';
    $$('.tile').forEach(b => b.classList.remove('on')); $$('.sub').forEach(s => s.classList.remove('on'));
    $('.review').hidden = false; $('.done').hidden = true; $('.bk-nav').hidden = false;
    go(1); summary();
  });
  function confetti(box) {
    const colors = ['#BC8C43', '#D8B26D', '#4E7F33', '#7BAA58', '#E9A6A0', '#F4E5C6'];
    for (let i = 0; i < 70; i++) {
      const c = document.createElement('i'); c.className = 'confetti';
      c.style.left = Math.random() * 100 + '%'; c.style.background = colors[i % colors.length];
      c.style.animationDelay = Math.random() * .4 + 's'; c.style.animationDuration = 1.6 + Math.random() * 1.4 + 's';
      c.style.setProperty('--x', (Math.random() * 160 - 80) + 'px'); c.style.setProperty('--r', (Math.random() * 720 - 360) + 'deg');
      box.appendChild(c); setTimeout(() => c.remove(), 3600);
    }
  }

  /* ---------- prefill from the URL (quick booking bar, page buttons) ---------- */
  const q = new URLSearchParams(location.search);
  let t = q.get('type'), v = q.get('venue');
  // older links: café (now Dine In) and the old room names
  if (t === 'cafe' || v === 'cafe') { t = 'dine'; v = 'restaurant'; }
  v = { suite: 'superdeluxe', sage: 'deluxe' }[v] || v;
  if (TYPE[t]) {
    setType(t);
    if (v && VALID[t].includes(v)) { S.venue = v; syncOpts(); buildSlots(); }
    const d = parseISO(q.get('date'));
    if (d && d >= today) { S.date = d; view = new Date(d.getFullYear(), d.getMonth(), 1); }
    const g = parseInt(q.get('guests'), 10);
    if (g > 0) {
      if (t === 'stay') S.adults = Math.min(20, g); else if (t === 'celebrate') S.guests = Math.min(1200, Math.max(20, g)); else S.people = Math.min(40, g);
    }
  }
  $$('.qty').forEach(qq => { $('output', qq).textContent = S[qq.dataset.q]; });
  range.value = S.guests; paintRange();
  applyOnly(); renderCal(); summary(); go(1);
})();
