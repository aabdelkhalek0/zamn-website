/* Browser checks for design/quality-checklist.md: accessibility, layout and touch.
   1. Start "zamn-site" and "zamn-audit" from .claude/launch.json and open any site page.
   2. In the console:
      const s = document.createElement('script'); s.src = 'http://localhost:4174/audit.js?' + Date.now(); document.head.append(s); await new Promise((r) => { s.onload = r; });
      zamnAudit.group(await zamnAudit.run({ width: 375, height: 812, theme: 'light' }))
   Returns { page: [problems] }. An empty object means no problem was found. */
(() => {
const PAGES = '404 about ai free-tools course-certificate course-evaluation-form attendance-sheet course-pricing-calculator course-plan training-needs-assessment blog blog/هرم-بلوم blog/الويبنار-الرقمي blog/build-vs-ready-lms-platform blogs-and-articles cloud-storage communities compare connecting-with-marketing-platforms cookie-policy contact customers demo move-to-zamn security digital-products e-learning-management educational-platforms features index integrations launch-your-platform nelc online-training page-builder policy pricing private-lessons reservations-and-appointments story-permanent-solutions use-associations use-cases use-companies use-consultants use-trainers use-training-centers virtual-classroom vs-ai-coding vs-custom-development vs-kajabi vs-moodle vs-separate-tools vs-teachable vs-zoom zamn-pay'.split(' ');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
cv.canvas.width = cv.canvas.height = 1;
const memo = {};
const px = (c) => memo[c] ??= (() => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; })();
const lum = (c) => { const a = c.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
const label = (e) => (e.getAttribute('aria-label') || e.textContent || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 24) + ' <' + e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : '') + '>';

async function check(f, page, o) {
  await new Promise((r) => { f.onload = r; f.src = `${location.origin}/${page}.html?audit=${Date.now()}`; });
  const d = f.contentDocument; const w = f.contentWindow; const root = d.documentElement; const out = new Set();
  const css = (e, p) => w.getComputedStyle(e, p);
  root.dataset.theme = o.theme;
  const st = d.createElement('style');
  st.textContent = '*,*::before,*::after{transition:none!important;animation:none!important}' + (o.spacing ? 'body *{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p{margin-block-end:2em!important}' : '');
  d.head.append(st);
  await wait(90);
  const shown = (e) => e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) && !e.closest('[inert],[aria-hidden=true],.sr-only');
  const over = root.scrollWidth - root.clientWidth;
  if (over > 0) out.add(`U1 page scrolls sideways ${over}px`);
  // A coloured layer drawn by ::before counts as a background
  const layer = (e) => { const b = css(e, '::before'); return b.content !== 'none' && b.position === 'absolute' && b.top === '0px' && b.left === '0px' && b.bottom === '0px' ? px(b.backgroundColor) : [0, 0, 0, 0]; };
  const rel = d.querySelector('.rel');
  if (rel) {
    const prev = rel.previousElementSibling, c = css(prev);
    const band = c.backgroundColor !== 'rgba(0, 0, 0, 0)';
    const gap = rel.querySelector('h2').getBoundingClientRect().top - prev.getBoundingClientRect().bottom + (band ? 0 : parseFloat(c.paddingBottom));
    if (gap < 40) out.add(`U2 related links sit ${Math.round(gap)}px from the section above`);
  }
  const controls = [...d.querySelectorAll('a[href],button,input,select,textarea,summary,[tabindex="0"]')];

  for (const e of controls) {
    if (+e.getAttribute('tabindex') > 0) out.add('A3 tabindex above 0: ' + label(e));
    if (e.closest('[aria-hidden=true]') && !e.closest('[inert]') && e.tabIndex >= 0 && css(e).visibility !== 'hidden' && e.getClientRects().length) out.add('A3 focusable inside aria-hidden: ' + label(e));
    if (!shown(e) || e.classList.contains('skip-link')) continue;
    const r = { width: e.offsetWidth, height: e.offsetHeight };            // before any scroll animation scales it
    const b4 = css(e, '::before');
    if (b4.content !== 'none' && b4.position === 'absolute') { r.width = Math.max(r.width, parseFloat(b4.width) || 0); r.height = Math.max(r.height, parseFloat(b4.height) || 0); }
    const inline = css(e).display === 'inline';
    if (!inline && o.touch) {
      const box = e.tagName === 'INPUT' && e.closest('label') ? e.closest('label').getBoundingClientRect() : r;
      if (box.height < 24 || box.width < 24) out.add(`A9 target under 24px: ${label(e)} ${Math.round(box.width)}x${Math.round(box.height)}`);
      else if (box.height < 40 || box.width < 32) out.add(`X9 target under 40px: ${label(e)} ${Math.round(box.width)}x${Math.round(box.height)}`);
    }
    const al = e.getAttribute('aria-label');
    if (al && /^(A|BUTTON|INPUT)$/.test(e.tagName) && e.textContent.trim().length > 1 && !al.replace(/[\s—]+/g, ' ').includes(e.textContent.trim().replace(/[\s—]+/g, ' ')) && !e.querySelector('img,svg')) out.add('A8 label differs from text: ' + label(e));
  }

  if (o.focus && (w.focus(), !d.hasFocus())) out.add('A4 not checked: click the page first so it has focus');
  else if (o.focus) {
    for (const e of controls) {
      if (!shown(e) || e.disabled) continue;
      const a = css(e); const before = [a.outlineStyle, a.boxShadow, a.borderColor, a.backgroundColor].join();
      e.focus({ focusVisible: true, preventScroll: true });
      const b = css(e); const near = e.nextElementSibling && css(e.nextElementSibling).outlineStyle !== 'none';
      if ([b.outlineStyle, b.boxShadow, b.borderColor, b.backgroundColor].join() === before && b.outlineStyle === 'none' && !near) out.add('A4 no visible focus: ' + label(e));
    }
    d.activeElement?.blur();
  }

  if (o.contrast) {
    for (const e of d.querySelectorAll('body *')) {
      if (e.closest('svg,:disabled,.ui-logo')) continue;
      const t = [...e.childNodes].filter((x) => x.nodeType === 3 && x.textContent.trim()).map((x) => x.textContent.trim()).join(' ');
      if (!t || !shown(e)) continue;
      const s = css(e); const fs = parseFloat(s.fontSize);
      if (fs < 12 && fs > 0 && !e.closest('[role=img],.mk')) out.add(`U7 text ${fs}px: ${t.slice(0, 20)}`);
      if (!fs) continue;
      let p = e; let skip = false; const layers = [];
      while (p) {
        const q = css(p);
        if (q.backgroundImage !== 'none' && !q.backgroundImage.includes('data:')) { skip = true; break; }
        const over = layer(p);
        if (over[3] >= 0.99) { layers.push(over); break; }
        const c = px(q.backgroundColor);
        if (c[3] > 0) { layers.push(c); if (c[3] >= 0.99) break; }
        p = p.parentElement;
      }
      if (skip) continue;
      let bg = layers.length && layers.at(-1)[3] >= 0.99 ? layers.pop().slice(0, 3) : px(css(root).backgroundColor).slice(0, 3);
      while (layers.length) { const c = layers.pop(); bg = bg.map((v, i) => v * (1 - c[3]) + c[i] * c[3]); }
      const c = px(s.color); const fg = bg.map((v, i) => v * (1 - c[3]) + c[i] * c[3]);
      const r = ratio(fg, bg); const big = fs >= 24 || (fs >= 18.66 && +s.fontWeight >= 700);
      if (r < (big ? 2.98 : 4.48)) out.add(`A1 contrast ${r.toFixed(2)}: ${t.slice(0, 20)} <${e.className || e.tagName}>`);
    }
  }

  for (const e of d.querySelectorAll('main *')) {
    if (e.closest('svg') || !shown(e)) continue;
    const s = css(e);
    if (e.scrollWidth - e.clientWidth > 4 && /auto|scroll/.test(s.overflowX) && e.tabIndex < 0 && !e.querySelector('a[href],button,input,[tabindex="0"]')) out.add('A3 scroll area not reachable by keyboard: ' + label(e));
    if (/^(P|H1|H2|H3|BUTTON|SUMMARY|TD|TH|LABEL)$/.test(e.tagName) && e.clientWidth && e.scrollWidth - e.clientWidth > 3 && s.overflowX !== 'auto' && !e.querySelector('.sr-only') && !e.closest('thead') && e.textContent.trim()) out.add('A10 text wider than its box: ' + label(e));
    if (e.tagName === 'P' && !o.touch && e.clientWidth > 860 && e.textContent.length > 130 && s.textAlign !== 'center') out.add(`U8 long line ${e.clientWidth}px: ` + label(e));
  }
  const hero = d.querySelector('h1');
  if (hero && o.fold) {
    const c = d.querySelector('main .btn');
    if (!shown(hero)) out.add('U2 h1 hidden on load');
    if (c && c.getBoundingClientRect().bottom > o.height && !/^(blog|policy|cookie-policy|pricing)/.test(page) && !d.querySelector('.ph.is-tool')) out.add('X2 first button below the fold');
  }
  return [...out];
}

async function run({ width = 1280, height = 800, theme = 'light', pages = PAGES, lanes = 3, ...o } = {}) {
  for (const u of ['css/style.css', 'css/solution.css', 'css/pages.css', 'css/home.css', 'css/pricing.css', 'js/main.js', 'js/pages.js', 'js/pricing.js', 'js/solution.js']) await fetch('assets/' + u, { cache: 'reload' });
  const res = {}; const queue = [...pages];
  const opt = { touch: width < 1068, contrast: true, focus: width >= 1068, fold: true, ...o, height, theme };
  await Promise.all(Array.from({ length: lanes }, async () => {
    const f = document.createElement('iframe');
    f.style.cssText = `position:fixed;top:0;left:0;width:${width}px;height:${height}px;opacity:.01;pointer-events:none;border:0`;
    document.body.append(f);
    while (queue.length) { const p = queue.shift(); const bad = await check(f, p, opt); if (bad.length) res[p] = bad.slice(0, 14); }
    f.remove();
  }));
  return res;
}

/* Same problems grouped by text, so a shared cause shows once */
const group = (res) => { const g = {}; for (const [p, l] of Object.entries(res)) for (const m of l) (g[m] ??= []).push(p); return Object.entries(g).sort((a, b) => b[1].length - a[1].length).map(([m, p]) => `${p.length > 3 ? p.length + ' pages' : p.join(',')} | ${m}`); };

/* Speed of the page that is open now: load it fresh, then call this once.
   Limits: main content within 2500 ms, layout shift 0.1 or less. */
async function speed() {
  let lcp = 0; let shift = 0; const moved = [];
  new PerformanceObserver((l) => { for (const e of l.getEntries()) lcp = Math.round(e.startTime); }).observe({ type: 'largest-contentful-paint', buffered: true });
  new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) { shift += e.value; if (e.value > 0.01) moved.push(e.sources.map((s) => s.node?.className || s.node?.nodeName).join(', ')); } }).observe({ type: 'layout-shift', buffered: true });
  await wait(700);
  for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) { scrollTo({ top: y, behavior: 'instant' }); await wait(50); }
  await wait(200);
  const kb = Math.round(performance.getEntriesByType('resource').reduce((s, e) => s + e.encodedBodySize, 0) / 1024);
  return { page: location.pathname, lcp, shift: +shift.toFixed(3), moved, kb, bad: [lcp > 2500 && 'P5', shift > 0.1 && 'P6'].filter(Boolean) };
}
window.zamnAudit = { run, group, speed };
})();
