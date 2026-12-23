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

  /* ---------- One scroll loop for everything scroll-linked ---------- */
  const story = $('.story');
  const track = $('.story-track');
  const storyStage = $('.story-stage');
  const steps = $$('.step', story);
  const screens = $$('.screen', story);
  const urlText = $('.url-text', story);
  const urls = urlText.dataset.urls.split('|');
  const products = $$('.prod-list li', story);
  const pay = $('.ui-pay', story);
  const payMethods = $$('.pay-methods li', pay);
  const swatches = $$('.swatch', story);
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
  const cards = $$('.svc', svcTrack);
  const layoutPin = () => {
    if (!svc) return;
    svc.classList.add('is-pinned');
    pin.style.height = '';
    // Short windows and landscape phones keep the normal sideways swipe. The stage is measured with the
    // browser bar showing, so the answer does not change while the bar slides in and out.
    const fits = stage.scrollHeight <= stage.clientHeight + 2 && stage.offsetHeight + nav.offsetHeight <= innerHeight + 2;
    pinned = !reduceMotion.matches && fits;
    svc.classList.toggle('is-pinned', pinned);
    if (!pinned) return;
    maxX = Math.max(0, svcTrack.scrollWidth - svcTrack.clientWidth);
    pin.style.height = `${stage.offsetHeight + maxX}px`;
  };
  // Story: center the stage on wide screens; on phones it sits right under the bar.
  let stick = 0;
  const layoutStory = () => {
    const navH = nav.offsetHeight;
    const free = innerHeight - navH - storyStage.offsetHeight;
    stick = navH + (innerWidth > 860 ? Math.max(16, free / 2) : 16);
    storyStage.style.setProperty('--stick', `${stick}px`);
  };
  const pinSpan = () => pin.offsetHeight - stage.offsetHeight;
  const pinTop = () => scrollY + pin.getBoundingClientRect().top - nav.offsetHeight;

  const setScene = (n) => {
    if (n === scene) return;
    scene = n;
    steps.forEach((s, i) => s.classList.toggle('on', i === n));
    screens.forEach((s, i) => {
      s.classList.toggle('is-on', i === n);
      s.classList.toggle('is-past', i < n);
      s.setAttribute('aria-hidden', String(i !== n));
    });
    urlText.textContent = urls[n];
  };

  // The brand color: scrolling tries a few, a click keeps one and carries it to the closing section.
  const launch = $('.launch');
  let brandPicked = false;
  let brandNow = '#0787ff';
  const setBrand = (color) => {
    if (color === brandNow) return;
    brandNow = color;
    story.style.setProperty('--brand', color);
    swatches.forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.color === color)));
  };
  swatches.forEach((b) => b.addEventListener('click', () => {
    brandPicked = true;
    setBrand(b.dataset.color);
    launch.style.setProperty('--brand', b.dataset.color);
  }));

  // Every scene has its own small timeline, t runs 0 to 1 inside it.
  const TOUR = ['#0787ff', '#6b4fd8', '#0f7b6c'];
  const last = {};
  const once = (key, value, run) => { if (last[key] !== value) { last[key] = value; run(value); } };
  const playScene = (n, t, approach) => {
    once('build', Math.round(approach * 5), (v) => { story.dataset.build = String(v); });
    if (n === 0 && !brandPicked) setBrand(TOUR[Math.min(2, Math.floor(t * 3))]);
    const shown = n < 1 ? 0 : n > 1 ? products.length : Math.min(products.length, 1 + Math.floor(t * 1.15 * products.length));
    once('shown', shown, (v) => products.forEach((li, i) => {
      li.classList.toggle('in', i < v);
      li.classList.toggle('is-new', i === v - 1 && n === 1);
    }));
    const method = n < 2 ? -1 : Math.min(3, Math.floor(t / 0.13));
    once('method', method, (v) => payMethods.forEach((li, i) => li.classList.toggle('on', i === v)));
    once('pay', n < 2 || t < 0.52 ? 'idle' : t < 0.6 ? 'press' : 'paid', (v) => { pay.dataset.pay = v; });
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
      once('card', Math.round(p * (cards.length - 1)), (v) => cards.forEach((c, i) => c.classList.toggle('is-now', i === v)));
    }

    const r = track.getBoundingClientRect();
    if (r.bottom > 0 && r.top < vh) {
      const pos = clamp((stick - r.top) / (r.height - storyStage.offsetHeight), 0, 0.9999) * steps.length;
      const n = Math.floor(pos);
      setScene(n);
      playScene(n, pos - n, clamp(1.15 - (r.top - stick) / (vh * 0.6), 0, 1));
      steps.forEach((s, i) => s.style.setProperty('--p', i < n ? 1 : i === n ? (pos - n).toFixed(3) : 0));
    }
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', onScroll, { passive: true });
  let lastW = innerWidth;
  let lastH = innerHeight;
  addEventListener('resize', () => {
    // A phone's browser bar changes the height while scrolling: not a reason to lay out again.
    if (innerWidth !== lastW || Math.abs(innerHeight - lastH) > 130) { lastW = innerWidth; lastH = innerHeight; layoutStory(); layoutPin(); }
    onScroll();
  }, { passive: true });
  addEventListener('load', () => { layoutStory(); layoutPin(); onScroll(); });
  reduceMotion.addEventListener('change', () => { layoutPin(); onScroll(); });
  layoutStory();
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

  // A sideways swipe on the pinned cards moves to the next or previous card.
  let swipe = null;
  svcTrack?.addEventListener('pointerdown', (e) => { if (pinned && e.pointerType === 'touch') swipe = { x: e.clientX, y: scrollY, card: last.card || 0 }; });
  svcTrack?.addEventListener('pointermove', (e) => {
    if (swipe) scrollTo({ top: swipe.y + (svcRtl ? 1 : -1) * (e.clientX - swipe.x) * (pinSpan() / maxX), behavior: 'instant' });
  });
  svcTrack?.addEventListener('pointerup', (e) => {
    if (!swipe) return;
    const dx = (svcRtl ? 1 : -1) * (e.clientX - swipe.x);
    const to = clamp(swipe.card + (Math.abs(dx) > 40 ? Math.sign(dx) : 0), 0, cards.length - 1);
    if (Math.abs(dx) > 8) scrollTo({ top: pinTop() + (to / (cards.length - 1)) * pinSpan(), behavior: 'smooth' });
    swipe = null;
  });
  svcTrack?.addEventListener('pointercancel', () => { swipe = null; }); // the browser took over: vertical scroll

  // Clicking a story step jumps to that scene.
  steps.forEach((s, i) => {
    s.addEventListener('click', () => {
      const r = track.getBoundingClientRect();
      const top = scrollY + r.top - stick + (r.height - storyStage.offsetHeight) * ((i + 0.15) / steps.length);
      scrollTo({ top, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  });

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

  /* ---------- Rows of logos and sites rest while off screen ---------- */
  const rest = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('is-off', !e.isIntersecting)));
  $$('.marquee, .logo-marquee').forEach((m) => rest.observe(m));

  /* ---------- Drawings that play once, when seen ---------- */
  const seen = new IntersectionObserver((es, obs) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('seen'); obs.unobserve(e.target); }
  }), { threshold: 0.4 });
  $$('[data-seen]').forEach((el) => seen.observe(el));

  /* ---------- AI: pick a topic, the course gets built ---------- */
  const ai = $('[data-ai]');
  const COURSES = [
    { prompt: 'أساسيات التسويق الرقمي للمبتدئين', mods: [['ما هو التسويق الرقمي؟', 3], ['بناء شخصية العميل', 4], ['صناعة محتوى يجذب الانتباه', 5], ['الإعلانات وقياس النتائج', 4]] },
    { prompt: 'تصوير المنتجات بكاميرا الجوال', mods: [['إعدادات الكاميرا', 3], ['الإضاءة والزوايا', 5], ['تكوين الصورة', 4], ['التعديل والنشر', 3]] },
    { prompt: 'المحادثة الإنجليزية في العمل', mods: [['التعارف وتقديم نفسك', 4], ['الاجتماعات والمكالمات', 5], ['العروض التقديمية', 3], ['التفاوض بثقة', 5]] },
  ];
  const typed = $('.ai-typed', ai);
  const map = $('.ai-map', ai);
  const topicBtns = $$('.ai-topics button', ai);
  let typing;
  const buildCourse = (i) => {
    const course = COURSES[i];
    clearInterval(typing);
    topicBtns.forEach((b, k) => b.setAttribute('aria-pressed', String(k === i)));
    ai.classList.remove('built', 'done');
    const finish = () => {
      let n = 0;
      map.replaceChildren(...course.mods.map(([name, lessons]) => {
        const li = document.createElement('li');
        const blks = document.createElement('div');
        blks.className = 'blks';
        blks.setAttribute('aria-hidden', 'true');
        for (let l = 0; l < lessons; l += 1) {
          const b = document.createElement('i');
          b.style.setProperty('--l', l);
          b.style.setProperty('--n', n);
          n += 1;
          blks.append(b);
        }
        const mod = document.createElement('div');
        mod.className = 'mod';
        const title = document.createElement('b');
        title.textContent = name;
        const count = document.createElement('span');
        count.textContent = `${lessons} دروس`;
        mod.append(title, count);
        li.append(blks, mod);
        return li;
      }));
      $('.ai-count', ai).textContent = `${course.mods.length} وحدات، و${n} درسًا،`;
      ai.classList.add('built', 'done');
    };
    if (reduceMotion.matches) { typed.textContent = course.prompt; finish(); return; }
    let c = 0;
    typed.textContent = '';
    typing = setInterval(() => {
      c += 1;
      typed.textContent = course.prompt.slice(0, c);
      if (c >= course.prompt.length) { clearInterval(typing); finish(); }
    }, 18);
  };
  const aiSeen = new IntersectionObserver((es) => {
    if (es[0].isIntersecting) { aiSeen.disconnect(); buildCourse(0); }
  }, { threshold: 0.25 });
  topicBtns.forEach((b, i) => b.addEventListener('click', () => { aiSeen.disconnect(); buildCourse(i); }));
  aiSeen.observe(ai);

  /* ---------- Customer story: the 14 days light up once ---------- */
  const story14 = $('.case');
  const caseSeen = new IntersectionObserver((es) => {
    if (es[0].isIntersecting) { caseSeen.disconnect(); story14.classList.add('is-in'); }
  }, { threshold: 0.2 });
  caseSeen.observe($('.case-d', story14));

  /* ---------- Trust: roles and copy protection ---------- */
  const roleBtns = $$('.roles button');
  roleBtns.forEach((b) => b.addEventListener('click', () => {
    const can = b.dataset.role.split(' ');
    roleBtns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    $$('.role-sees li').forEach((li) => {
      const on = can.includes(li.dataset.k);
      li.classList.toggle('off', !on);
      $('.state', li).textContent = on ? 'متاح' : 'غير متاح';
    });
  }));
  const copyBtn = $('.copy-try');
  let copyTimer;
  copyBtn.addEventListener('click', () => {
    const tile = copyBtn.closest('.proof');
    tile.classList.remove('tried');
    void tile.offsetWidth; // restart the animation
    tile.classList.add('tried');
    $('span', copyBtn).textContent = 'النسخ ممنوع';
    clearTimeout(copyTimer);
    copyTimer = setTimeout(() => { $('span', copyBtn).textContent = 'جرّب نسخ النص'; tile.classList.remove('tried'); }, 2600);
  });

  /* ---------- Voices: faces choose the quote, words light up ---------- */
  const qWrap = $('[data-quotes]');
  const quotes = $$('.quote', qWrap);
  const faces = $('.faces');
  let qi = 0;
  let timer;
  let chosen = false;
  quotes.forEach((q, i) => {
    const text = $('blockquote', q);
    const words = text.textContent.split(' ');
    text.replaceChildren(...words.flatMap((w, k) => {
      const s = document.createElement('span');
      s.style.setProperty('--w', k);
      s.textContent = w;
      return k ? [' ', s] : [s];
    }));
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', `رأي ${$('figcaption b', q).textContent}`);
    const img = document.createElement('img');
    img.className = 'avatar';
    img.src = `assets/img/avatar-${q.dataset.face}.svg`;
    img.width = 56; img.height = 56; img.alt = ''; img.loading = 'lazy';
    b.append(img);
    b.addEventListener('click', () => { chosen = true; clearInterval(timer); showQuote(i); });
    faces.append(b);
  });
  const showQuote = (n) => {
    qi = n % quotes.length;
    quotes.forEach((q, i) => {
      q.classList.toggle('is-on', i === qi);
      q.classList.toggle('lit', i === qi);
      q.setAttribute('aria-hidden', String(i !== qi));
      faces.children[i].setAttribute('aria-pressed', String(i === qi));
    });
  };
  showQuote(0);
  // Moves on by itself while visible, and stops for good once the visitor picks someone.
  const autoQuotes = (on) => {
    clearInterval(timer);
    if (on && !chosen && !reduceMotion.matches) timer = setInterval(() => showQuote(qi + 1), 6500);
  };
  const voices = $('.voices');
  voices.addEventListener('pointerenter', () => autoQuotes(false));
  voices.addEventListener('pointerleave', () => autoQuotes(true));
  voices.addEventListener('focusin', () => autoQuotes(false));
  new IntersectionObserver((es) => {
    if (es[0].isIntersecting && !chosen) showQuote(qi);
    autoQuotes(es[0].isIntersecting);
  }, { threshold: 0.35 }).observe(voices);

  /* ---------- Launch: name the platform. The name stays in the page, nothing is sent or stored. ---------- */
  const nameInput = $('#platform-name');
  const pvTitle = $('.pv-title', launch);
  nameInput.addEventListener('input', () => {
    const name = nameInput.value.trim().replace(/\s+/g, ' ') || nameInput.placeholder;
    $('.pv-name', launch).textContent = name;
    $('.pv-title-name', launch).textContent = name;
    $('.pv-logo', launch).textContent = name.split(' ').slice(0, 2).map((w) => Array.from(w.replace(/^ال(?=..)/, ''))[0]).join('');
    pvTitle.classList.remove('pop');
    void pvTitle.offsetWidth;
    pvTitle.classList.add('pop');
  });
})();
