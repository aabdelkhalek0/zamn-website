/* Zamn product pages: one small function per interactive piece, started by [data-w]. No dependencies.
   Nothing typed here leaves the page, except in the Calendly frame on demo.html, which belongs to Calendly. */
(() => {
  'use strict';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const fmt = (n) => Math.round(n).toLocaleString('en-US');
  const press = (btns, on) => btns.forEach((b) => b.setAttribute('aria-pressed', String(b === on)));
  const fill = (r) => r.style.setProperty('--f', ((r.value - r.min) / (r.max - r.min)) * 100 + '%');
  const text = (el, t) => { if (el) el.textContent = t; };
  // Arabic counted noun: one, two, 3-10 plural, otherwise singular accusative
  const count = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n % 100 >= 3 && n % 100 <= 10 ? `${fmt(n)} ${few}` : `${fmt(n)} ${many}`);

  /* A set of on/off buttons: tell the page how many are on */
  const toggles = (btns, say) => {
    const run = () => say(btns.filter((b) => b.getAttribute('aria-pressed') === 'true').length);
    btns.forEach((b) => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); run(); }));
    run();
  };

  const W = {
    /* Calendly's own calendar in an iframe, in the colours of the current theme */
    calendly(el) {
      const box = $('.cal-box', el);
      const wait = $('.cal-wait', el);
      const dark = matchMedia('(prefers-color-scheme: dark)');
      const theme = () => document.documentElement.dataset.theme || (dark.matches ? 'dark' : 'light');
      const LOOK = { light: ['ffffff', '1d1d1f', '245fd3'], dark: ['1d1d1f', 'f5f5f7', '4c8dff'] };
      let frame, shown, busy = false;
      // Calendly's page is white until it has drawn itself, so it stays hidden until it speaks
      const ready = (f) => { if (f === frame) { f.classList.add('is-ready'); wait.hidden = true; } };
      const load = () => {
        const now = theme();
        if (busy || shown === now) return;            // never reload once a time has been picked
        shown = now;
        const [bg, ink, main] = LOOK[now];
        const q = new URLSearchParams({ embed_domain: location.hostname, embed_type: 'Inline', hide_event_type_details: 1, hide_gdpr_banner: 1, background_color: bg, text_color: ink, primary_color: main });
        frame?.remove();
        wait.hidden = false;
        frame = document.createElement('iframe');
        frame.title = 'جدول مواعيد زامن في Calendly';
        const mine = frame;
        frame.addEventListener('load', () => setTimeout(() => ready(mine), 5000));   // in case Calendly stays silent
        frame.src = `${el.dataset.url}?${q}`;
        box.append(frame);
      };
      addEventListener('message', (e) => {
        if (e.origin !== 'https://calendly.com' || e.source !== frame?.contentWindow) return;
        const { event, payload } = e.data || {};
        if (event === 'calendly.event_type_viewed') { const f = frame; setTimeout(() => ready(f), 400); }
        if (event === 'calendly.page_height') box.style.height = Math.min(3200, Math.max(560, (parseInt(payload?.height, 10) || 0) - 3)) + 'px';
        if (event === 'calendly.date_and_time_selected') { busy = true; if (el.getBoundingClientRect().top < 0) el.scrollIntoView({ block: 'start' }); }
      });
      new MutationObserver(load).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      dark.addEventListener('change', load);
      load();
    },
    /* Choice buttons that swap panels sharing one cell */
    tabs(el) {
      const btns = $$('[data-t]', el);
      const panels = $$('[data-p]', el);
      const show = (id) => {
        press(btns, btns.find((b) => b.dataset.t === id));
        panels.forEach((p) => { const on = p.dataset.p === id; p.classList.toggle('is-on', on); p.inert = !on; });
      };
      btns.forEach((b) => b.addEventListener('click', () => {
        show(b.dataset.t);
        const row = b.parentElement;
        if (row.scrollWidth > row.clientWidth + 4) b.scrollIntoView({ inline: 'center', block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' });
      }));
      show((btns.find((b) => b.getAttribute('aria-pressed') === 'true') || btns[0]).dataset.t);
    },

    /* Show only items of one group; optional free-text search */
    filter(el) {
      const items = $$('[data-f]', el);
      const search = $('input[type=search]', el);
      const out = $('.count', el);
      const sets = $$('[data-set]', el);
      const state = {};
      const more = $('[data-more]', el);
      let limit = +el.dataset.limit || Infinity;
      const norm = (s) => s.replace(/[\u064B-\u0652]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').toLowerCase();
      const run = () => {
        const q = norm(search ? search.value.trim() : '');
        let n = 0;
        items.forEach((i) => {
          const kind = q || !state.f || state.f === '*' || i.dataset.f.split(' ').includes(state.f);
          i.hidden = !(kind && (!q || norm(`${i.textContent} ${i.dataset.k || ''}`).includes(q)));
          if (!i.hidden && ++n > limit) i.hidden = true;
        });
        if (more) more.hidden = n <= limit;
        $$('.fgroup', el).forEach((g) => { g.hidden = !$('[data-f]:not([hidden])', g); });
        if (out) out.textContent = n ? out.dataset.tpl.replace('#', fmt(n)) : out.dataset.none;
      };
      sets.forEach((s) => {
        const btns = $$('button', s);
        state[s.dataset.set] = btns.find((b) => b.getAttribute('aria-pressed') === 'true')?.value;
        btns.forEach((b) => b.addEventListener('click', () => { press(btns, b); state[s.dataset.set] = b.value; limit = +el.dataset.limit || Infinity; run(); }));
      });
      more?.addEventListener('click', () => {
        const next = items.filter((i) => !i.hidden).length;
        limit += +el.dataset.limit;
        run();
        $('a', items.filter((i) => !i.hidden)[next])?.focus();
      });
      search?.addEventListener('input', run);
      $$('[data-q]', el).forEach((b) => b.addEventListener('click', () => { search.value = b.dataset.q; run(); }));
      // Links elsewhere on the page that open one group of the list
      if (el.closest('#find')) $$('[data-go]').forEach((a) => a.addEventListener('click', () => { search.value = ''; $(`button[value="${a.dataset.go}"]`, el).click(); }));
      run();
    },

    host(el) {
      const room = $('.vc', el);
      $$('.sw', el).forEach((b) => b.addEventListener('click', () => {
        const on = b.getAttribute('aria-pressed') !== 'true';
        b.setAttribute('aria-pressed', String(on));
        room.dataset[b.value] = on ? 'on' : 'off';
      }));
    },

    rooms(el) {
      const box = $('.rooms', el);
      const out = $('output', el);
      const [less, more] = $$('.stepper button', el);
      const names = 'سمنعخلفرهدجزطكبشيصوقتحظ'.split('');
      const people = names.map((c, i) => {
        const f = document.createElement('i');
        f.className = 'face'; f.textContent = c; f.style.setProperty('--h', (i * 47) % 360);
        return f;
      });
      let n = 4;
      const draw = (shuffle) => {
        const from = new Map(people.map((p) => [p, p.getBoundingClientRect()]));
        const order = people.slice();
        if (shuffle) for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
        box.replaceChildren(...Array.from({ length: n }, (_, r) => {
          const room = document.createElement('div');
          room.className = 'room';
          const mine = order.filter((_, k) => k % n === r);
          room.innerHTML = `<p>ورشة ${r + 1}<small>${count(mine.length, 'مشارك', 'مشاركان', 'مشاركين', 'مشاركًا')}</small></p><div></div>`;
          room.lastElementChild.append(...mine);
          return room;
        }));
        text(out, n); less.disabled = n <= 2; more.disabled = n >= 8;
        if (calm.matches) return;
        people.forEach((p) => {
          const a = from.get(p); const b = p.getBoundingClientRect();
          if (a.width && (a.x !== b.x || a.y !== b.y)) p.animate([{ transform: `translate(${a.x - b.x}px, ${a.y - b.y}px)` }, { transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.16,1,.3,1)' });
        });
      };
      less.addEventListener('click', () => { n--; draw(); });
      more.addEventListener('click', () => { n++; draw(); });
      $('[data-shuffle]', el).addEventListener('click', () => draw(true));
      draw();
    },

    /* Virtual classroom plans, from design/pricing-data.md */
    seats(el) {
      const plans = [['الانطلاقة', 1, 50, 55], ['الانطلاقة +', 1, 100, 115], ['الندوات', 1, 150, 210], ['المتقدمة', 1, 250, 375], ['الاحترافية', 5, 100, 375], ['الاحترافية +', 10, 200, 563]];
      const r = $('input', el);
      const btns = $$('.opts button', el);
      let halls = 1;
      const run = () => {
        fill(r);
        const seats = +r.value;
        text($('output', el), seats);
        const p = plans.find((x) => x[1] >= halls && x[2] >= seats && (halls > 1 || x[1] === 1));
        text($('[data-name]', el), p ? `خطة ${p[0]}` : 'نجهّز لك خطة خاصة');
        text($('[data-price]', el), p ? p[3] : '؟');
        text($('[data-meta]', el), p ? `ريالًا شهريًا، ${p[1] === 1 ? 'قاعة واحدة' : p[1] + ' قاعات متزامنة'} حتى ${p[2]} ${p[2] % 100 ? 'مقعدًا' : 'مقعد'} لكل قاعة` : 'العدد أكبر من الخطط المنشورة. تواصل معنا ونحدّد الأنسب.');
      };
      r.addEventListener('input', run);
      btns.forEach((b) => b.addEventListener('click', () => { press(btns, b); halls = +b.value; run(); }));
      run();
    },

    price(el) {
      const [p, d] = $$('input[type=range]', el);
      const run = () => {
        fill(p); fill(d);
        const outs = $$('.rng output', el);
        text(outs[0], fmt(p.value) + ' ر.س'); text(outs[1], d.value + '%');
        const net = p.value * (1 - d.value / 100);
        $$('[data-net]', el).forEach((n) => text(n, fmt(net) + ' ر.س'));
        $$('[data-was]', el).forEach((n) => { n.textContent = fmt(p.value) + ' ر.س'; n.hidden = +d.value === 0; });
      };
      [p, d].forEach((i) => i.addEventListener('input', run));
      run();
    },

    recurring(el) {
      const [price, add] = $$('input', el);
      const bars = $$('.grow-bars i', el);
      const run = () => {
        fill(price); fill(add);
        const outs = $$('.rng output', el);
        text(outs[0], fmt(price.value) + ' ر.س'); text(outs[1], add.value);
        bars.forEach((b, i) => b.style.setProperty('--v', (i + 1) / 12 * (0.45 + 0.55 * (price.value * add.value) / (price.max * add.max))));
        text($('[data-sum]', el), fmt(price.value * add.value * 12));
      };
      [price, add].forEach((i) => i.addEventListener('input', run));
      run();
    },

    storage(el) {
      const inputs = $$('input', el);
      const run = () => {
        let gb = 0;
        inputs.forEach((i) => { fill(i); gb += i.value * i.dataset.gb; text($('output', i.parentElement), fmt(i.value)); });
        text($('.tank .big', el), gb < 10 ? gb.toFixed(1) : fmt(gb));
        $('.tank', el).style.setProperty('--v', Math.min(1, gb / 50));
      };
      inputs.forEach((i) => i.addEventListener('input', run));
      run();
    },

    booking(el) {
      const days = $$('.days button', el);
      const slots = $$('.slots button', el);
      const go = $('.book-go', el);
      const msg = $('.book-msg', el);
      const taken = { 0: [1, 4], 1: [0, 2], 2: [3], 3: [1, 2, 5], 4: [0] };
      let day = 0; let slot = -1;
      const draw = () => {
        press(days, days[day]);
        slots.forEach((s, i) => { s.disabled = taken[day].includes(i); s.setAttribute('aria-pressed', String(i === slot)); });
        go.disabled = slot < 0;
      };
      days.forEach((d, i) => d.addEventListener('click', () => { day = i; slot = -1; msg.textContent = ''; draw(); }));
      slots.forEach((s, i) => s.addEventListener('click', () => { slot = i; msg.textContent = ''; draw(); }));
      go.addEventListener('click', () => {
        const when = `${days[day].dataset.d}، الساعة ${slots[slot].textContent}`;
        taken[day].push(slot); slot = -1; draw();
        msg.innerHTML = '<span class="okline"></span>';
        msg.firstChild.textContent = `تم الحجز: ${when}. اختفى الموعد من جدولك فورًا.`;
      });
      draw();
    },

    deposit(el) {
      const r = $('input', el);
      const [a, b] = $$('.split-bar i', el);
      const run = () => {
        fill(r);
        const pay = Math.round(400 * r.value / 100);
        text($('output', el), r.value + '%');
        a.style.flexGrow = Math.max(r.value, 1); b.style.flexGrow = Math.max(100 - r.value, 0.01);
        text(a, +r.value ? `${pay} ر.س عند الحجز` : ''); text(b, +r.value < 100 ? `${400 - pay} ر.س لاحقًا` : '');
      };
      r.addEventListener('input', run);
      run();
    },

    builder(el) {
      const lib = {
        hero: ['الواجهة', '<div class="b-hero"><b>طوّر مهاراتك مع خبراء المجال</b>دورات وبرامج وفصول مباشرة.<br><span class="b-cta">تصفّح الدورات</span></div>'],
        courses: ['الدورات', '<div class="b-cards"><i>التسويق الرقمي</i><i>إدارة المشاريع</i><i>تحليل البيانات</i></div>'],
        quote: ['رأي متدرب', '<div class="b-quote">«أفضل دورة حضرتها هذا العام.»</div>'],
        prices: ['الأسعار', '<div class="b-prices"><i>دورة واحدة<b>299 ر.س</b></i><i>كل الدورات<b>899 ر.س</b></i></div>'],
        video: ['فيديو', '<div class="b-video"><span class="play"></span></div>'],
        form: ['نموذج تسجيل', '<div class="b-form"><b>سجّل اهتمامك</b><i></i><i></i></div>'],
      };
      let order = ['hero', 'courses', 'quote'];
      const list = $('.pb-list', el); const canvas = $('.pb-canvas', el); const add = $('.pb-add', el);
      const ico = (d) => `<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
      let dragged = null;
      const move = (k, to, act) => {
        const i = order.indexOf(k); order.splice(i, 1); order.splice(to, 0, k); draw();
        if (act) ($(`li[data-k="${k}"] [data-a="${act}"]:not(:disabled)`, list) || $(`li[data-k="${k}"] button`, list))?.focus();
      };
      const draw = () => {
        list.innerHTML = order.map((k, i) => `<li draggable="true" data-k="${k}"><span>${lib[k][0]}</span><button type="button" data-a="up" aria-label="ارفع قسم ${lib[k][0]}" ${i ? '' : 'disabled'}>${ico('M3 9l4-4 4 4')}</button><button type="button" data-a="down" aria-label="أنزل قسم ${lib[k][0]}" ${i < order.length - 1 ? '' : 'disabled'}>${ico('M3 5l4 4 4-4')}</button><button type="button" data-a="del" aria-label="احذف قسم ${lib[k][0]}">${ico('M3.5 3.5l7 7M10.5 3.5l-7 7')}</button></li>`).join('');
        canvas.innerHTML = order.map((k) => lib[k][1]).join('') || '<div>أضف قسمًا لتبدأ صفحتك.</div>';
        $$('button', add).forEach((b) => { b.disabled = order.includes(b.value); });
      };
      list.addEventListener('click', (e) => {
        const b = e.target.closest('button'); if (!b) return;
        const k = b.closest('li').dataset.k; const i = order.indexOf(k);
        if (b.dataset.a === 'up') move(k, i - 1, 'up');
        else if (b.dataset.a === 'down') move(k, i + 1, 'down');
        else { order.splice(i, 1); draw(); $(`button[value="${k}"]`, add)?.focus(); }
      });
      list.addEventListener('dragstart', (e) => { dragged = e.target.closest('li')?.dataset.k; e.target.closest('li')?.classList.add('drag'); });
      list.addEventListener('dragover', (e) => e.preventDefault());
      list.addEventListener('drop', (e) => { e.preventDefault(); const t = e.target.closest('li'); if (t && dragged && t.dataset.k !== dragged) move(dragged, order.indexOf(t.dataset.k)); });
      list.addEventListener('dragend', () => { dragged = null; draw(); });
      add.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { order.push(b.value); draw(); $(`li[data-k="${b.value}"] [data-a="up"]`, list)?.focus({ preventScroll: true }); } });
      const colors = $$('.pb-colors button', el);
      colors.forEach((c) => c.addEventListener('click', () => { press(colors, c); canvas.style.setProperty('--brand', c.value); }));
      const devs = $$('[data-dev-btn]', el);
      devs.forEach((d) => d.addEventListener('click', () => { press(devs, d); $('.pb-view', el).dataset.dev = d.value; }));
      draw();
    },

    lessons(el) {
      const btns = $$('.lessons button', el);
      const ring = $('.ring', el);
      const badges = $$('.badges3 li', el);
      const run = () => {
        const n = btns.filter((b) => b.getAttribute('aria-pressed') === 'true').length;
        ring.style.setProperty('--v', n / btns.length);
        text(ring, Math.round(n / btns.length * 100) + '%');
        [1, 3, btns.length].forEach((need, i) => badges[i].classList.toggle('got', n >= need));
        text($('[data-say]', el), n === btns.length ? 'اكتملت الدورة. صدرت الشهادة تلقائيًا.' : n ? 'اضغط الدرس التالي وأكمل الدورة.' : 'اضغط على أول درس لتبدأ.');
      };
      btns.forEach((b) => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); run(); }));
      run();
    },

    /* A question lights up its answer in the grid */
    askdata(el) {
      const btns = $$('[data-hit]', el); const grid = $('.askb-grid', el);
      btns.forEach((b) => b.addEventListener('click', () => {
        btns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
        grid.dataset.on = b.dataset.hit; text($('.askb-a', el), b.dataset.a);
      }));
    },

    checklist(el) {
      const btns = $$('.lessons button', el);
      const run = () => {
        const n = btns.filter((b) => b.getAttribute('aria-pressed') === 'true').length;
        const ring = $('.ring', el);
        ring.style.setProperty('--v', n / btns.length); text(ring, `${n}/${btns.length}`);
        const left = btns.length - n;
        text($('[data-say]', el), left ? `بقي ${count(left, 'متطلب واحد', 'متطلبان', 'متطلبات', 'متطلبًا')}. باقة المركز الوطني تجهّز لك الجانب التقني منها.` : 'منصتك تغطي القائمة. راجع الاشتراطات المحدّثة لدى المركز ثم قدّم طلبك.');
      };
      btns.forEach((b) => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); run(); }));
      run();
    },

    /* Drawing board. Pen and mouse draw at once; a finger draws sideways and still scrolls the page vertically */
    board(el) {
      const c = $('canvas', el); const g = c.getContext('2d');
      const pens = $$('.board-tools [data-pen]', el);
      let color = pens[0].value; let last = null; let dirty = false;
      const line = (pts, col, w = 5) => { g.strokeStyle = col; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.stroke(); };
      const demo = () => {
        const w = c.clientWidth; const h = c.clientHeight; const s = Math.min(w / 520, h / 360);
        const X = (x) => w / 2 + (x - 260) * s; const Y = (y) => h / 2 + (y - 180) * s;
        line([[X(130), Y(270)], [X(130), Y(90)], [X(370), Y(270)], [X(130), Y(270)]], '#1d1d1f', 5);
        line([[X(130), Y(248)], [X(152), Y(248)], [X(152), Y(270)]], '#0787ff', 4);
        g.fillStyle = '#b64400'; g.font = `700 ${26 * s}px "Plex Arabic", sans-serif`; g.direction = 'ltr'; g.textAlign = 'center';
        g.fillText('a', X(106), Y(190)); g.fillText('b', X(250), Y(306)); g.fillText('c', X(268), Y(168));
        g.fillStyle = '#0068d6'; g.fillText('a² + b² = c²', X(372), Y(120));
      };
      const size = () => {
        const d = Math.min(devicePixelRatio || 1, 2); const w = c.clientWidth;
        if (c.width === Math.round(w * d)) return;
        const keep = dirty ? c.toDataURL() : null; const old = [c.width / d, c.height / d];
        c.width = Math.round(w * d); c.height = Math.round(c.clientHeight * d); g.setTransform(d, 0, 0, d, 0, 0);
        if (keep) { const im = new Image(); im.onload = () => g.drawImage(im, 0, 0, ...old); im.src = keep; } else demo();
      };
      const at = (e) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
      c.addEventListener('pointerdown', (e) => { last = at(e); c.setPointerCapture(e.pointerId); });
      c.addEventListener('pointermove', (e) => { if (!last) return; const p = at(e); line([last, p], color); last = p; dirty = true; });
      ['pointerup', 'pointercancel'].forEach((t) => c.addEventListener(t, () => { last = null; }));
      pens.forEach((p) => p.addEventListener('click', () => { press(pens, p); color = p.value; }));
      $('.clr', el).addEventListener('click', () => { g.clearRect(0, 0, c.clientWidth, c.clientHeight); dirty = true; });
      (document.fonts?.ready || Promise.resolve()).then(size);
      addEventListener('resize', size);
    },

    serp(el) {
      const [t, d] = $$('input, textarea', el);
      const cut = (s, n) => (s.length > n ? s.slice(0, n).trimEnd() + '…' : s);
      const run = () => {
        text($('.serp .t', el), cut(t.value, 60) || t.placeholder); text($('.serp .d', el), cut(d.value, 155) || d.placeholder);
        const outs = $$('.fld small', el);
        text(outs[0], `${t.value.length} من 60`); text(outs[1], `${d.value.length} من 155`);
      };
      [t, d].forEach((i) => i.addEventListener('input', run));
      run();
    },

    /* Four yes/no answers and an honest verdict */
    decide(el) {
      const btns = $$('.lessons button', el);
      const said = [['ابدأ بمنصة جاهزة', 'لا شيء في وضعك يستدعي بناء كاملًا. جرّب أولًا.'], ['الأقرب منصة جاهزة', 'سبب واحد لا يكفي غالبًا لتحمّل بناء وصيانة كاملين.'], ['ادرس الخيارين', 'اطلب عرضًا للبناء يشمل صيانة ثلاث سنوات، وقارنه بالاشتراك.'], ['البناء خيار جاد', 'ظروفك تسمح به. ابدأ بنطاق صغير واختبره.'], ['ابنِ منصتك', 'لديك الفريق والميزانية والوقت والسبب. البناء الخاص يناسبك أكثر منا.']];
      toggles(btns, (n) => { text($('[data-say]', el), said[n][0]); text($('[data-why]', el), said[n][1]); });
    },

    /* Percentage fee on sales; the fee comes from the page, not from here */
    fee(el) {
      const r = $('input', el); const pct = +el.dataset.pct;
      const run = () => {
        fill(r);
        const cut = r.value * pct / 100;
        text($('output', el), fmt(r.value) + ' ر.س');
        text($('[data-cut]', el), fmt(cut)); text($('[data-year]', el), fmt(cut * 12));
      };
      r.addEventListener('input', run);
      run();
    },

    /* What moves to Zamn: switch off what you do not have */
    move(el) {
      const btns = $$('.opts button', el);
      const run = () => btns.forEach((b) => { $(`li[data-k="${b.value}"]`, el).hidden = b.getAttribute('aria-pressed') !== 'true'; });
      toggles(btns, (n) => { run(); text($('.count', el), n ? `عدد بنود خطتك: ${n}` : 'اختر بندًا واحدًا على الأقل.'); });
    },

    /* The company timeline: the line fills as the page scrolls, and each year lights up when the line reaches it */
    years(el) {
      if (calm.matches) return;
      const items = $$('li', el);
      const wide = matchMedia('(min-width: 1068px)');
      const run = () => {
        const r = el.getBoundingClientRect();
        // wide: done when the block is centred. narrow: the line follows a point two thirds down the screen
        const p = wide.matches ? (innerHeight * .92 - r.top) / (innerHeight * .42 + r.height / 2) : (innerHeight * .68 - r.top) / r.height;
        const k = Math.min(1, Math.max(0, p));
        el.style.setProperty('--p', k.toFixed(4));
        items.forEach((li, i) => li.classList.toggle('is-on', k > 0 && (wide.matches ? k >= i / 7 : k * r.height >= li.offsetTop)));
      };
      el.classList.add('is-live');
      addEventListener('scroll', () => requestAnimationFrame(run), { passive: true });
      addEventListener('resize', run);
      run();
    },

    toc(el) {
      const links = $$('.toc a', el);
      const heads = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
      const run = () => {
        let i = heads.findIndex((h) => h.getBoundingClientRect().top > 140);
        i = i < 0 ? heads.length - 1 : Math.max(0, i - 1);
        links.forEach((a, k) => a.classList.toggle('is-now', k === i));
      };
      addEventListener('scroll', run, { passive: true });
      run();
    },
  };

  $$('[data-w]').forEach((el) => W[el.dataset.w]?.(el));
})();
