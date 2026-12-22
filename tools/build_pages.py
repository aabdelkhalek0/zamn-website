#!/usr/bin/env python3
"""Writes the generated pages into site/ and refreshes the shared header, footer and links
in the three hand-written pages (index, pricing, educational-platforms). Then writes the files for AI tools
and search engines (ai_files.py).

    python3 tools/build_pages.py

Edit content in tools/pages_*.py, never in the generated HTML.
"""
import html
import re
from pathlib import Path

import ai_files
import kit
import pages_company
import pages_compare
import pages_product
import pages_solutions

SITE = Path(__file__).resolve().parent.parent / 'site'
BASE = 'https://zamn.app/'
HAND = ('index', 'pricing', 'educational-platforms')

EDU = [('educational-platforms', 'المنصات التعليمية'), ('e-learning-management', 'الدبلومات والبرامج الطويلة'), ('online-training', 'الدورات القصيرة'),
       ('virtual-classroom', 'الفصول الافتراضية'), ('private-lessons', 'الدروس الخصوصية'), ('nelc', 'ترخيص المركز الوطني')]
SELL = [('reservations-and-appointments', 'الحجوزات والاستشارات'), ('digital-products', 'المنتجات الرقمية'), ('communities', 'المجتمعات'), ('zamn-pay', 'زامن باي')]
TOOLS = [('ai', 'زامن AI'), ('page-builder', 'مصمّم المواقع'), ('blogs-and-articles', 'المدونة والمقالات'), ('connecting-with-marketing-platforms', 'أدوات التسويق'),
         ('cloud-storage', 'التخزين السحابي'), ('integrations', 'التكاملات')]
WHY = [('features', 'كل الميزات'), ('use-cases', 'حالات الاستخدام'), ('customers', 'قصص العملاء'), ('compare', 'المقارنات'), ('launch-your-platform', 'أطلق منصتك')]


PARENT = {}          # page: its parent, filled in main()


def a(slug, text, cur, cls=''):
    c = f' class="{cls}"' if cls else ''
    if slug == PARENT.get(cur):              # a page below this one is open
        return f'<a{c} href="{slug}.html" aria-current="true">{text}</a>'
    return f'<a{c} href="{slug}.html"{" aria-current=page" if slug == cur else ""}>{text}</a>'.replace('aria-current=page', 'aria-current="page"')


def group(items, cur):
    return '\n          '.join(a(s, t, cur) for s, t in items)


def header(cur, old):
    """Keep the logo, icons and buttons from the original header; replace only the link lists."""
    chev = re.search(r'<svg class="chev".*?</svg>', old, re.S).group(0)
    links = (f'<nav class="nav-links" aria-label="الرئيسية">\n        <button class="nav-link nav-menu-btn" type="button" aria-expanded="false" aria-controls="solutions-panel">\n          المنتج\n          {chev}\n        </button>\n        '
             + '\n        '.join([a('use-cases', 'حالات الاستخدام', cur, 'nav-link'), a('customers', 'قصص العملاء', cur, 'nav-link'), a('compare', 'المقارنات', cur, 'nav-link'), a('pricing', 'الأسعار', cur, 'nav-link'), a('blog', 'المدونة', cur, 'nav-link')])
             + '\n      </nav>')
    old = re.sub(r'<nav class="nav-links".*?</nav>', lambda m: links, old, count=1, flags=re.S)
    cols = [('التعليم والتدريب', EDU), ('البيع والخدمات', SELL), ('الأدوات', TOOLS), ('لماذا زامن', WHY)]
    mega = '<div class="mega" id="solutions-panel" hidden>\n      <div class="wrap mega-grid">\n' + '\n'.join(
        f'        <div class="mega-col">\n          <p class="mega-title">{t}</p>\n          {group(i, cur)}\n        </div>' for t, i in cols) + '\n      </div>\n    </div>'
    company = [('pricing', 'الأسعار'), ('about', 'عن زامن'), ('demo', 'احجز عرضًا توضيحيًا')]
    mob = '<div class="mobile-menu" id="mobile-menu" hidden>\n      <div class="wrap">\n' + '\n'.join(
        f'        <p class="mega-title">{t}</p>\n          {group(i, cur)}' for t, i in [('لماذا زامن', WHY[:4])] + cols[:3] + [('زامن', company)]) + f'\n          {a("blog", "المدونة", cur)}\n          <a href="https://web.zamn.app/signin">تسجيل الدخول</a>\n      </div>\n    </div>'
    start = old.index('<!-- Solutions panel')
    return old[:start] + f'<!-- Solutions panel (desktop) -->\n    {mega}\n\n    <!-- Mobile menu -->\n    {mob}\n  </header>'


def footer(cur, old):
    brand = old[:old.index('<nav aria-label=')]
    follow = re.search(r'<nav aria-label="تابعنا">.*?</nav>', old, re.S).group(0)
    bottom = old[old.index('<div class="foot-bottom">'):]
    bottom = re.sub(r'<div class="foot-legal">.*?</div>', lambda m: '<div class="foot-legal">' + a('policy', 'سياسة الاستخدام', cur) + a('cookie-policy', 'سياسة الكوكيز', cur) + '</div>', bottom, flags=re.S)
    about = [('about', 'عن زامن'), ('pricing', 'الأسعار'), ('demo', 'احجز عرضًا توضيحيًا')]
    extra = f'\n          {a("blog", "المدونة", cur)}\n          <a href="https://help.zamn.app/">مركز المساعدة</a>\n          <a href="https://changelog.zamn.app/">مركز التحديثات</a>'
    cols = [('الحلول', EDU + SELL[:2], ''), ('الأدوات', TOOLS + SELL[2:], ''), ('لماذا زامن', WHY, ''), ('الشركة', about, extra)]
    navs = '\n        '.join(f'<nav aria-label="{t}">\n          <p class="foot-title">{t}</p>\n          {group(i, cur)}{x}\n        </nav>' for t, i, x in cols)
    return brand + navs + '\n        ' + follow + '\n      </div>\n      ' + bottom


def cut(text, tag):
    s = text.index(f'<{tag} class="{"nav" if tag == "header" else "footer"}')
    e = text.index(f'</{tag}>', s) + len(tag) + 3
    return s, e


def localise(text, slugs):
    """Point visible links at the local files. Canonical, Open Graph and JSON-LD keep the live domain."""
    def fix(m):
        slug, tail = m.group(2), m.group(3) or ''
        return f'{m.group(1)}{slug}.html{tail}' if slug in slugs else m.group(0)
    text = re.sub(r'(<a\b[^>]*\bhref=")https://zamn\.app/([a-z-]+)/?(#[\w-]+)?(?=")', fix, text)
    return re.sub(r'(<a\b[^>]*\bhref=")https://zamn\.app/(?=")', r'\1index.html', text)


SHARE = f'{BASE}assets/img/og.png'
SHARE_ALT = 'زامن: منصة واحدة باسمك لدوراتك واستشاراتك ومنتجاتك الرقمية'
NO_LABEL = {'404', 'policy', 'cookie-policy', 'blog', 'blog-webinar'}


def with_share(text, slug):
    text = re.sub(r'\n  <(?:meta (?:property="og:(?:image|site_name)[^"]*"|name="twitter:card")|link rel="(?:alternate|describedby)")[^>]*>', '', text)
    tags = f'''
  <meta property="og:site_name" content="زامن">
  <meta property="og:image" content="{SHARE}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{SHARE_ALT}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="alternate" type="text/markdown" href="{slug}.md" title="نسخة Markdown">
  <link rel="describedby" type="text/plain" href="llms.txt">'''
    return re.sub(r'(<meta property="og:locale"[^>]*>)', lambda m: m[1] + tags, text, count=1)


def named(body, name):
    """Put the page's subject inside the h1 when the headline does not say it."""
    m = re.search(r'<h1 class="display">(.*?)</h1>', body, re.S)
    words = [w for w in re.split(r'[ و]', name) if len(w) > 2]
    if not m or all(w in m[1] for w in words):
        return body
    return body[:m.start(1)] + f'<span class="h1-name">{name}<span class="sr-only">:</span></span> ' + body[m.start(1):]


def related(slug):
    items = ai_files.RELATED.get(slug)
    if not items:
        return ''
    lis = ''.join(f'<li><a href="{s}.html"><b>{ai_files.ABOUT[s][0]}</b><span>{ai_files.ABOUT[s][1]}</span></a></li>' for s in items.split())
    return f'<section class="rel" aria-labelledby="rel-title"><div class="wrap"><h2 id="rel-title">صفحات مرتبطة</h2><ul>{lis}</ul></div></section>'


def page(p, tpl):
    slug, title, desc = p['slug'], p['title'], p['desc']
    url = BASE + slug
    e = html.escape
    pre, post = tpl
    head = pre[:pre.index('<title>')]
    boot = re.search(r'<link rel="icon".*?</script>', pre, re.S).group(0)
    data = [kit.ld({'@context': 'https://schema.org', '@type': p.get('type', 'WebPage'), 'name': p['name'], 'description': desc, 'url': url,
                    **({'provider': {'@type': 'Organization', 'name': 'زامن', 'url': BASE}} if p.get('type') == 'Service' else {})})]
    trail = [('زامن', BASE)] + ([(p['parent'][1], BASE + p['parent'][0])] if p.get('parent') else []) + [(p['name'], url)]
    data.append(kit.ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(trail)]}))
    qs = p.get('faq')
    if qs:
        data.append(kit.ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': kit.strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': kit.strip(x)}} for q, x in qs[1]]}))
    crumbs = f'<nav class="wrap crumbs" aria-label="مسار الصفحة"><a href="{p["parent"][0]}.html">{p["parent"][1]}</a> / <span aria-current="page">{p["name"]}</span></nav>' if p.get('parent') else ''
    robots = '\n  <meta name="robots" content="noindex">' if p.get('noindex') else f'\n  <link rel="canonical" href="{p.get("canonical", url)}">'
    main = p['body'] if slug in NO_LABEL else named(p['body'], p['name'])
    body = '\n'.join([crumbs, main, kit.faq(*qs) if qs else '', related(slug), p.get('final', '')])
    hs, he = cut(pre, 'header')
    fs, fe = cut(post, 'footer')
    tail = post[fe:].replace('<script src="assets/js/solution.js" defer></script>', '<script src="assets/js/solution.js" defer></script>\n  <script src="assets/js/pages.js" defer></script>')
    return f'''{head}<title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">{robots}
  <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
  <meta name="color-scheme" content="light dark">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:locale" content="ar_SA">
  {boot}
  <link rel="stylesheet" href="assets/css/style.css">
  <link rel="stylesheet" href="assets/css/solution.css">
  <link rel="stylesheet" href="assets/css/pages.css">
  {chr(10).join('  ' + d for d in data).strip()}
</head>
<body class="solution-page pg">
  <!-- Generated by tools/build_pages.py. Edit the content there. -->
  <a class="skip-link" href="#main">تخطَّ إلى المحتوى</a>

  {header(slug, pre[hs:he])}

  <main id="main">
{body}
  </main>

  {footer(slug, post[fs:fe])}
{tail}'''


def main():
    pages = pages_solutions.PAGES + pages_product.PAGES + pages_compare.PAGES + pages_company.PAGES
    slugs = {p['slug'] for p in pages} | set(HAND)
    PARENT.update({p['slug']: p['parent'][0] for p in pages if p.get('parent')})
    assert len(slugs) == len(pages) + len(HAND), 'duplicate slug'
    src = (SITE / 'educational-platforms.html').read_text(encoding='utf8')
    tpl = src[:src.index('<main')], src[src.index('</main>') + 7:]
    for p in pages:
        out = page(p, tpl)
        for target in re.findall(r'href="([a-z0-9-]+)\.html', out):
            assert target in slugs, f'{p["slug"]} links to missing page {target}'
        (SITE / f'{p["slug"]}.html').write_text(out if p.get('noindex') else with_share(out, p['slug']), encoding='utf8')
    for name in HAND:
        f = SITE / f'{name}.html'
        t = f.read_text(encoding='utf8')
        s, e = cut(t, 'header')
        t = t[:s] + header(name, t[s:e]) + t[e:]
        s, e = cut(t, 'footer')
        t = t[:s] + footer(name, t[s:e]) + t[e:]
        f.write_text(with_share(localise(t, slugs), name), encoding='utf8')
    n = ai_files.write_all(SITE)
    print(f'{len(pages)} pages written, {len(HAND)} refreshed, {n} Markdown copies')


if __name__ == '__main__':
    main()
