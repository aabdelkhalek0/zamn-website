/* Zamn pricing page — interactions. No dependencies.
   All prices are already in the HTML; this file only switches between them. */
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

  /* ---------- Product tabs (deep-linkable: #websites, #classrooms, #nelc) ---------- */
  const tabs = $$('[role="tab"]');
  const panels = $$('.panel');
  const descs = $$('[data-desc]');
  let active = null;

  const selectTab = (key, { focus = false } = {}) => {
    const i = tabs.findIndex((t) => t.dataset.tab === key);
    if (i < 0 || key === active) return;
    const first = active === null;
    active = key;
    tabs.forEach((t, j) => {
      const on = j === i;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    });
    descs.forEach((d) => { d.hidden = d.dataset.desc !== key; });
    panels.forEach((p) => {
      const on = p.id === key;
      p.classList.toggle('is-active', on);
      p.classList.toggle('is-entering', on && !first && !reduceMotion.matches);
    });
    if (focus) tabs[i].focus();
    layoutCompare();
    updateBar();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => selectTab(t.dataset.tab));
    t.addEventListener('keydown', (e) => {
      // RTL: the next tab sits to the left
      const step = { ArrowLeft: 1, ArrowRight: -1, Home: -i, End: tabs.length - 1 - i }[e.key];
      if (step === undefined) return;
      e.preventDefault();
      const n = (i + step + tabs.length) % tabs.length;
      selectTab(tabs[n].dataset.tab, { focus: true });
    });
  });
  const fromHash = () => {
    const h = location.hash.slice(1);
    return tabs.some((t) => t.dataset.tab === h) ? h : null;
  };
  addEventListener('hashchange', () => { const h = fromHash(); if (h) selectTab(h); });

  /* ---------- Billing + currency: one state for the whole page ----------
     Every amount carries its monthly riyal price (data-m). Dollar prices use the
     fixed peg (3.75) rounded to whole dollars; yearly stays 10 x monthly. */
  const PEG = 3.75;
  const state = { billing: 'y', cur: 'sar' };
  try { if (localStorage.getItem('zamn-cur') === 'usd') state.cur = 'usd'; } catch (e) {}
  const monthly = (m) => (state.cur === 'usd' ? Math.round(m / PEG) : m);
  const amount = (kind, m) => {
    const b = monthly(m);
    return { m: b, y: b * 10, was: b * 12, eq: Math.round((b * 10) / 12) }[kind];
  };
  const curLabel = () => (state.cur === 'usd' ? 'دولار' : 'ر.س');
  const money = (kind, m) => `${fmt(amount(kind, m))} ${curLabel()}`;

  const animateNum = (el, to) => {
    const from = Number(el.textContent.replace(/,/g, '')) || 0;
    if (reduceMotion.matches || from === to) { el.textContent = fmt(to); return; }
    const t0 = performance.now(), dur = 320;
    const tick = (now) => {
      const p = Math.min(1, (now - t0) / dur);
      el.textContent = fmt(from + (to - from) * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  const render = () => {
    root.dataset.billingState = state.billing;
    $$('[data-billing]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.billing === state.billing)));
    $$('[data-currency]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.currency === state.cur)));
    $$('.fx-note').forEach((n) => { n.hidden = state.cur !== 'usd'; });
    $$('.price[data-m], .cmp-price[data-m]').forEach((p) => {
      const m = Number(p.dataset.m);
      animateNum($('[data-num]', p), amount(state.billing, m));
      $('[data-cur]', p).textContent = curLabel();
      $('[data-per]', p).textContent = state.billing === 'm' ? '/ شهر' : '/ سنة';
    });
    $$('[data-money]').forEach((el) => { el.textContent = money(el.dataset.money, Number(el.dataset.m)); });
  };
  const wireSeg = (sel, key, attr, persist) => {
    $$(sel).forEach((group) => {
      const btns = $$('button', group);
      btns.forEach((b, i) => {
        b.addEventListener('click', () => { state[key] = b.dataset[attr]; if (persist) persist(); render(); });
        b.addEventListener('keydown', (e) => {
          if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
          e.preventDefault();
          const n = btns[(i + 1) % btns.length];
          n.focus(); n.click();
        });
      });
    });
  };
  wireSeg('.billing', 'billing', 'billing');
  wireSeg('.currency', 'cur', 'currency', () => { try { localStorage.setItem('zamn-cur', state.cur); } catch (e) {} });

  /* ---------- Classrooms: seat finder ---------- */
  const seatBtns = $$('.seg [data-seats]');
  const seatOut = $('.seat-out');
  const seatCards = $$('#classrooms .plans-4 .plan');
  seatBtns.forEach((b, i) => {
    const pick = () => {
      const seats = Number(b.dataset.seats);
      seatBtns.forEach((x) => x.setAttribute('aria-checked', String(x === b)));
      // Smallest single-room plan that fits
      const match = seatCards.find((c) => Number(c.dataset.seats) >= seats);
      seatCards.forEach((c) => c.classList.toggle('is-match', c === match));
      if (match && seatOut) seatOut.textContent = `تناسبك خطة ${$('.plan-name', match).textContent}: حتى ${match.dataset.seats} طالبًا في اللقاء الواحد.`;
    };
    b.addEventListener('click', pick);
    b.addEventListener('keydown', (e) => {
      if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
      e.preventDefault();
      const n = seatBtns[(i + (e.key === 'ArrowLeft' ? 1 : -1) + seatBtns.length) % seatBtns.length];
      n.focus(); n.click();
    });
  });

  /* ---------- Compare tables ---------- */
  $$('.compare').forEach((cmp) => {
    const table = $('table', cmp);
    const toggles = $$('.cmp-toggle', cmp);
    const allBtn = $('.cmp-all', cmp);
    const syncAll = () => {
      const allOpen = toggles.every((t) => t.getAttribute('aria-expanded') === 'true');
      allBtn.textContent = allOpen ? 'اطوِ كل الأقسام' : 'افتح كل الأقسام';
      return allOpen;
    };
    const setGroup = (t, open) => {
      t.setAttribute('aria-expanded', String(open));
      t.closest('tbody').classList.toggle('is-open', open);
    };
    toggles.forEach((t) => t.addEventListener('click', () => { setGroup(t, t.getAttribute('aria-expanded') !== 'true'); syncAll(); }));
    allBtn.addEventListener('click', () => { const open = !syncAll(); toggles.forEach((t) => setGroup(t, open)); syncAll(); });
    syncAll();
    $('.only-diff', cmp).addEventListener('change', (e) => table.classList.toggle('only-diff', e.target.checked));

    // Pair mode: on narrow screens show two chosen plans side by side
    const selects = $$('[data-pick]', cmp);
    const cols = Number(cmp.dataset.cols);
    selects[0].value = '0';
    selects[1].value = '1';
    const applyPair = () => {
      const keep = new Set(selects.map((s) => s.value));
      $$('thead [data-c]', table).forEach((th) => th.classList.toggle('on', keep.has(th.dataset.c)));
      $$('tbody tr:not(.cmp-gh)', table).forEach((tr) => {
        const shown = [];
        $$('td', tr).forEach((td, j) => {
          const on = keep.has(String(j));
          td.classList.toggle('on', on);
          if (on) shown.push(td.innerHTML.trim());
        });
        // "Only differences" in pair mode compares the two plans on screen, not all plans
        tr.classList.toggle('pair-same', shown.length === 2 && shown[0] === shown[1]);
      });
      $$('.cmp-group', table).forEach((g) => {
        const rows = $$('tr:not(.cmp-gh)', g);
        g.classList.toggle('pair-allsame', rows.length > 0 && rows.every((r) => r.classList.contains('pair-same')));
      });
    };
    selects.forEach((s, k) => s.addEventListener('change', () => {
      // Never compare a plan with itself
      if (selects[0].value === selects[1].value) selects[1 - k].value = String((Number(s.value) + 1) % cols);
      // Columns keep table order, so keep the pickers in that order too (first picker = first column)
      if (Number(selects[0].value) > Number(selects[1].value)) {
        const v = selects[0].value; selects[0].value = selects[1].value; selects[1].value = v;
      }
      applyPair();
    }));
    const groupHeads = $$('.cmp-gh th', table);
    cmp._layout = () => {
      const pair = innerWidth < (cols > 3 ? 900 : 640);
      table.classList.toggle('is-pair', pair);
      $('.cmp-pick', cmp).hidden = !pair;
      // Group rows span every column; in pair mode hidden columns would still take width
      groupHeads.forEach((th) => { th.colSpan = pair ? 3 : cols + 1; });
      if (pair) applyPair();
    };
  });
  function layoutCompare() { $$('.panel.is-active .compare').forEach((c) => c._layout?.()); }
  addEventListener('resize', layoutCompare, { passive: true });

  /* ---------- Scroll: nav state, WhatsApp, mobile buy bar ---------- */
  const wa = $('.wa-float');
  const bar = $('.buy-bar');
  const barName = $('[data-bar-name]');
  const barNote = $('[data-bar-note]');
  const barCta = $('[data-bar-cta]');
  const finalSec = $('.final');
  function updateBar() {
    if (!bar || !active) return;
    const tab = tabs.find((t) => t.dataset.tab === active);
    barName.textContent = $('.t-long', tab).textContent;
    const quote = active === 'nelc';
    barNote.textContent = quote ? 'السعر حسب احتياج جهتك' : 'تجربة مجانية 14 يومًا';
    barCta.textContent = quote ? 'احجز اجتماعًا' : 'ابدأ مجانًا';
    barCta.href = quote ? 'demo.html' : 'https://web.zamn.app/signup';
  }
  let ticking = false;
  const onScroll = () => {
    ticking = false;
    nav.classList.toggle('is-scrolled', scrollY > 8);
    wa?.classList.toggle('show', scrollY > innerHeight * 0.6);
    if (bar) {
      const plans = $$('.panel.is-active .plans').pop();
      const pastPlans = plans ? plans.getBoundingClientRect().bottom < 0 : false;
      const atEnd = finalSec ? finalSec.getBoundingClientRect().top < innerHeight : false;
      const show = pastPlans && !atEnd;
      bar.classList.toggle('show', show);
      bar.setAttribute('aria-hidden', String(!show));
      barCta.tabIndex = show ? 0 : -1;
    }
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });

  /* ---------- Start ---------- */
  selectTab(fromHash() || 'websites');
  if (state.cur !== 'sar') render();
  onScroll();
})();
