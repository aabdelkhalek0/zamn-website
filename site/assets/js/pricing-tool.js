/* Zamn free tools: course price and break-even. The numbers stay in the open page: nothing is stored or sent. No dependencies. */
(() => {
  'use strict';
  const root = document.querySelector('[data-price]');
  if (!root) return;
  const $ = (s) => root.querySelector(s);
  const $$ = (s) => Array.from(root.querySelectorAll(s));
  const VAT = .15, SEATS = 50;
  const fmt = new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 });
  const tail = (n) => (n % 1 ? 11 : n % 100);
  const sar = (n) => `${fmt.format(n)} ${tail(n) >= 3 && tail(n) <= 10 ? 'ريالات' : tail(n) > 10 ? 'ريالًا' : 'ريال'}`;
  const many = (n, one, two, few, lots, whole) => (n === 1 ? one : n === 2 ? two : `${fmt.format(n)} ${tail(n) >= 3 && tail(n) <= 10 ? few : tail(n) > 10 ? lots : whole}`);
  const people = (n) => many(n, 'متدرب واحد', 'متدربين', 'متدربين', 'متدربًا', 'متدرب');
  const sales = (n) => many(n, 'عملية بيع واحدة', 'عمليتي بيع', 'عمليات بيع', 'عملية بيع', 'عملية بيع');

  const slide = $('[data-try]'), seats = $('.seats'), say = $('.ed-say');
  let mode = 'room', tried = null, goal = 0, report = '';
  const num = (k) => { const f = $(`[data-n="${k}"]`); return f.closest('[hidden]') ? 0 : Math.max(0, parseFloat(f.value) || 0); };
  const put = (k, t) => { const n = $(`[data-out="${k}"]`); n.textContent = t; n.hidden = !t; };

  function read() {
    const taxed = $('[data-n="vat"]').checked;
    const v = { fixed: ['trainer', 'hall', 'film', 'ads', 'other'].reduce((s, k) => s + num(k), 0), each: num('each'), n: Math.min(100000, Math.floor(num('count'))), profit: num('profit') };
    v.keep = 1 - (num('fee') / 100) * (taxed ? 1 + VAT : 1);        // the payment fee is taken from what the trainee pays, tax included
    return { ...v, taxed };
  }

  function draw() {
    const v = read(), video = mode === 'video';
    const wrong = !v.n ? (video ? 'اكتب عدد المبيعات المتوقع.' : 'اكتب عدد المتدربين المتوقع.') : v.keep <= 0 ? 'راجع نسبة رسوم الدفع.' : v.fixed + v.each + v.profit <= 0 ? 'اكتب تكاليفك أو الربح الذي تريده.' : '';
    root.classList.toggle('is-off', !!wrong);
    put('wrong', wrong);
    report = '';
    if (wrong) { $$('[data-sum]').forEach((s) => { s.textContent = '—'; }); return; }

    goal = Math.ceil(+(((v.fixed + v.profit) / v.n + v.each) / v.keep / 10).toFixed(6)) * 10;
    if (tried === null) {
      slide.min = Math.max(0, Math.floor(goal / 20) * 10); slide.max = Math.max(20, goal * 2); slide.value = goal;
    }
    const price = tried === null ? goal : tried;
    slide.style.setProperty('--f', `${((price - slide.min) / (slide.max - slide.min || 1)) * 100}%`);
    slide.setAttribute('aria-valuetext', sar(price));
    const net = price * v.keep - v.each;
    const even = v.fixed === 0 ? 0 : net > 0 ? Math.ceil(+(v.fixed / net).toFixed(6)) : Infinity;
    $$('[data-sum]').forEach((s) => { s.textContent = sar(price); });
    put('vat', v.taxed ? `يدفع المتدرب ${sar(+(price * (1 + VAT)).toFixed(2))} شاملة الضريبة.` : '');
    put('goal', price !== goal ? `السعر الذي يحقق هدفك ${sar(goal)}.` : '');
    $('[data-back]').hidden = price === goal;

    const line = even === Infinity || net <= 0 ? 'هذا السعر لا يغطي تكلفة المتدرب الواحد.'
      : even === 0 ? 'لا توجد تكاليف ثابتة، فكل متدرب يضيف إلى ربحك.'
        : even > v.n ? `تحتاج إلى ${(video ? sales : people)(even)} لتغطية التكلفة، وعددك المتوقع ${fmt.format(v.n)}.`
          : video ? `عملية البيع رقم ${fmt.format(even)} تغطي التكلفة، وما بعدها ربح.` : `المقعد ${fmt.format(even)} يغطي التكلفة، وما بعده ربح.`;
    put('even', line);
    $('[data-out="even"]').classList.toggle('is-bad', even > v.n || net <= 0);

    const k = Math.ceil(v.n / SEATS), m = Math.ceil(v.n / k);
    while (seats.children.length > m) seats.lastChild.remove();
    while (seats.children.length < m) seats.append(document.createElement('i'));
    const edge = Math.ceil(even / k) - 1;
    Array.from(seats.children).forEach((s, i) => { s.className = net <= 0 || i < edge ? '' : i === edge ? 'is-even' : 'is-gain'; });
    put('scale', k > 1 ? `كل مربع يمثل ${(video ? sales : people)(k)}.` : '');

    const cases = [Math.max(1, Math.floor(v.n / 2)), v.n, Math.ceil(v.n * 1.25)].map((n) => {
      const g = Math.round(Math.abs(n * net - v.fixed)), up = n * net >= v.fixed;
      return [n, g ? `${up ? 'ربح' : 'خسارة'} ${sar(g)}` : 'لا ربح ولا خسارة', up || !g];
    });
    $$('[data-case]').forEach((c, i) => { $$('[data-case] small')[i].textContent = (video ? sales : people)(cases[i][0]).replace(/^متدربين$/, 'متدربان').replace(/^عمليتي بيع$/, 'عمليتا بيع'); $$('[data-case] b')[i].textContent = cases[i][1]; c.classList.toggle('is-loss', !cases[i][2]); });
    report = [`سعر المتدرب: ${sar(price)}${v.taxed ? ' قبل الضريبة' : ''}`, $('[data-out="vat"]').textContent, line, ...cases.map(([n, t]) => `${video ? 'المبيعات' : 'المتدربون'} ${fmt.format(n)}: ${t}`), 'نتيجة تقديرية من zamn.app'].filter(Boolean).join('\n');
  }

  function shape() {
    $$('[data-for]').forEach((f) => { f.hidden = !f.dataset.for.split(' ').includes(mode); });
    $$('[data-video]').forEach((s) => { s.dataset.base ??= s.textContent; s.textContent = mode === 'video' ? s.dataset.video : s.dataset.base; });
  }
  const changed = () => { tried = null; say.textContent = ''; $('.pv-tag').hidden = true; draw(); };
  $$('[data-n]').forEach((f) => f.addEventListener('input', changed));
  $$('[data-pick] button').forEach((b, _, all) => b.addEventListener('click', () => {
    mode = b.value; all.forEach((o) => o.setAttribute('aria-pressed', String(o === b))); shape(); tried = null; draw();
  }));
  slide.addEventListener('input', () => { tried = +slide.value; say.textContent = ''; draw(); });
  $('[data-back]').addEventListener('click', () => { tried = null; draw(); slide.focus(); });
  $('[data-clear]').addEventListener('click', () => { $$('[data-n]').forEach((f) => { if (f.type === 'checkbox') f.checked = false; else f.value = ''; }); changed(); $('[data-n="trainer"]').focus(); });
  $('[data-copy]').addEventListener('click', async () => {
    if (!report) { say.textContent = $('[data-out="wrong"]').textContent; return; }
    try { await navigator.clipboard.writeText(report); say.textContent = 'نُسخت النتيجة.'; } catch { say.textContent = 'تعذّر النسخ. حدد الأرقام وانسخها بنفسك.'; }
  });
  shape(); draw();
})();
