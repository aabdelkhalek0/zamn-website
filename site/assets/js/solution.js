/* Zamn solution pages: theme, menus, learner journey, AI typing. No dependencies. */
(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const darkQuery = matchMedia('(prefers-color-scheme: dark)');
  const fmt = (n) => Math.round(n).toLocaleString('en-US');

  /* ---------- Theme (same behavior as the homepage) ---------- */
  const themeBtn = $('.theme-toggle');
  const effectiveTheme = () => root.dataset.theme || (darkQuery.matches ? 'dark' : 'light');
  const syncThemeMeta = () => themeBtn?.setAttribute('aria-label', effectiveTheme() === 'dark' ? 'التبديل إلى الوضع الفاتح' : 'التبديل إلى الوضع الداكن');
  themeBtn?.addEventListener('click', () => {
    const next = effectiveTheme() === 'dark' ? 'light' : 'dark';
    const system = darkQuery.matches ? 'dark' : 'light';
    if (next === system) { delete root.dataset.theme; try { localStorage.removeItem('zamn-theme'); } catch (e) {} }
    else { root.dataset.theme = next; try { localStorage.setItem('zamn-theme', next); } catch (e) {} }
    syncThemeMeta();
  });
  darkQuery.addEventListener('change', syncThemeMeta);
  syncThemeMeta();

  /* ---------- Nav menus ---------- */
  const nav = $('#nav');
  const menus = $$('.nav-menu-btn').map((btn) => ({ btn, panel: document.getElementById(btn.getAttribute('aria-controls')) }));
  const burger = $('.nav-burger');
  const mobileMenu = $('#mobile-menu');
  const setOpen = (btn, panel, open) => {
    if (!btn || !panel) return;
    btn.setAttribute('aria-expanded', String(open));
    panel.hidden = !open;
    nav.classList.toggle('is-open', !mobileMenu.hidden || menus.some((m) => !m.panel.hidden));
    // The phone menu covers the page, so the keyboard and screen readers stay out of what is behind it
    document.querySelectorAll('main, .footer').forEach((el) => { el.inert = !mobileMenu.hidden; });
  };
  menus.forEach(({ btn, panel }) => {
    btn.addEventListener('click', () => {
      const open = panel.hidden;
      menus.forEach((m) => setOpen(m.btn, m.panel, m.panel === panel && open));
    });
    // The panels sit after the bar in the page, so Tab is led from a button into its own panel and back out
    const links = $$('a', panel);
    btn.addEventListener('keydown', (e) => { if (e.key === 'Tab' && !e.shiftKey && !panel.hidden) { e.preventDefault(); links[0].focus(); } });
    panel.addEventListener('keydown', (e) => {
      if (e.key !== 'Tab') return;
      const at = document.activeElement;
      const out = e.shiftKey ? at === links[0] && btn : at === links.at(-1) && (btn.nextElementSibling || $('.theme-toggle'));
      if (out) { e.preventDefault(); setOpen(btn, panel, false); out.focus(); }
    });
  });
  burger?.addEventListener('click', () => {
    const open = mobileMenu.hidden;
    setOpen(burger, mobileMenu, open);
    document.body.style.overflow = open ? 'hidden' : '';
    burger.setAttribute('aria-label', open ? 'إغلاق القائمة' : 'فتح القائمة');
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    menus.forEach(({ btn, panel }) => { if (!panel.hidden) { setOpen(btn, panel, false); btn.focus(); } });
    if (!mobileMenu.hidden) { setOpen(burger, mobileMenu, false); document.body.style.overflow = ''; burger.setAttribute('aria-label', 'فتح القائمة'); burger.focus(); }
  });
  document.addEventListener('click', (e) => {
    menus.forEach(({ btn, panel }) => { if (!panel.hidden && !panel.contains(e.target) && !btn.contains(e.target)) setOpen(btn, panel, false); });
  });


  /* ---------- Learner journey: pinned on desktop, stacked elsewhere ---------- */
  const journey = $('.journey');
  const track = $('.journey-track');
  const stops = $$('.stop');
  const tl = $$('.timeline li');
  const line = $('.tl-line i');
  const pinned = matchMedia('(min-width: 1068px) and (prefers-reduced-motion: no-preference)');
  const clamp01 = (v) => Math.min(1, Math.max(0, v));
  let current = -1;
  const setStop = (i) => {
    if (i === current) return;
    current = i;
    stops.forEach((s, k) => {
      const on = k === i;
      s.classList.toggle('is-on', on);
      s.toggleAttribute('inert', pinned.matches && !on);
      s.setAttribute('aria-hidden', String(pinned.matches && !on));
    });
    tl.forEach((li, k) => { li.classList.toggle('is-on', k === i); li.classList.toggle('is-done', k < i); });
  };
  const updateJourney = () => {
    if (!journey || !pinned.matches) return;
    const r = track.getBoundingClientRect();
    const range = r.height - (innerHeight - nav.offsetHeight);
    const p = clamp01(-r.top / range);
    const n = stops.length;
    setStop(Math.min(n - 1, Math.floor(p * n)));
    line?.style.setProperty('--p', clamp01((p * n - 0.5) / (n - 1)).toFixed(3));
  };
  const resetJourney = () => {
    current = -1;
    if (pinned.matches) { updateJourney(); return; }
    stops.forEach((s) => { s.toggleAttribute('inert', false); s.setAttribute('aria-hidden', 'false'); });
  };
  pinned.addEventListener('change', resetJourney);

  /* ---------- Try a question: the visitor answers and sees what a student sees ---------- */
  const quiz = $('[data-quiz]');
  if (quiz) {
    const panel = $('.quiz-out', quiz);
    const out = (k) => $(`[data-out="${k}"]`, quiz);
    const msg = $('.quiz-msg', quiz);
    const button = $('button', quiz);
    const note = out('note').textContent;
    const text = (input) => input.nextElementSibling.textContent;
    const right = text($('[data-ok]', quiz));
    const reset = () => {
      panel.classList.add('is-wait');
      panel.classList.remove('is-new');
      out('state').textContent = 'بانتظار إجابتك';
      out('state').classList.remove('is-no');
      ['mine', 'hint', 'right', 'note'].forEach((k) => { out(k).textContent = ''; });
      out('next').textContent = 'مقفل';
      button.textContent = 'أرسل إجابتك';
    };
    reset();
    quiz.addEventListener('change', () => { msg.textContent = ''; if (!panel.classList.contains('is-wait')) reset(); });
    button.addEventListener('click', () => {
      const pick = $('input:checked', quiz);
      if (pick && !panel.classList.contains('is-wait')) { pick.checked = false; reset(); $('input', quiz).focus(); return; }
      if (!pick) { msg.textContent = 'اختر إجابة أولًا.'; $('input', quiz).focus(); return; }
      const ok = pick.hasAttribute('data-ok');
      out('state').textContent = ok ? 'إجابة صحيحة' : 'إجابة غير صحيحة';
      out('state').classList.toggle('is-no', !ok);
      out('mine').textContent = text(pick);
      out('hint').textContent = pick.dataset.hint;
      out('right').textContent = right;
      out('note').textContent = note;
      out('next').textContent = 'فُتح لك';
      panel.classList.remove('is-wait');
      panel.classList.add('is-new');
      button.textContent = 'جرّب إجابة أخرى';
      if (innerWidth < 861) panel.scrollIntoView({ block: 'nearest', behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  }

  /* ---------- AI card: types its answer once, when seen ---------- */
  const aiOut = $('[data-type]');
  if (aiOut && !reduceMotion.matches && 'IntersectionObserver' in window) {
    const lines = $$('li', aiOut).map((li) => { const t = li.textContent; li.textContent = ''; return [li, t]; });
    aiOut.setAttribute('aria-label', lines.map((l) => l[1]).join('، '));
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    const type = async () => {
      for (const [li, text] of lines) {
        li.classList.add('is-typing');
        for (let c = 1; c <= text.length; c++) { li.textContent = text.slice(0, c); await wait(22); }
        li.classList.toggle('is-typing', false);
        await wait(160);
      }
    };
    const io = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) { io.disconnect(); type(); }
    }, { threshold: 0.5 });
    io.observe(aiOut);
  }

  /* ---------- Scroll: nav state, WhatsApp, journey ---------- */
  const wa = $('.wa-float');
  let ticking = false;
  const onScroll = () => {
    ticking = false;
    nav.classList.toggle('is-scrolled', scrollY > 8);
    wa?.classList.toggle('show', scrollY > innerHeight * 0.6);
    updateJourney();
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  addEventListener('resize', updateJourney);

  resetJourney();
  onScroll();
})();
