/* Zamn homepage — interactions. No dependencies. */
(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const darkQuery = matchMedia('(prefers-color-scheme: dark)');
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  /* ---------- Theme: follow the device, remember a manual choice ---------- */
  const themeBtn = $('.theme-toggle');
  const effectiveTheme = () => root.dataset.theme || (darkQuery.matches ? 'dark' : 'light');
  const syncThemeMeta = () => {
    const dark = effectiveTheme() === 'dark';
    themeBtn?.setAttribute('aria-label', dark ? 'التبديل إلى الوضع الفاتح' : 'التبديل إلى الوضع الداكن');
  };
  themeBtn?.addEventListener('click', () => {
    const next = effectiveTheme() === 'dark' ? 'light' : 'dark';
    // Choosing the device's own theme clears the override, so it keeps following the device.
    const system = darkQuery.matches ? 'dark' : 'light';
    if (next === system) { delete root.dataset.theme; try { localStorage.removeItem('zamn-theme'); } catch (e) {} }
    else { root.dataset.theme = next; try { localStorage.setItem('zamn-theme', next); } catch (e) {} }
    syncThemeMeta();
  });
  darkQuery.addEventListener('change', syncThemeMeta);
  syncThemeMeta();

  /* ---------- Nav: menus ---------- */
  const nav = $('#nav');
  const menuBtn = $('.nav-menu-btn');
  const mega = $('#solutions-panel');
  const burger = $('.nav-burger');
  const mobileMenu = $('#mobile-menu');

  const setOpen = (btn, panel, open) => {
    if (!btn || !panel) return;
    btn.setAttribute('aria-expanded', String(open));
    panel.hidden = !open;
    nav.classList.toggle('is-open', !mega.hidden || !mobileMenu.hidden);
  };
  menuBtn?.addEventListener('click', () => setOpen(menuBtn, mega, mega.hidden));
  burger?.addEventListener('click', () => {
    const open = mobileMenu.hidden;
    setOpen(burger, mobileMenu, open);
    document.body.style.overflow = open ? 'hidden' : '';
    burger.setAttribute('aria-label', open ? 'إغلاق القائمة' : 'فتح القائمة');
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (!mega.hidden) { setOpen(menuBtn, mega, false); menuBtn.focus(); }
    if (!mobileMenu.hidden) { setOpen(burger, mobileMenu, false); document.body.style.overflow = ''; burger.focus(); }
  });
  document.addEventListener('click', (e) => {
    if (!mega.hidden && !mega.contains(e.target) && !menuBtn.contains(e.target)) setOpen(menuBtn, mega, false);
  });

  /* ---------- One scroll loop for everything scroll-linked ---------- */
  const story = $('.story');
  const track = $('.story-track');
  const steps = $$('.step', story);
  const screens = $$('.screen', story);
  const urlText = $('.url-text', story);
  const urls = urlText ? urlText.dataset.urls.split('|') : [];
  const wa = $('.wa-float');
  const heroBrowser = $('.hero-proof .marquee');
  const heroCopy = $('.hero-copy');
  const needsHeroFallback = !CSS.supports('animation-timeline: scroll()');

  let scene = -1;
  let ticking = false;

  // Services: pin the section and let vertical scroll move the cards sideways.
  const svc = $('.services');
  const pin = $('.services-pin');
  const stage = $('.services-stage');
  const svcTrack = $('.carousel-track', svc);
  const svcProg = $('.carousel-progress', svc);
  const svcRtl = svcTrack && getComputedStyle(svcTrack).direction === 'rtl';
  let pinned = false;
  let maxX = 0;
  const layoutPin = () => {
    if (!svc) return;
    pinned = !reduceMotion.matches && innerHeight >= 600;
    svc.classList.toggle('is-pinned', pinned);
    // Only pin when the heading and cards fit on screen; short windows scroll normally.
    if (pinned && stage.scrollHeight > stage.clientHeight + 2) { pinned = false; svc.classList.remove('is-pinned'); }
    if (!pinned) { pin.style.height = ''; return; }
    pin.style.height = '';
    maxX = Math.max(0, svcTrack.scrollWidth - svcTrack.clientWidth);
    pin.style.height = `${stage.offsetHeight + maxX}px`;
  };
  const pinSpan = () => pin.offsetHeight - stage.offsetHeight;
  const pinTop = () => scrollY + pin.getBoundingClientRect().top - nav.offsetHeight;

  const setScene = (n) => {
    if (n === scene) return;
    scene = n;
    story.dataset.scene = String(n);
    steps.forEach((s, i) => s.classList.toggle('on', i === n));
    screens.forEach((s, i) => s.setAttribute('aria-hidden', String(i !== n)));
    if (urlText) urlText.textContent = urls[n] || urls[0];
  };

  const update = () => {
    ticking = false;
    const vh = innerHeight;
    const y = scrollY;

    nav.classList.toggle('is-scrolled', y > 8);
    wa?.classList.toggle('show', y > vh * 0.6);

    if (needsHeroFallback && heroBrowser && !reduceMotion.matches) {
      const t = clamp(y / (vh * 0.7), 0, 1);
      heroBrowser.style.transform = `scale(${0.94 + 0.06 * t})`;
      const c = clamp(y / (vh * 0.6), 0, 1);
      heroCopy.style.opacity = String(1 - 0.75 * c);
      heroCopy.style.transform = `translateY(${-24 * c}px)`;
    }

    if (pinned && maxX > 0) {
      const p = clamp((scrollY - pinTop()) / pinSpan(), 0, 1);
      svcTrack.scrollLeft = (svcRtl ? -1 : 1) * p * maxX;
      svcProg?.style.setProperty('--p', p.toFixed(4));
    }

    if (story && track) {
      const r = track.getBoundingClientRect();
      const span = r.height - vh;
      const p = clamp(-r.top / span, 0, 0.9999);
      const pos = p * steps.length;
      const n = Math.floor(pos);
      setScene(n);
      steps.forEach((s, i) => s.style.setProperty('--fill', i < n ? 1 : i === n ? (pos - n).toFixed(3) : 0));
    }
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', () => { layoutPin(); onScroll(); }, { passive: true });
  addEventListener('load', () => { layoutPin(); onScroll(); });
  reduceMotion.addEventListener('change', () => { layoutPin(); onScroll(); });
  layoutPin();
  update();

  // Keyboard users: tabbing into a card scrolls the page to where that card is shown.
  svcTrack?.addEventListener('focusin', () => {
    if (!pinned || !maxX) return;
    requestAnimationFrame(() => {
      const p = Math.abs(svcTrack.scrollLeft) / maxX;
      scrollTo({ top: pinTop() + p * pinSpan(), behavior: 'auto' });
    });
  });

  // Clicking a story step jumps to that scene.
  steps.forEach((s, i) => {
    s.addEventListener('click', () => {
      const r = track.getBoundingClientRect();
      const top = scrollY + r.top + (r.height - innerHeight) * ((i + 0.15) / steps.length);
      scrollTo({ top, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  });

  /* ---------- Story scene 1: try a brand color ---------- */
  const identity = $('.ui-identity');
  $$('.swatch', identity).forEach((b) => b.addEventListener('click', () => {
    identity.style.setProperty('--brand', b.dataset.color);
    $$('.swatch', identity).forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  }));

  /* ---------- Showcase marquee: duplicate rows for a seamless loop ---------- */
  $$('.marquee-row, .logo-row').forEach((row) => {
    $$(':scope > li', row).forEach((li) => {
      const clone = li.cloneNode(true);
      clone.setAttribute('aria-hidden', 'true');
      $$('a', clone).forEach((a) => a.setAttribute('tabindex', '-1'));
      row.appendChild(clone);
    });
  });

  // Pause / play for the moving rows (also pauses on hover and keyboard focus via CSS).
  const marquee = $('#showcase');
  const mToggle = $('.marquee-toggle');
  mToggle?.addEventListener('click', () => {
    const paused = marquee.classList.toggle('is-paused');
    mToggle.setAttribute('aria-pressed', String(paused));
    $('span', mToggle).textContent = paused ? 'تشغيل الحركة' : 'إيقاف الحركة';
  });

  /* ---------- Services carousel (RTL-aware) ---------- */
  $$('[data-carousel]').forEach((c) => {
    const trackEl = $('.carousel-track', c);
    const prev = $('[data-dir="prev"]', c);
    const next = $('[data-dir="next"]', c);
    const rtl = getComputedStyle(trackEl).direction === 'rtl';
    const step = () => {
      const card = $('.svc', trackEl);
      return card ? card.getBoundingClientRect().width + parseFloat(getComputedStyle(trackEl).columnGap || 20) : 400;
    };
    const go = (dir) => trackEl.scrollBy({ left: (rtl ? -1 : 1) * dir * step(), behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    prev.addEventListener('click', () => go(-1));
    next.addEventListener('click', () => go(1));
    const sync = () => {
      const max = trackEl.scrollWidth - trackEl.clientWidth;
      const pos = Math.abs(trackEl.scrollLeft);
      prev.disabled = pos < 4;
      next.disabled = pos > max - 4;
    };
    trackEl.addEventListener('scroll', sync, { passive: true });
    addEventListener('resize', sync, { passive: true });
    sync();
  });

  /* ---------- AI demo: type the prompt, then reveal the outline ---------- */
  const ai = $('[data-ai]');
  if (ai) {
    const typed = $('.ai-typed', ai);
    const text = typed.dataset.text;
    const rows = $$('.ai-out li', ai);
    const run = () => {
      if (reduceMotion.matches) {
        typed.textContent = text;
        rows.forEach((li) => li.classList.add('in'));
        ai.classList.add('done');
        return;
      }
      let i = 0;
      const type = () => {
        typed.textContent = text.slice(0, ++i);
        if (i < text.length) setTimeout(type, 42 + Math.random() * 40);
        else rows.forEach((li, k) => setTimeout(() => {
          li.classList.add('in');
          if (k === rows.length - 1) ai.classList.add('done');
        }, 380 + k * 220));
      };
      type();
    };
    new IntersectionObserver((entries, obs) => {
      if (entries[0].isIntersecting) { obs.disconnect(); run(); }
    }, { threshold: 0.45 }).observe(ai);
  }

  /* ---------- Testimonials ---------- */
  const qWrap = $('[data-quotes]');
  if (qWrap) {
    const quotes = $$('.quote', qWrap);
    const counter = $('[data-q-i]');
    let qi = 0;
    let timer;
    const show = (n) => {
      qi = (n + quotes.length) % quotes.length;
      quotes.forEach((q, i) => {
        q.classList.toggle('is-on', i === qi);
        q.setAttribute('aria-hidden', String(i !== qi));
      });
      counter.textContent = String(qi + 1);
    };
    const auto = () => {
      clearInterval(timer);
      if (!reduceMotion.matches) timer = setInterval(() => show(qi + 1), 7000);
    };
    $('[data-q="prev"]').addEventListener('click', () => { show(qi - 1); auto(); });
    $('[data-q="next"]').addEventListener('click', () => { show(qi + 1); auto(); });
    qWrap.addEventListener('pointerenter', () => clearInterval(timer));
    qWrap.addEventListener('pointerleave', auto);
    show(0);
    // Only rotate while visible.
    new IntersectionObserver((e) => (e[0].isIntersecting ? auto() : clearInterval(timer))).observe(qWrap);
  }
})();
