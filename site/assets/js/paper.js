/* Zamn free tools: certificates, evaluation form, attendance sheet, course plan, training needs, and the hub.
   Nothing typed here is sent anywhere. The organisation and the course (KEY), the plan (PLAN) and the skills (NEEDS) stay in this browser.
   Trainee names and the signature are never stored. No dependencies. */
(() => {
  'use strict';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const root = $('[data-paper]');
  if (!root) return;
  const TOOL = root.dataset.paper;
  const KEY = 'zamn-paper', PLAN = 'zamn-plan', NEEDS = 'zamn-needs';
  const KEEP = ['org', 'logo', 'color', 'course', 'trainer', 'start', 'end', 'hours'];
  const SAMPLE = { org: 'أكاديمية المهارات', course: 'أساسيات إدارة المشاريع', trainer: 'خالد العمري' };
  const NAMES = ['سارة أحمد', 'نورة السالم', 'فهد الحربي'];
  const MAX = 200;
  const asks = JSON.parse($('#paper-asks')?.textContent || '{}');

  /* ---------- Small helpers ---------- */
  const el = (tag, cls = '', ...kids) => { const n = document.createElement(tag); if (cls) n.className = cls; n.append(...kids.filter((k) => k !== null && k !== '')); return n; };
  const count = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n % 100 >= 3 && n % 100 <= 10 ? `${n} ${few}` : `${n} ${many}`);
  const press = (btns, v) => btns.forEach((b) => b.setAttribute('aria-pressed', String(b.value === v)));
  const day = new Intl.DateTimeFormat('ar-EG-u-nu-latn', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  const date = (s) => (/^\d{4}-\d\d-\d\d$/.test(s || '') ? day.format(new Date(`${s}T00:00:00Z`)) : '');
  const later = (fn, ms) => { let t; return () => { clearTimeout(t); t = setTimeout(fn, ms); }; };

  /* ---------- What is kept in this browser ---------- */
  const read = () => {
    try {
      const x = JSON.parse(localStorage.getItem(KEY)) || {};
      const out = Object.fromEntries(KEEP.filter((k) => typeof x[k] === 'string').map((k) => [k, x[k]]));
      if (out.logo && !out.logo.startsWith('data:image/')) delete out.logo;
      if (out.color && !/^#[0-9a-f]{6}$/i.test(out.color)) delete out.color;
      return out;
    } catch { return {}; }
  };
  const d = { org: '', logo: '', color: '#0068d6', course: '', trainer: '', start: '', end: '', hours: '', ...read() };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(KEEP.map((k) => [k, d[k]])))); } catch { /* private window: the tool works, nothing is kept */ } };
  const val = (k) => d[k].trim() || SAMPLE[k] || '';

  const fetchKept = (k) => { try { const v = JSON.parse(localStorage.getItem(k)); return v && typeof v === 'object' ? v : {}; } catch { return {}; } };
  const keep = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private window */ } };

  /* A chosen colour is darkened until it reads well on white paper */
  const ink = (hex) => {
    let c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    const lum = () => { const [r, g, b] = c.map((v) => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
    while (1.05 / (lum() + .05) < 4.6) c = c.map((v) => Math.floor(v * .94));
    return `rgb(${c.join(' ')})`;
  };

  /* ---------- Parts shared by the papers ---------- */
  const sheet = (cls, land) => { const s = el('div', `sheet ${cls}${land ? ' is-land' : ''}`); s.style.setProperty('--c', ink(d.color)); return s; };
  const picture = (src, cls) => { const i = el('img', cls); i.src = src; i.alt = ''; return i; };
  const brand = () => el('div', 'sh-brand', d.logo ? picture(d.logo, 'sh-logo') : null, el('b', '', val('org')));
  const period = () => { const a = date(d.start), b = date(d.end); return a && b && a !== b ? `من ${a} إلى ${b}` : a || b; };
  const hours = () => { const n = parseInt(d.hours, 10); return n > 0 ? count(n, 'ساعة واحدة', 'ساعتان', 'ساعات', 'ساعة') : ''; };
  const facts = (more = []) => el('dl', 'sh-facts', ...[['الدورة', val('course')], ['المدرّب', val('trainer')], ['التاريخ', period()], ['المدة', hours()], ...more].filter(([, v]) => v).map(([k, v]) => el('div', '', el('dt', '', k), el('dd', '', v.trim()))));
  const credit = (on) => (on ? el('p', 'sh-credit', 'صُممت على zamn.app') : null);

  /* Paper is laid out here first, at one fixed width, so the preview and the print break in the same places */
  const bench = el('div', 'paper-bench'); bench.setAttribute('aria-hidden', 'true'); document.body.append(bench);
  /* Safari can run this file before the styles and the font are ready, and then rows are measured wrong: draw once more after loading */
  const settle = (again) => { const go = () => document.fonts.ready.then(again); if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true }); };
  const fits = (box) => box.scrollHeight <= box.clientHeight + 1;

  /* ---------- Certificate ---------- */
  const KINDS = {
    done: { title: 'شهادة إتمام', lead: () => 'تُمنح هذه الشهادة إلى', text: () => `لإتمام دورة «${val('course')}»${hours() ? `، ومدتها ${hours()}` : ''}${when()}.` },
    here: { title: 'شهادة حضور', lead: () => 'تُمنح هذه الشهادة إلى', text: () => `لحضور دورة «${val('course')}»${when()}.` },
    thanks: { title: 'شهادة شكر', lead: () => `تتقدم ${val('org')} بالشكر إلى`, text: () => `على تقديم دورة «${val('course')}».` },
  };
  const when = () => { const a = date(d.start), b = date(d.end); return a && b && a !== b ? `، في الفترة من ${a} إلى ${b}` : a || b ? `، بتاريخ ${a || b}` : ''; };
  const LONG = 26;
  function certificate(name, o) {
    const s = sheet(`cert t-${o.look}`, true);
    const n = el('p', 'ct-name', name);
    if (name.length > LONG) n.style.setProperty('--fit', (LONG / name.length).toFixed(3));
    const sign = el('div', 'ct-sign', o.sign ? picture(o.sign, 'ct-ink') : el('span', 'ct-ink'), el('b', '', o.signer || 'اسم الموقّع'), el('span', '', o.role || 'الصفة'));
    s.append(el('div', 'ct-in', brand(), el('p', 'ct-title', KINDS[o.kind].title), el('p', 'ct-lead', KINDS[o.kind].lead()), n, el('p', 'ct-text', o.text || KINDS[o.kind].text()), sign));
    return s;
  }

  /* ---------- Evaluation form ---------- */
  const SCALE = ['أوافق بشدة', 'أوافق', 'محايد', 'لا أوافق', 'لا أوافق بشدة'];
  function evaluation(o) {
    const pages = [];
    let body;
    const open = () => {
      const s = sheet('form');
      body = el('div', 'sh-body');
      s.append(...(pages.length ? [] : [el('header', 'sh-head', brand(), el('p', 'sh-title', 'نموذج تقييم دورة تدريبية')), facts(), o.name ? el('p', 'sh-line', 'اسم المتدرب (اختياري)') : '']).filter(Boolean), body, credit(o.credit) || '');
      bench.append(s); pages.push(s);
    };
    const put = (n) => { body.append(n); if (!fits(body) && body.children.length > 1) { n.remove(); open(); body.append(n); } };
    open();
    const top = () => { const r = el('div', 'ev-row ev-top', el('span', '', 'ما رأيك في العبارات التالية؟')); SCALE.forEach((t) => r.append(el('i', '', t))); return r; };
    if (o.rows.length) put(top());
    o.rows.forEach(([id, t]) => { const r = el('div', 'ev-row', el('span', '', t)); r.dataset.ask = id; SCALE.forEach(() => r.append(el('i', '', el('u')))); put(r); });
    o.open.forEach(([id, t]) => { const r = el('div', 'ev-open', el('span', '', t), el('i'), el('i')); r.dataset.ask = id; put(r); });
    bench.replaceChildren();
    return pages;
  }

  /* ---------- Attendance sheet ---------- */
  function attendance(o) {
    const pages = [];
    const list = o.names.length ? o.names : Array.from({ length: o.blank }, () => '');
    const run = (days, label) => {
      const cols = days.length * o.per;
      const land = cols > 3;
      let from = 0;
      do {
        const s = sheet(`att${o.mark === 'sign' ? ' is-sign' : ''}`, land);
        const table = el('table'), head = el('thead'), rows = el('tbody'), body = el('div', 'sh-body', table);
        const th = (t, row = 1, col = 1, cls = '') => { const c = el('th', cls, t); c.rowSpan = row; c.colSpan = col; return c; };
        const two = o.per > 1 ? 2 : 1;
        const r1 = el('tr', '', th('م', two, 1, 'c-n'), th('اسم المتدرب', two, 1, 'c-name'), ...days.map((n) => th(`اليوم ${n}`, 1, o.per)), o.rate ? th('نسبة الحضور', two, 1, 'c-rate') : '');
        head.append(r1);
        if (two > 1) head.append(el('tr', '', ...days.flatMap(() => Array.from({ length: o.per }, (_, i) => th(cols > 12 ? `ج${i + 1}` : `الجلسة ${i + 1}`, 1, 1, 'c-s')))));
        table.append(head, rows);
        s.append(el('header', 'sh-head', brand(), el('p', 'sh-title', `كشف حضور المتدربين${label}`)), facts(label ? [['تاريخ اليوم', ' ']] : []), body,
          el('div', 'at-foot', el('span', '', 'اسم المشرف'), el('span', '', 'التوقيع'), el('span', '', 'ملاحظات')), credit(o.credit) || '');
        bench.append(s); pages.push(s);
        const first = from;
        while (from < list.length) {
          const r = el('tr', '', el('td', 'c-n', String(from + 1)), el('td', 'c-name', list[from]), ...Array.from({ length: cols }, () => el('td')), ...(o.rate ? [el('td')] : []));
          rows.append(r);
          if (!fits(body) && from > first) { r.remove(); break; }
          from += 1;
        }
      } while (from < list.length);
    };
    const all = Array.from({ length: o.days }, (_, i) => i + 1);
    if (o.split) all.forEach((n) => run([n], `: اليوم ${n}`)); else run(all, '');
    bench.replaceChildren();
    return pages;
  }

  /* ---------- Course plan ---------- */
  const TYPES = { talk: 'شرح', drill: 'تطبيق', chat: 'نقاش', rest: 'استراحة', test: 'تقييم' };
  const DAY = [['ترحيب وتعارف وأهداف اليوم', 'chat', 15], ['المحور الأول', 'talk', 40], ['تمرين على المحور الأول', 'drill', 25], ['استراحة', 'rest', 15], ['المحور الثاني', 'talk', 40], ['تمرين على المحور الثاني', 'drill', 30], ['مراجعة وأسئلة', 'test', 15]];
  const GOALS = ['يكتب خطة مشروع بمراحلها ومواعيدها', 'يرتّب المهام حسب الأولوية', 'يعدّ تقرير متابعة أسبوعيًا'];
  const mins = (n) => count(n, 'دقيقة واحدة', 'دقيقتان', 'دقائق', 'دقيقة');
  const clock = (s) => { const m = /^(\d\d):(\d\d)/.exec(s || ''); return m ? +m[1] * 60 + +m[2] : null; };
  const hour = (m) => { const h = Math.floor(m / 60) % 24; return `${h % 12 || 12}:${String(m % 60).padStart(2, '0')} ${h < 12 ? 'ص' : 'م'}`; };
  function plan(o) {
    const pages = [];
    let body;
    const open = () => {
      const s = sheet('plan');
      body = el('div', 'sh-body');
      if (!pages.length) s.append(el('header', 'sh-head', brand(), el('p', 'sh-title', 'خطة دورة تدريبية')), facts([['الفئة المستهدفة', o.who], ['متطلبات الحضور', o.need]]));
      s.append(body, credit(o.credit) || '');
      bench.append(s); pages.push(s);
    };
    const put = (n) => { body.append(n); if (fits(body) || body.children.length < 2) return false; n.remove(); open(); body.append(n); return true; };
    const row = (...t) => el('div', 'pl-row', ...t.map((v) => el('span', '', v)));
    open();
    put(el('div', 'pl-goals', el('b', '', 'في نهاية الدورة يستطيع المتدرب أن:'), el('ol', '', ...o.goals.map((g) => el('li', '', g)))));
    o.days.forEach((list, i) => {
      const top = (more = '') => { const r = row('الوقت', 'النشاط', 'النوع', 'المدة'); r.classList.add('pl-top'); return el('div', 'pl-day', el('b', '', `اليوم ${i + 1}${more}`), r); };
      let at = o.from, first = top();
      list.filter((r) => r[2] > 0).forEach(([t, k, m]) => {
        const r = row(hour(at), t.trim() || TYPES[k], TYPES[k], mins(m)); r.dataset.t = k; at += m;
        if (first) { first.append(r); put(first); first = null; } else if (put(r)) body.prepend(top(' (تتمة)'));
      });
    });
    bench.replaceChildren();
    return pages;
  }

  /* ---------- Training needs ---------- */
  function needs(o) {
    const pages = [];
    let body;
    const open = () => {
      const s = sheet('needs');
      body = el('div', 'sh-body');
      if (!pages.length) s.append(el('header', 'sh-head', brand(), el('p', 'sh-title', 'نموذج الاحتياجات التدريبية')),
        el('dl', 'sh-facts', ...[...(o.name ? ['اسم الموظف'] : []), 'القسم', 'المسمى الوظيفي', 'التاريخ'].map((k) => el('div', '', el('dt', '', k), el('dd')))));
      s.append(body, credit(o.credit) || '');
      bench.append(s); pages.push(s);
    };
    const put = (n) => { body.append(n); if (!fits(body) && body.children.length > 1) { n.remove(); open(); body.append(n); } };
    const five = (cls) => el('span', `nd-five ${cls}`, ...[1, 2, 3, 4, 5].map((n) => el('u', '', String(n))));
    open();
    if (o.rows.length) put(el('div', 'nd-row ev-top', el('span', '', 'المهارة'), el('i', '', 'أهميتها لعملي'), el('i', '', 'مستواي الحالي')));
    o.rows.forEach(([id, t]) => { const r = el('div', 'nd-row', el('span', '', t), five(''), five('')); r.dataset.ask = id; put(r); });
    if (o.rows.length) put(el('p', 'nd-key', 'ضع دائرة حول رقم في كل خانة: 1 منخفض، و5 مرتفع.'));
    o.open.forEach(([id, t]) => { const r = el('div', 'ev-open', el('span', '', t), el('i'), el('i')); r.dataset.ask = id; put(r); });
    bench.replaceChildren();
    return pages;
  }

  /* ---------- The hub: one course name on three papers ---------- */
  if (TOOL === 'hub') {
    const field = $('[data-k="course"]', root);
    const spots = Object.fromEntries($$('[data-spot]', root).map((x) => [x.dataset.spot, x]));
    const draw = () => {
      spots.cert.replaceChildren(certificate(NAMES[0], { kind: 'done', look: 'formal', signer: SAMPLE.trainer, role: 'مدير التدريب' }));
      spots.form.replaceChildren(evaluation({ rows: asks.rows, open: asks.open, credit: false })[0]);
      spots.att.replaceChildren(attendance({ names: [], blank: 12, days: 3, per: 2, mark: 'tick', credit: false })[0]);
    };
    field.value = d.course;
    field.addEventListener('input', () => { d.course = field.value; save(); draw(); });
    draw();
    settle(draw);
    return;
  }

  /* ---------- The editor ---------- */
  const view = $('.pv', root), tag = $('.pv-tag', root), out = el('div', 'paper-out');
  const say = $('.ed-say', root);
  const x = (k) => $(`[data-x="${k}"]`, root);
  const txt = (k) => (x(k)?.value || '').trim();
  const on = (k) => !!x(k)?.checked;
  const pick = {};
  let at = 0, pages = [];
  document.body.append(out);

  const names = () => (x('names')?.value || '').split('\n').map((n) => n.replace(/\t+/g, ' ').replace(/^\s*\d+\s*[-.)،]\s*/, '').replace(/\s+/g, ' ').trim()).filter(Boolean);

  const P = {
    cert: {
      sign: '', own: false,
      opts() { return { kind: pick.kind, look: pick.look, sign: this.sign, signer: txt('signer'), role: txt('role'), text: this.own ? txt('text') : '' }; },
      list() { const n = names().slice(0, MAX); return n.length ? n : pick.kind === 'thanks' && d.trainer.trim() ? [d.trainer.trim()] : []; },
      draw() {
        const all = names(), list = this.list(), shown = list.length ? list : NAMES;
        if (!this.own) x('text').value = KINDS[pick.kind].text();
        at = Math.min(at, shown.length - 1);
        pages = [certificate(shown[at], this.opts())];
        $('[data-count]', root).textContent = !list.length ? '' : count(list.length, 'شهادة واحدة', 'شهادتان', 'شهادات', 'شهادة');
        $('[data-at]', root).textContent = `${at + 1} من ${shown.length}`;
        view.style.setProperty('--more', Math.min(2, shown.length - 1));
        $$('[data-go]', root).forEach((b) => { b.disabled = b.dataset.go === '1' ? at >= shown.length - 1 : at <= 0; });
        const twice = [...new Set(all.filter((n, i) => all.indexOf(n) !== i))];
        note('over', all.length > MAX);
        note('twice', twice.length > 0, `${twice.length === 1 ? 'تكرر هذا الاسم' : 'تكررت هذه الأسماء'}: ${twice.slice(0, 5).join('، ')}.`);
        note('long', shown[at].length > LONG);
      },
      sample() { return !this.list().length; },
      check() { return this.list().length ? '' : 'names'; },
      print() { return this.list().map((n) => certificate(n, this.opts())); },
      file: () => `شهادات ${val('course')}`,
    },
    eval: {
      extra: [],
      opts() {
        const live = new Set($$('[data-asks] input', root).filter((i) => i.checked && !i.closest('[hidden]')).map((i) => i.value));
        const all = [...asks.rows.filter(([id]) => live.has(id)), ...this.extra.filter(([id]) => live.has(id))];
        return { rows: all, open: asks.open.filter(([id]) => live.has(id)), name: on('name'), credit: on('credit') };
      },
      draw() {
        $$('[data-mode]', root).forEach((g) => { g.hidden = g.dataset.mode !== pick.mode; });
        const file = $('[data-word]', root); file.href = file.dataset.word.replace('*', pick.mode);
        pages = this.paper(this.opts());
        note('over', pages.length > 1);
      },
      sample: () => false,
      check() { const o = this.opts(); return o.rows.length + o.open.length ? '' : 'asks'; },
      print() { return this.paper(this.opts()); },
      paper: TOOL === 'needs' ? needs : evaluation,
      file: () => (TOOL === 'needs' ? `الاحتياجات التدريبية ${val('org')}` : `تقييم ${val('course')}`),
    },
    att: {
      opts() {
        const n = (k, hi) => Math.min(hi, Math.max(1, parseInt(x(k).value, 10) || 1));
        return { names: names().slice(0, MAX), blank: +pick.blank, days: n('days', 10), per: n('per', 3), mark: pick.mark, rate: on('rate'), split: on('split'), credit: on('credit') };
      },
      draw() {
        const o = this.opts();
        ranges();
        pages = attendance(o);
        $('[data-count]', root).textContent = `${o.names.length ? count(o.names.length, 'متدرب واحد', 'متدربان', 'متدربين', 'متدربًا') : `${o.blank} صفًا فارغًا`}، ${count(pages.length, 'ورقة واحدة', 'ورقتان', 'أوراق', 'ورقة')}`;
        note('tight', o.mark === 'sign' && !o.split && o.days * o.per > 8);
        note('over', names().length > MAX);
      },
      sample: () => false,
      check: () => '',
      print() { return attendance(this.opts()); },
      file: () => `كشف حضور ${val('course')}`,
    },
    plan: {
      goals: ['', '', ''], days: [], opened: new Set([0]),
      load() {
        const s = fetchKept(PLAN), text = (v, n) => (typeof v === 'string' ? v.slice(0, n) : '');
        if (Array.isArray(s.goals)) this.goals = s.goals.slice(0, 6).map((g) => text(g, 140));
        while (this.goals.length < 3) this.goals.push('');
        if (Array.isArray(s.days)) this.days = s.days.slice(0, 5).filter(Array.isArray).map((list) => list.slice(0, 30).filter(Array.isArray).map(([t, k, m]) => [text(t, 90), k in TYPES ? k : 'talk', Math.min(600, Math.max(0, parseInt(m, 10) || 0))]));
        if (!this.days.length) this.days = [DAY.map((r) => [...r])];
        x('days').value = Math.min(5, Math.max(1, parseInt(s.n, 10) || 1));
        for (const k of ['who', 'need']) x(k).value = text(s[k], 90);
        for (const k of ['from', 'to']) if (clock(s[k]) !== null) x(k).value = s[k].slice(0, 5);
      },
      shown() { const n = +x('days').value; while (this.days.length < n) this.days.push(DAY.map((r) => [...r])); return this.days.slice(0, n); },
      real() { return this.goals.map((g) => g.trim()).filter(Boolean); },
      opts() { const g = this.real(); return { goals: g.length ? g : GOALS, who: txt('who'), need: txt('need'), days: this.shown(), from: clock(x('from').value) ?? 540, credit: on('credit') }; },
      draw() {
        ranges();
        if ($$('.day', root).length !== +x('days').value) this.build();
        this.state();
        pages = plan(this.opts());
        at = Math.min(at, pages.length - 1);
        $('[data-at]', root).textContent = `${at + 1} من ${pages.length}`;
        $$('[data-go]', root).forEach((b) => { b.disabled = b.dataset.go === '1' ? at >= pages.length - 1 : at <= 0; });
        note('vague', this.real().some((g) => /^(أن\s+)?(يفهم|يعرف|يدرك|يتعلم|يتعلّم|يلم)(\s|$)/.test(g)));
        keep(PLAN, { goals: this.goals, days: this.days, n: x('days').value, who: x('who').value, need: x('need').value, from: x('from').value, to: x('to').value });
      },
      /* The strip of each day: every activity is as wide as its minutes, and time past the end of the day is marked */
      state() {
        const from = clock(x('from').value), to = clock(x('to').value), room = from === null || to === null ? 0 : to - from;
        note('clock', room <= 0);
        this.shown().forEach((list, i) => {
          const box = $$('.day', root)[i], used = list.reduce((s, r) => s + r[2], 0), wide = Math.max(used, room, 1);
          const bar = $('.day-bar', box);
          bar.replaceChildren(...list.filter((r) => r[2] > 0).map(([, k, m]) => { const s = el('i'); s.dataset.t = k; s.style.width = `${(m / wide) * 100}%`; return s; }));
          bar.style.setProperty('--end', `${(Math.max(room, 0) / wide) * 100}%`);
          bar.classList.toggle('is-over', room > 0 && used > room);
          const left = room - used, st = $('.day-left', box);
          st.textContent = room <= 0 ? '' : left > 0 ? `بقي ${mins(left)} في هذا اليوم.` : left < 0 ? `زاد اليوم ${mins(-left)}. قصّر نشاطًا أو أخّر وقت النهاية.` : 'اكتمل وقت اليوم.';
          st.classList.toggle('warn', left < 0);
          $('.day-sum', box).replaceChildren(...Object.keys(TYPES).map((k) => [k, list.filter((r) => r[1] === k).reduce((s, r) => s + r[2], 0)]).filter(([, m]) => m).map(([k, m]) => { const li = el('li', '', `${TYPES[k]} ${mins(m)}`); li.dataset.t = k; return li; }));
          let now = from ?? 540;
          $$('.act', box).forEach((r, j) => { $('.act-at', r).textContent = hour(now); now += list[j][2]; });
        });
      },
      build(focus) {
        const icon = { up: 'M6 14l6-6 6 6', down: 'M6 10l6 6 6-6', off: 'M7 7l10 10M17 7L7 17' };
        const small = (k, label, dead, go) => { const b = el('button', 'act-b'); b.type = 'button'; b.dataset.do = k; b.setAttribute('aria-label', label); b.disabled = dead; b.innerHTML = `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icon[k]}"/></svg>`; b.addEventListener('click', go); return b; };
        const word = (t, go) => { const b = el('button', 'txt-btn', t); b.type = 'button'; b.addEventListener('click', go); return b; };
        const days = this.shown();
        $('[data-days]', root).replaceChildren(...days.map((list, i) => {
          const redo = (f) => { this.build(f); draw(); };
          const rowsBox = el('ol', 'acts', ...list.map((r, j) => {
            const name = el('input'), kind = el('select'), time = el('input'), id = `${j + 1} في اليوم ${i + 1}`;
            name.type = 'text'; name.value = r[0]; name.maxLength = 90; name.placeholder = 'اسم النشاط'; name.setAttribute('aria-label', `النشاط ${id}`);
            Object.entries(TYPES).forEach(([k, t]) => kind.append(new Option(t, k, false, k === r[1]))); kind.setAttribute('aria-label', `نوع النشاط ${id}`);
            time.type = 'number'; time.min = 0; time.max = 600; time.step = 5; time.inputMode = 'numeric'; time.value = r[2]; time.setAttribute('aria-label', `مدة النشاط ${id} بالدقائق`);
            name.addEventListener('input', () => { r[0] = name.value; soon(); });
            kind.addEventListener('change', () => { r[1] = kind.value; draw(); });
            time.addEventListener('input', () => { r[2] = Math.min(600, Math.max(0, parseInt(time.value, 10) || 0)); this.state(); soon(); });
            const move = (d) => () => { list.splice(j + d, 0, list.splice(j, 1)[0]); redo([i, j + d, d < 0 ? 'up' : 'down']); };
            return el('li', 'act', el('span', 'act-at'), name, kind, el('label', 'act-m', time, el('span', '', 'دقيقة')),
              el('span', 'act-do', small('up', `حرّك النشاط ${id} لأعلى`, j === 0, move(-1)), small('down', `حرّك النشاط ${id} لأسفل`, j === list.length - 1, move(1)), small('off', `احذف النشاط ${id}`, list.length < 2, () => { list.splice(j, 1); redo([i, Math.max(0, j - 1), 'off']); })));
          }));
          const box = el('details', 'day', el('summary', '', el('b', '', `اليوم ${i + 1}`), el('span', 'day-bar')), el('ul', 'day-sum'), el('p', 'hint day-left'), rowsBox,
            el('div', 'day-do', list.length < 30 ? word('أضف نشاطًا', () => { list.push(['', 'talk', 15]); redo([i, list.length - 1, 'name']); }) : null, i ? word('انسخ اليوم السابق', () => { this.days[i] = this.days[i - 1].map((r) => [...r]); redo([i, 0, 'name']); }) : null));
          box.open = this.opened.has(i);
          box.addEventListener('toggle', () => { if (box.open) this.opened.add(i); else this.opened.delete(i); });
          return box;
        }));
        if (focus) { const r = $$('.act', $$('.day', root)[focus[0]])[focus[1]], b = r && $(`[data-do="${focus[2]}"]`, r); (b && !b.disabled ? b : r && $('input', r))?.focus(); }
      },
      fields() {
        const box = $('[data-goals]', root);
        box.replaceChildren(...this.goals.map((g, i) => {
          const f = el('input'); f.type = 'text'; f.value = g; f.maxLength = 140; f.placeholder = GOALS[i] || ''; f.setAttribute('aria-label', `الهدف ${i + 1}`);
          f.addEventListener('input', () => { this.goals[i] = f.value; clear(box); soon(); });
          f.addEventListener('focus', () => { this.last = i; });
          return el('div', 'fld', f);
        }));
        $('[data-goal-add]', root).hidden = this.goals.length >= 6;
      },
      start() {
        this.load(); this.fields();
        $('[data-goal-add]', root).addEventListener('click', () => { this.goals.push(''); this.fields(); $$('[data-goals] input', root).pop().focus(); });
        $$('[data-verb]', root).forEach((b) => b.addEventListener('click', () => {
          const blank = this.goals.findIndex((g) => !g.trim()), i = this.last !== undefined && !this.goals[this.last]?.trim() ? this.last : blank;
          const f = $$('[data-goals] input', root)[i < 0 ? this.last ?? 0 : i];
          f.value = `${b.dataset.verb} ${i < 0 ? f.value.replace(/^\S+\s*/, '') : ''}`; f.dispatchEvent(new Event('input')); f.focus();
        }));
      },
      forget() { this.goals = ['', '', '']; this.days = []; this.opened = new Set([0]); $('[data-days]', root).replaceChildren(); x('from').value = '09:00'; x('to').value = '12:00'; at = 0; this.load(); this.fields(); },
      turn: true,
      sample() { return !this.real().length; },
      check() { return this.real().length ? '' : 'goals'; },
      print() { return plan(this.opts()); },
      file: () => `خطة ${val('course')}`,
    },
  }[TOOL === 'needs' ? 'eval' : TOOL];
  const MUST = TOOL === 'needs' ? ['org'] : ['org', 'course'];

  function ranges() { $$('output[data-for]', root).forEach((t) => { const r = x(t.dataset.for); t.textContent = r.value; r.style.setProperty('--f', `${((r.value - r.min) / (r.max - r.min)) * 100}%`); }); }

  function note(k, show, t) { const n = $(`[data-note="${k}"]`, root); if (!n) return; if (t && show) n.textContent = t; n.hidden = !show; }

  function draw() {
    P.draw();
    const page = pages[P.turn ? at : 0];
    view.replaceChildren(page);
    view.classList.toggle('is-tall', !page.classList.contains('is-land'));
    tag.hidden = !(P.sample() || MUST.some((k) => !d[k].trim()));
    if (TOOL === 'needs') P.keep();
    if (big.open) enlarge();
  }
  const soon = later(draw, 140);

  /* ---------- Fields ---------- */
  $$('[data-k]', root).forEach((f) => {
    f.value = d[f.dataset.k];
    f.addEventListener('input', () => { d[f.dataset.k] = f.value; clear(f); save(); if (f.dataset.k === 'color') swatch(); soon(); });
  });
  $$('[data-x]', root).forEach((f) => f.addEventListener(f.type === 'checkbox' ? 'change' : 'input', () => {
    if (f.dataset.x === 'text') { P.own = !!f.value.trim(); $('[data-reset]', root).hidden = !P.own; }
    clear(f); soon();
  }));
  $$('[data-pick]', root).forEach((g) => {
    const btns = $$('button', g);
    pick[g.dataset.pick] = btns.find((b) => b.getAttribute('aria-pressed') === 'true').value;
    btns.forEach((b) => b.addEventListener('click', () => { pick[g.dataset.pick] = b.value; press(btns, b.value); draw(); }));
  });
  const colours = $$('[data-colour]', root);
  function swatch() { colours.forEach((b) => b.setAttribute('aria-pressed', String(b.value === d.color))); }
  colours.forEach((b) => b.addEventListener('click', () => { d.color = b.value; $('[data-k="color"]', root).value = b.value; swatch(); save(); draw(); }));
  swatch();
  $('[data-reset]', root)?.addEventListener('click', (e) => { P.own = false; e.currentTarget.hidden = true; draw(); x('text').focus(); });
  $$('[data-go]', root).forEach((b) => b.addEventListener('click', () => {
    at += +b.dataset.go; draw();
    view.classList.remove('is-next'); void view.offsetWidth; view.classList.add('is-next');
  }));

  /* Pictures are made smaller here, in the browser, before they are used */
  function shrink(file) {
    return new Promise((yes, no) => {
      if (!/^image\/(png|jpeg|webp)$/.test(file.type) || file.size > 5 * 1024 * 1024) { no(); return; }
      const r = new FileReader(), i = new Image();        // a data address: the site's security policy blocks blob: pictures
      i.onerror = r.onerror = no;
      i.onload = () => {
        const k = Math.min(1, 600 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement('canvas');
        c.width = Math.max(1, Math.round(i.naturalWidth * k)); c.height = Math.max(1, Math.round(i.naturalHeight * k));
        c.getContext('2d').drawImage(i, 0, 0, c.width, c.height);
        yes(c.toDataURL('image/png'));
      };
      r.onload = () => { i.src = r.result; };
      r.readAsDataURL(file);
    });
  }
  $$('[data-file]', root).forEach((f) => {
    const k = f.dataset.file, off = $(`[data-off="${k}"]`, root), err = $(`#e-${k}`);
    const set = (v) => { if (k === 'logo') { d.logo = v; save(); } else P.sign = v; off.hidden = !v; draw(); };
    off.hidden = k !== 'logo' || !d.logo;
    f.addEventListener('change', async () => {
      const file = f.files[0]; f.value = '';
      if (!file) return;
      try { set(await shrink(file)); err.hidden = true; } catch { err.hidden = false; }
    });
    off.addEventListener('click', () => { set(''); f.focus(); });
  });

  /* Evaluation: remove a question on the paper itself, or add one */
  if (TOOL === 'eval' || TOOL === 'needs') {
    view.addEventListener('click', (e) => { const r = e.target.closest('[data-ask]'); const box = r && $(`[data-asks] input[value="${r.dataset.ask}"]`, root); if (box) { box.checked = false; draw(); } });
    $('[data-asks]', root).addEventListener('change', () => { clear($('[data-asks]', root)); draw(); });
    const own = (t, live = true) => {
      const id = `own${P.extra.length}`; P.extra.push([id, t]);
      const box = el('input'); box.type = 'checkbox'; box.value = id; box.checked = live;
      const g = $('[data-own]', root); g.hidden = false; g.append(el('label', 'ck', box, el('span', '', t)));
    };
    const add = () => {
      const f = x('add'), t = f.value.trim();
      if (!t) { f.focus(); return; }
      own(t); f.value = ''; f.focus(); draw();
    };
    if (TOOL === 'needs') {
      const boxes = () => $$('[data-asks] input', root), kept = fetchKept(NEEDS), off = Array.isArray(kept.off) ? kept.off : [];
      (Array.isArray(kept.extra) ? kept.extra : []).slice(0, 20).filter((t) => typeof t === 'string').forEach((t) => own(t.slice(0, 120)));
      boxes().forEach((b) => { if (off.includes(b.value)) b.checked = false; });
      const team = $$('[data-pick="mode"] button', root).find((b) => b.value === kept.team);
      if (team) { pick.mode = team.value; press($$('[data-pick="mode"] button', root), team.value); }
      P.keep = () => keep(NEEDS, { team: pick.mode, off: boxes().filter((b) => !b.checked).map((b) => b.value), extra: P.extra.map(([, t]) => t) });
      P.forget = () => { P.extra = []; $$('[data-own] label', root).forEach((l) => l.remove()); $('[data-own]', root).hidden = true; boxes().forEach((b) => { b.checked = true; }); };
    }
    $('[data-add]', root).addEventListener('click', add);
    x('add').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); add(); } });
  }

  /* ---------- Larger preview ---------- */
  const big = $('.pv-big', root);
  const enlarge = () => { const all = TOOL === 'cert' ? pages : pages.slice(0, 20); $('.pv-pages', big).replaceChildren(...all.map((p) => el('div', 'pv-page', p.cloneNode(true)))); };
  $('.pv-open', root).addEventListener('click', () => { enlarge(); big.showModal(); });
  big.addEventListener('click', (e) => { if (e.target === big || e.target.closest('.pv-close')) big.close(); });
  big.addEventListener('close', () => $('.pv-pages', big).replaceChildren());

  /* ---------- Print ---------- */
  function clear(f) { f.removeAttribute('aria-invalid'); const e = $(`#e-${f.dataset.k || f.dataset.x || 'asks'}`); if (e) e.hidden = true; }
  const missing = () => MUST.find((k) => !d[k].trim()) || P.check();
  const title = document.title, rule = el('style');
  document.head.append(rule);
  function fill() {
    const all = P.print();
    rule.textContent = `@page { size: A4 ${all[0].classList.contains('is-land') ? 'landscape' : 'portrait'}; margin: 0; }`;
    out.replaceChildren(...all);
    document.documentElement.classList.add('has-paper');
  }
  $('.ed-print', root).addEventListener('click', async () => {
    const m = missing();
    if (m) {
      const f = $(`[data-k="${m}"], [data-x="${m}"], [data-${m}]`, root), e = $(`#e-${m}`);
      e.hidden = false; f.setAttribute('aria-invalid', 'true');
      (f.matches('input, textarea') ? f : $('input', f)).focus();
      return;
    }
    say.textContent = 'نجهّز الأوراق…';
    fill();
    await Promise.all($$('img', out).slice(0, 4).map((i) => i.decode().catch(() => {})));
    document.title = P.file().replace(/[\\/:*?"<>|]/g, '-');
    say.textContent = '';
    window.print();
  });
  addEventListener('beforeprint', () => { if (!out.firstChild && !missing()) fill(); });     // the browser's own print command
  addEventListener('afterprint', () => { document.title = title; out.replaceChildren(); rule.textContent = ''; document.documentElement.classList.remove('has-paper'); });

  /* ---------- Forget ---------- */
  $('.ed-wipe', root).addEventListener('click', () => {
    if (!confirm('هل تحذف كل ما حفظته الأدوات على هذا الجهاز؟')) return;
    try { [KEY, PLAN, NEEDS].forEach((k) => localStorage.removeItem(k)); } catch { /* nothing was kept */ }
    KEEP.forEach((k) => { d[k] = k === 'color' ? '#0068d6' : ''; });
    $$('[data-k]', root).forEach((f) => { f.value = d[f.dataset.k]; });
    $('[data-off="logo"]', root).hidden = true; P.forget?.(); swatch(); draw();
    say.textContent = 'حُذفت بياناتك من هذا الجهاز.';
  });

  P.start?.();
  draw();
  settle(draw);
})();

/* Attendance rate: sessions attended out of all sessions */
document.querySelectorAll('[data-rate]').forEach((box) => {
  const [all, came] = box.querySelectorAll('input'), [a, c] = box.querySelectorAll('output'), show = box.querySelector('[data-pct]');
  const run = () => {
    came.max = all.value; if (+came.value > +all.value) came.value = all.value;
    a.textContent = all.value; c.textContent = came.value;
    const p = Math.round((came.value / all.value) * 100);
    show.textContent = `${p}%`; box.style.setProperty('--v', p / 100);
    [all, came].forEach((r) => r.style.setProperty('--f', `${((r.value - r.min) / (r.max - r.min || 1)) * 100}%`));
  };
  [all, came].forEach((r) => r.addEventListener('input', run));
  run();
});

/* Skill gaps: importance minus the level today, largest first */
document.querySelectorAll('[data-gap]').forEach((box) => {
  const list = box.querySelector('ol'), rows = [...list.children], sets = [...box.querySelectorAll('[data-skill]')];
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const run = (move) => {
    sets.forEach((s, i) => {
      const [need, now] = s.querySelectorAll('input');
      [need, now].forEach((r) => { r.closest('label').querySelector('output').textContent = (+r.value).toFixed(1); r.style.setProperty('--f', `${((r.value - r.min) / (r.max - r.min)) * 100}%`); });
      const g = Math.max(0, need.value - now.value);
      rows[i].gap = +g.toFixed(1); rows[i].querySelector('b').textContent = rows[i].gap ? rows[i].gap.toFixed(1) : 'لا فجوة'; rows[i].querySelector('i').style.setProperty('--v', g / 4);
    });
    const from = rows.map((r) => r.offsetTop), order = [...rows].sort((a, b) => b.gap - a.gap);
    if (order.every((r, i) => r === list.children[i])) return;
    list.append(...order);
    if (move && !calm.matches) rows.forEach((r, i) => r.animate([{ transform: `translateY(${from[i] - r.offsetTop}px)` }, { transform: 'none' }], { duration: 380, easing: 'cubic-bezier(.16, 1, .3, 1)' }));
  };
  box.addEventListener('input', () => run(true));
  run(false);
});
