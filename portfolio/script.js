(() => {
  const root = document.documentElement;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (n, a, b) => Math.max(a, Math.min(b, n));

  /* A value you can drag, throw and catch again. It keeps your speed when you let go. */
  function rail({ el, start, last, unit, paint, settle, skip, locked, one }) {
    const o = { p: start, v: 0, target: start, raf: 0, moved: false };
    let drag = null, hist = [], from = start;

    function spring(target, damping = 1) {
      o.target = target;
      settle(target);
      cancelAnimationFrame(o.raf);
      if (calm.matches) { o.p = target; o.v = 0; paint(o.p); return; }
      const k = (2 * Math.PI / 0.42) ** 2, c = 4 * Math.PI * damping / 0.42;
      let then = performance.now();
      const step = (now) => {
        const h = Math.min(0.032, (now - then) / 1000) / 4;
        then = now;
        for (let i = 0; i < 4; i++) { o.v += (-k * (o.p - target) - c * o.v) * h; o.p += o.v * h; }
        if (Math.abs(o.p - target) < 0.0005 && Math.abs(o.v) < 0.005) { o.p = target; o.v = 0; paint(o.p); return; }
        paint(o.p);
        o.raf = requestAnimationFrame(step);
      };
      o.raf = requestAnimationFrame(step);
    }
    o.to = (i) => spring(clamp(i, 0, last));

    el.addEventListener('pointerdown', (e) => {
      if (e.button > 0 || e.target.closest(skip)) return;
      drag = { x: e.clientX, live: false };
      from = o.target;
      hist = [[e.timeStamp, e.clientX]];
    });
    el.addEventListener('pointermove', (e) => {
      if (!drag || locked()) return;
      if (!drag.live) {
        if (Math.abs(e.clientX - drag.x) < 8) return;
        cancelAnimationFrame(o.raf);
        o.v = 0; o.moved = true;
        drag = { x: e.clientX, p: o.p, live: true };
        el.setPointerCapture(e.pointerId);
        el.classList.add('held');
        return;
      }
      const soft = (n) => n * 0.275 / (1 + 0.55 * n);
      let p = drag.p - (e.clientX - drag.x) / unit();
      if (p < 0) p = -soft(-p);
      if (p > last) p = last + soft(p - last);
      o.p = p;
      paint(p);
      hist.push([e.timeStamp, e.clientX]);
      hist = hist.filter((h) => e.timeStamp - h[0] < 90);
    });
    const release = (e) => {
      const d = drag;
      drag = null;
      setTimeout(() => { o.moved = false; });
      if (!d || !d.live) return;
      el.classList.remove('held');
      const a = hist[0], b = hist[hist.length - 1], dt = b[0] - a[0];
      o.v = e.timeStamp - b[0] < 80 && dt > 0 ? -(b[1] - a[1]) / dt * 1000 / unit() : 0;
      let next = Math.round(o.p + o.v * 0.499);
      if (one) next = clamp(next, from - 1, from + 1);
      spring(clamp(next, 0, last), Math.abs(o.v) > 0.4 ? 0.82 : 1);
    };
    el.addEventListener('pointerup', release);
    el.addEventListener('pointercancel', release);
    el.addEventListener('dragstart', (e) => e.preventDefault());
    return o;
  }

  /* Phone menu */
  const menu = document.querySelector('.menu'), links = document.querySelector('.links');
  const setMenu = (open) => {
    links.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', open);
    menu.textContent = open ? 'Close' : 'Menu';
  };
  menu.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  links.addEventListener('click', () => setMenu(false));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && links.classList.contains('open')) { setMenu(false); menu.focus(); }
  });
  document.addEventListener('click', (e) => { if (!e.target.closest('.nav')) setMenu(false); });

  /* Walls: the project slides, the headline stays put */
  const stage = document.querySelector('.walls'), track = stage.querySelector('.track');
  const walls = [...track.children], arrows = stage.querySelectorAll('.round');
  const title = walls[0].querySelector('.title');
  walls.slice(1).forEach((w) => {
    const t = document.createElement('div'), d = document.createElement('div');
    t.className = 'title'; t.setAttribute('aria-hidden', 'true');
    d.innerHTML = title.firstElementChild.innerHTML;
    t.append(d);
    w.prepend(t);
  });
  const titles = walls.map((w) => w.querySelector('.title'));
  track.scrollLeft = 0;
  const paintWalls = (p) => {
    track.style.transform = `translateX(${-p * 100}%)`;
    titles.forEach((t, i) => { t.style.transform = `translateX(${(p - i) * 100}%)`; });
  };
  const count = stage.querySelector('.count');
  const wallAt = (i) => {
    count.textContent = `${i + 1} of ${walls.length}`;
    [i - 1, i + 1, i + 2].forEach((n) => { const a = walls[n] && walls[n].querySelector('.art'); if (a) a.loading = 'eager'; });
    walls.forEach((w, n) => { w.querySelector('.about-it').inert = n !== i; });
    arrows[0].disabled = i === 0;
    arrows[1].disabled = i === walls.length - 1;
  };
  const w = rail({ el: stage, start: 0, last: walls.length - 1, unit: () => stage.clientWidth, paint: paintWalls, settle: wallAt, skip: 'a,button', locked: () => false, one: true });
  arrows[0].addEventListener('click', () => w.to(w.target - 1));
  arrows[1].addEventListener('click', () => w.to(w.target + 1));
  stage.addEventListener('keydown', (e) => {
    const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (d) { e.preventDefault(); w.to(w.target + d); }
  });
  paintWalls(0);
  wallAt(0);

  /* Doors: one opens as another closes */
  const strip = document.querySelector('.doors');
  const doors = [...strip.children].map((k) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.setAttribute('aria-label', 'Open: ' + k.querySelector('.name').textContent);
    k.append(btn);
    return { k, btn, inner: k.querySelector('.inner'), pic: k.querySelector('.pic'), say: k.querySelector('.say') };
  });
  let span = 600, tall = false;
  const paintDoors = (p) => {
    const W = strip.clientWidth, H = strip.clientHeight, g = 12, n = doors.length;
    tall = W < 840;
    const L = tall ? H : W, c = tall ? 64 : W * 0.072, O = L - (n - 1) * (c + g);
    span = O - c;
    let at = 0;
    doors.forEach((d, i) => {
      const open = Math.max(0, 1 - Math.abs(i - p)), s = c + (O - c) * open, cut = (O - s) / 2, st = d.k.style;
      st.width = (tall ? W : O) + 'px';
      st.height = (tall ? O : H) + 'px';
      st.transform = tall ? `translate(0,${at - cut}px)` : `translate(${at - cut}px,0)`;
      st.clipPath = tall ? `inset(${cut}px 0 round 20px)` : `inset(0 ${cut}px round 26px)`;
      const half = tall ? d.pic.offsetHeight / 2 : d.pic.offsetWidth / 2;
      const shift = (O / 2 - clamp(half, c / 2, O - c / 2)) * (1 - open);
      d.inner.style.transform = tall ? `translate(0,${shift}px)` : `translate(${shift}px,0)`;
      const seen = Math.max(0, (open - 0.55) / 0.45);
      d.say.style.opacity = seen;
      d.say.style.visibility = seen > 0 ? 'visible' : 'hidden';
      d.btn.style.inset = tall ? `${cut}px 0` : `0 ${cut}px`;
      d.btn.style.visibility = open > 0.98 ? 'hidden' : 'visible';
      at += s + g;
    });
  };
  const d = rail({ el: strip, start: 1, last: doors.length - 1, unit: () => span, paint: paintDoors, settle: () => {}, skip: 'a', locked: () => tall });
  doors.forEach((x, i) => x.btn.addEventListener('click', () => {
    if (d.moved) return;
    d.to(i);
    const link = x.say.querySelector('a');
    if (x.btn.matches(':focus-visible')) setTimeout(() => link.focus({ preventScroll: true }), 450);
  }));
  new ResizeObserver(() => paintDoors(d.p)).observe(strip);
  paintDoors(1);

  /* Websites: show the rest */
  const sites = document.querySelector('#sites'), more = document.querySelector('.more'), extra = sites.querySelectorAll('.extra');
  more.textContent = `View ${extra.length} more`;
  more.addEventListener('click', () => {
    const open = sites.classList.toggle('all');
    more.setAttribute('aria-expanded', open);
    more.textContent = open ? 'Show fewer' : `View ${extra.length} more`;
    if (open) { if (more.matches(':focus-visible')) sites.querySelector('a.extra').focus({ preventScroll: true }); }
    else more.scrollIntoView({ block: 'center', behavior: 'instant' });
  });

  /* Ad account tabs */
  const tabs = [...document.querySelectorAll('.tabs button')], panels = [...document.querySelectorAll('.panel')];
  const pick = (i, focus) => {
    tabs.forEach((t, n) => { t.setAttribute('aria-selected', n === i); t.tabIndex = n === i ? 0 : -1; panels[n].hidden = n !== i; });
    if (focus) tabs[i].focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(i));
    t.addEventListener('keydown', (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (step) { e.preventDefault(); pick((i + step + tabs.length) % tabs.length, true); }
    });
  });
  pick(0);
  panels.forEach((p) => {
    const cases = [...p.querySelectorAll('.case')], [back, next] = p.querySelectorAll('.round'), n = p.querySelector('.count');
    let at = 0;
    const show = (i) => {
      at = i;
      cases.forEach((c, k) => { c.hidden = k !== i; });
      n.textContent = `${i + 1} of ${cases.length}`;
      back.disabled = i === 0;
      next.disabled = i === cases.length - 1;
    };
    back.addEventListener('click', () => show(at - 1));
    next.addEventListener('click', () => show(at + 1));
    show(0);
  });

  /* Logo size */
  const size = document.querySelector('.size input'), out = document.querySelector('.size output'), logos = document.querySelector('.logos');
  size.addEventListener('input', () => { logos.style.setProperty('--s', size.value / 100); out.textContent = size.value + '%'; });

  root.classList.add('ready');
})();
