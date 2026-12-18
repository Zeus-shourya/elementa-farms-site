/* Elementa Farms — motion + interactions (no libraries). */
(() => {
  const doc = document.documentElement;
  doc.classList.remove('no-js');
  doc.classList.add('js');
  // Devices with animations turned off still get the motion; only parallax and 3D tilt are skipped there.
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };
  /* ---------- where the visitor came from: listing links carry ?utm_source=..., shown as "Found us on" in enquiries ---------- */
  const SOURCES = { gbp: 'Google listing', google: 'Google', bing: 'Bing', venuelook: 'VenueLook', spalba: 'Spalba', wedmegood: 'WedMeGood',
    weddingz: 'Weddingz', weddingwire: 'WeddingWire', cvent: 'Cvent', zomato: 'Zomato', swiggy: 'Swiggy Dineout', magicpin: 'magicpin',
    eazydiner: 'EazyDiner', makemytrip: 'MakeMyTrip', booking: 'Booking.com', tripcom: 'Trip.com', expedia: 'Expedia', cleartrip: 'Cleartrip',
    instagram: 'Instagram', facebook: 'Facebook' };
  try {
    const p = new URLSearchParams(location.search);
    const s = (p.get('utm_source') || p.get('src') || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 24);
    if (s && !sessionStorage.getItem('ef-src')) sessionStorage.setItem('ef-src', s);
  } catch (e) { /* storage blocked */ }
  window.EFsource = () => {
    let s = '';
    try { s = sessionStorage.getItem('ef-src') || ''; } catch (e) { /* storage blocked */ }
    return s ? (SOURCES[s] || s) : '';
  };
  window.EF = { store };

  /* ---------- header, progress, mobile bar ---------- */
  const head = $('.site-head'), prog = $('.progress'), mbar = $('.mbar');
  let ticking = false;
  const onScroll = () => {
    const y = scrollY, h = doc.scrollHeight - innerHeight;
    head && head.classList.toggle('scrolled', y > 20);
    prog && (prog.style.transform = `scaleX(${h > 0 ? y / h : 0})`);
    mbar && mbar.classList.toggle('show', y > 240);
    parallax();
    ticking = false;
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });

  /* ---------- mobile menu ---------- */
  const mnav = $('.mnav');
  $$('[data-menu-open]').forEach(b => b.addEventListener('click', () => { mnav.classList.add('open'); document.body.style.overflow = 'hidden'; }));
  $$('[data-menu-close]').forEach(b => b.addEventListener('click', () => { mnav.classList.remove('open'); document.body.style.overflow = ''; }));
  $$('.mnav nav a').forEach((a, i) => a.style.setProperty('--i', i));

  /* ---------- split text into words ---------- */
  $$('[data-split]').forEach(el => {
    let wi = 0;
    const walk = node => {
      [...node.childNodes].forEach(n => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
            const w = document.createElement('span'); w.className = 'w';
            const inner = document.createElement('span'); inner.textContent = part; inner.style.setProperty('--wi', wi++);
            w.appendChild(inner); frag.appendChild(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
      });
    };
    walk(el);
    el.classList.add('split');
  });

  /* ---------- stagger children ---------- */
  $$('[data-stagger]').forEach(p => [...p.children].forEach((c, i) => { if (!c.hasAttribute('data-reveal')) c.setAttribute('data-reveal', p.dataset.stagger || 'up'); c.style.setProperty('--i', i); }));

  /* ---------- svg draw lengths ---------- */
  $$('.draw').forEach(svg => $$('path, circle, line', svg).forEach(p => { try { p.style.setProperty('--len', Math.ceil(p.getTotalLength()) + 1); } catch (e) {} }));

  /* ---------- reveal on view ---------- */
  const revealEls = $$('[data-reveal], .split, .draw, .steps, [data-count]');
  if ('IntersectionObserver' in window) {
    // Chrome treats an element fully hidden by its own clip-path as not intersecting,
    // so "clip" reveals are triggered by watching their parent instead.
    const targets = new Map();
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      (targets.get(e.target) || []).forEach(el => { el.classList.add('in'); if (el.dataset.count) countUp(el); });
      io.unobserve(e.target);
    }), { threshold: .14, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach(el => {
      const t = /^clip/.test(el.dataset.reveal || '') ? el.parentElement : el;
      if (!targets.has(t)) { targets.set(t, []); io.observe(t); }
      targets.get(t).push(el);
    });
  } else {
    revealEls.forEach(el => { el.classList.add('in'); if (el.dataset.count) el.textContent = el.dataset.count + (el.dataset.suffix || ''); });
  }
  function countUp(el) {
    const end = parseFloat(el.dataset.count), suf = el.dataset.suffix || '', dur = 1600, t0 = performance.now();
    const step = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3); el.textContent = Math.round(end * e) + suf; if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }

  /* ---------- parallax ---------- */
  const px = $$('[data-parallax]');
  function parallax() {
    if (calm) return;
    const vh = innerHeight;
    px.forEach(el => {
      const box = el.parentElement, r = box.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      const s = parseFloat(el.dataset.parallax) || .12, max = box.offsetHeight * .07;
      const y = Math.max(-max, Math.min(max, ((r.top + r.height / 2) - vh / 2) * -s));
      el.style.transform = `translate3d(0, ${y.toFixed(1)}px, 0)`;
    });
  }

  /* ---------- hero slideshow ---------- */
  $$('.slides').forEach(box => {
    const figs = $$('figure', box), dots = $('.slide-cap', box.parentElement);
    if (figs.length < 2) return;
    let i = 0, timer;
    const btns = figs.map((_, k) => { const b = document.createElement('button'); b.setAttribute('aria-label', `Show photo ${k + 1}`); b.onclick = () => go(k, true); dots && dots.appendChild(b); return b; });
    const go = (k, user) => {
      figs[i].classList.remove('on'); btns[i].classList.remove('on');
      i = (k + figs.length) % figs.length;
      figs[i].classList.add('on'); btns[i].classList.add('on');
      if (user) { clearInterval(timer); timer = setInterval(() => go(i + 1), 5200); }
    };
    figs[0].classList.add('on'); btns[0].classList.add('on');
    timer = setInterval(() => go(i + 1), 5200);
  });

  /* ---------- falling leaves ---------- */
  $$('.leaves').forEach(box => {
    for (let k = 0; k < 9; k++) {
      const s = document.createElement('span');
      s.innerHTML = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M5 19c0-8 5-13 15-14-1 10-6 15-14 15Z" opacity=".85"/></svg>';
      s.style.left = (Math.random() * 100) + '%';
      s.style.animationDuration = (14 + Math.random() * 14) + 's';
      s.style.animationDelay = (-Math.random() * 20) + 's';
      const sz = 12 + Math.random() * 16; s.style.width = s.style.height = sz + 'px';
      box.appendChild(s);
    }
  });

  /* ---------- tilt + magnetic (pointer devices) ---------- */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    if (!calm) $$('[data-tilt]').forEach(el => {
      el.addEventListener('mousemove', e => {
        const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        el.style.transform = `perspective(900px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg) translateY(-4px)`;
      });
      el.addEventListener('mouseleave', () => { el.style.transform = ''; });
    });
    $$('.btn-gold, .btn-magnetic').forEach(b => {
      b.addEventListener('mousemove', e => { const r = b.getBoundingClientRect(); b.style.setProperty('--bx', ((e.clientX - r.left) / r.width - .5) * 10 + 'px'); b.style.setProperty('--by', ((e.clientY - r.top) / r.height - .5) * 8 + 'px'); });
      b.addEventListener('mouseleave', () => { b.style.setProperty('--bx', '0px'); b.style.setProperty('--by', '0px'); });
    });
  }

  /* ---------- horizontal scroller ---------- */
  $$('[data-scroller]').forEach(wrap => {
    const sc = $('.hscroll', wrap);
    const by = () => Math.min(sc.clientWidth * .8, 700);
    $$('[data-dir]', wrap).forEach(b => b.addEventListener('click', () => sc.scrollBy({ left: by() * +b.dataset.dir, behavior: 'smooth' })));
    let down = false, sx = 0, sl = 0, moved = false;
    sc.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = sc.scrollLeft; sc.classList.add('drag'); });
    addEventListener('pointerup', () => { down = false; sc.classList.remove('drag'); });
    sc.addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; sc.scrollLeft = sl - dx; });
    sc.addEventListener('click', e => { if (moved) { e.preventDefault(); e.stopPropagation(); } }, true);
  });

  /* ---------- reels: play only when visible ---------- */
  const vids = $$('video[data-auto]');
  if (vids.length && 'IntersectionObserver' in window) {
    const vio = new IntersectionObserver(es => es.forEach(e => {
      const v = e.target;
      if (e.isIntersecting) { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}); } else v.pause();
    }), { threshold: .25 });
    vids.forEach(v => vio.observe(v));
  }

  /* ---------- Instagram reels: one at a time with sound ---------- */
  $$('.ig-sound').forEach(b => b.addEventListener('click', () => {
    const v = b.parentElement.querySelector('video'), on = !b.classList.contains('on');
    $$('.ig-sound').forEach(x => { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); x.setAttribute('aria-label', 'Turn sound on'); x.parentElement.querySelector('video').muted = true; });
    if (!on) return;
    b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); b.setAttribute('aria-label', 'Turn sound off');
    if (!v.src) v.src = v.dataset.src;
    v.muted = false; v.play().catch(() => {});
  }));

  /* ---------- lazy map ---------- */
  $$('iframe[data-src]').forEach(f => {
    const o = new IntersectionObserver(es => { if (es[0].isIntersecting) { f.src = f.dataset.src; o.disconnect(); } }, { rootMargin: '300px' });
    o.observe(f);
  });

  /* ---------- gallery filters + lightbox ---------- */
  const gal = $('[data-gallery]');
  if (gal) {
    const figs = $$('figure', gal);
    $$('[data-filter]').forEach(b => b.addEventListener('click', () => {
      $$('[data-filter]').forEach(x => x.classList.toggle('on', x === b));
      const f = b.dataset.filter;
      figs.forEach(fg => fg.classList.toggle('hide', f !== 'all' && !fg.dataset.cat.split(' ').includes(f)));
    }));
  }
  const lb = $('.lightbox');
  if (lb) {
    const img = $('img', lb), cap = $('p', lb);
    let list = [], idx = 0;
    const show = k => { idx = (k + list.length) % list.length; const f = list[idx]; img.src = f.dataset.full; img.alt = f.querySelector('img').alt; cap.textContent = f.querySelector('img').alt; };
    $$('[data-lightbox] figure').forEach(f => f.addEventListener('click', () => {
      list = $$('figure', f.closest('[data-lightbox]')).filter(x => !x.classList.contains('hide'));
      show(list.indexOf(f)); lb.classList.add('open'); document.body.style.overflow = 'hidden';
    }));
    const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; };
    $('.lb-close', lb).onclick = close;
    $('.lb-prev', lb).onclick = () => show(idx - 1);
    $('.lb-next', lb).onclick = () => show(idx + 1);
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => { if (!lb.classList.contains('open')) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(idx - 1); if (e.key === 'ArrowRight') show(idx + 1); });
    let tx = 0; lb.addEventListener('touchstart', e => { tx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1)); });
  }

  /* ---------- quick booking bar -> /book/ ---------- */
  $$('[data-quick]').forEach(form => {
    const tabs = $$('.qtabs button', form), venue = $('[name=venue]', form), guests = $('[name=guests]', form), date = $('[name=date]', form);
    const today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
    if (date) { date.min = today.toISOString().slice(0, 10); }
    const opts = {
      stay: [['superdeluxe', 'Super Deluxe Room'], ['deluxe', 'Deluxe Room'], ['any', 'Help me choose']],
      dine: [['restaurant', 'Restaurant'], ['pdr', 'Private Dining Room'], ['club', 'Hypnosis Club']],
      celebrate: [['hall1', 'Banquet Hall 1'], ['hall2', 'Banquet Hall 2'], ['lawn', 'Lawn & outdoor'], ['rooftop', 'Rooftop'], ['unsure', 'Not sure yet']],
    };
    const gopts = { stay: [1, 2, 3, 4, 5, 6], dine: [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20], celebrate: [25, 50, 100, 200, 300, 500, 800, 1000] };
    let type = 'stay';
    const fill = () => {
      venue.innerHTML = opts[type].map(([v, t]) => `<option value="${v}">${t}</option>`).join('');
      guests.innerHTML = gopts[type].map(g => `<option value="${g}"${g === (type === 'celebrate' ? 200 : 2) ? ' selected' : ''}>${g}${type === 'celebrate' ? '+' : ''} ${g === 1 ? 'guest' : 'guests'}</option>`).join('');
      $('[data-venue-label]', form).textContent = type === 'stay' ? 'Room' : type === 'dine' ? 'Where' : 'Venue';
    };
    tabs.forEach(b => b.addEventListener('click', e => { e.preventDefault(); type = b.dataset.type; tabs.forEach(x => x.classList.toggle('on', x === b)); fill(); }));
    fill();
    form.addEventListener('submit', e => {
      e.preventDefault();
      const q = new URLSearchParams({ type, venue: venue.value, guests: guests.value });
      if (date.value) q.set('date', date.value);
      location.href = form.getAttribute('action') + '?' + q.toString();
    });
  });

  /* ---------- contact enquiry -> WhatsApp ---------- */
  $$('[data-enquiry]').forEach(form => form.addEventListener('submit', e => {
    e.preventDefault();
    let ok = true;
    $$('[required]', form).forEach(i => { const bad = !i.value.trim(); i.closest('.field').classList.toggle('err', bad); if (bad) ok = false; });
    const ph = $('[name=phone]', form);
    if (ph && ph.value && ph.value.replace(/\D/g, '').length < 10) { ph.closest('.field').classList.add('err'); ok = false; }
    if (!ok) return;
    const d = Object.fromEntries(new FormData(form));
    const msg = `Hello Elementa Farms! I have an enquiry.\n\n• About: ${d.topic}\n• Name: ${d.name}\n• Phone: ${d.phone}` + (d.email ? `\n• Email: ${d.email}` : '') + (d.date ? `\n• Preferred date: ${d.date}` : '') + (d.guests ? `\n• Guests: ${d.guests}` : '') + (window.EFsource() ? `\n• Found us on: ${window.EFsource()}` : '') + `\n\n${d.message}`;
    if (e.submitter && e.submitter.value === 'email') location.href = `mailto:sales@elementafarms.com?subject=${encodeURIComponent('Enquiry: ' + d.topic)}&body=${encodeURIComponent(msg)}`;
    else open(`https://wa.me/${/Banquet|Lawn/.test(d.topic) ? '919138740108' : '919138740110'}?text=${encodeURIComponent(msg)}`, '_blank', 'noopener');
    $('.sent', form).hidden = false;
  }));

  /* ---------- page fade-out on internal navigation ---------- */
  $$('a[href]').forEach(a => {
    const href = a.getAttribute('href');
    if (!href || href.startsWith('#') || a.target || /^(https?:|mailto:|tel:)/.test(href)) return;
    a.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault(); document.body.classList.add('leaving');
      setTimeout(() => { location.href = a.href; }, 220);
    });
  });
  addEventListener('pageshow', () => document.body.classList.remove('leaving'));

  onScroll();
})();
