#!/usr/bin/env python3
"""Writes the generated pages into site/ and refreshes the shared header, footer and links
in the three hand-written pages (index, pricing, educational-platforms). Then writes the files for AI tools
and search engines (ai_files.py).

    python3 tools/build_pages.py

Edit content in tools/pages_*.py, never in the generated HTML.
"""
import hashlib
import html
import re
import unicodedata
from pathlib import Path

import ai_files
import blog
import kit
import office_files
import pages_company
import pages_compare
import pages_free_prep      # adds its pages to pages_free_tools.PAGES
import pages_free_tools
import pages_product
import pages_solutions
import pages_trust

SITE = Path(__file__).resolve().parent.parent / 'site'
BASE = 'https://zamn.app/'
HAND = ('index', 'pricing', 'educational-platforms')

EDU = [('educational-platforms', 'المنصات التعليمية'), ('e-learning-management', 'الدبلومات والبرامج الطويلة'), ('online-training', 'الدورات القصيرة'),
       ('virtual-classroom', 'الفصول الافتراضية'), ('private-lessons', 'الدروس الخصوصية'), ('nelc', 'ترخيص المركز الوطني')]
SELL = [('reservations-and-appointments', 'الحجوزات والاستشارات'), ('digital-products', 'المنتجات الرقمية'), ('communities', 'المجتمعات'), ('zamn-pay', 'زامن باي')]
TOOLS = [('ai', 'زامن AI'), ('page-builder', 'مصمّم المواقع'), ('blogs-and-articles', 'المدونة والمقالات'), ('connecting-with-marketing-platforms', 'أدوات التسويق'),
         ('learning-analytics', 'تحليلات التعلّم'), ('cloud-storage', 'التخزين السحابي'), ('integrations', 'التكاملات')]
ALL = [('features', 'كل الميزات')]
FOR = [('use-training-centers', 'مراكز ومعاهد التدريب', 'سجّل المتدربين وأصدر الشهادات'), ('use-trainers', 'المدرّبون', 'بِع دورتك من موقع باسمك'),
       ('use-creators', 'صنّاع المحتوى', 'متجر ومجتمع لمتابعيك'),
       ('use-consultants', 'المستشارون والكوتشز', 'جلسات محجوزة ومدفوعة مسبقًا'), ('use-companies', 'الشركات', 'بِع تدريبك أو درّب موظفيك'),
       ('use-associations', 'الجهات غير الربحية', 'منصة تدريب باسم جهتك'), ('use-cases', 'كل حالات الاستخدام', 'اعثر على الأقرب لنشاطك')]
LEARN = [('blog', 'المدونة'), ('free-tools', 'أدوات مجانية'), ('https://help.zamn.app/', 'مركز المساعدة'), ('https://changelog.zamn.app/', 'مركز التحديثات')]
DECIDE = [('customers', 'قصص العملاء'), ('compare', 'المقارنات'), ('move-to-zamn', 'الانتقال إلى زامن'), ('launch-your-platform', 'أطلق منصتك'), ('security', 'الأمان وحماية البيانات')]
US = [('about', 'عن زامن'), ('contact', 'تواصل معنا'), ('demo', 'احجز عرضًا توضيحيًا')]
# Header: who it is for, then products, a direct link to pricing, then resources. Comparisons live inside "resources" and in the footer.
PEOPLE = FOR[1:4]
TEAMS = [FOR[0], ('use-companies', 'الشركات', 'بِع تدريبك أو درّب موظفيك'), ('educational-platforms', 'المؤسسات التعليمية', 'منصة لمناهجك وطلابك')]
MAIN = [('educational-platforms', 'المواقع الإلكترونية'), ('nelc', 'باقات المركز الوطني'), ('virtual-classroom', 'الفصول الافتراضية')]
OFFER = [EDU[2], EDU[1], EDU[4]] + SELL[:3]
MENUS = [('uses', 'لمن زامن؟', [('الأفراد', PEOPLE), ('الجهات', TEAMS), ('المزيد', FOR[5:])]),
         ('product', 'المنتجات', [('المنتجات', MAIN), ('ماذا تقدّم؟', OFFER), ('أدوات منصتك', TOOLS[:2] + SELL[3:] + TOOLS[2:] + ALL)]),
         ('resources', 'الموارد', [('تعلّم', LEARN), ('قبل أن تبدأ', DECIDE), ('زامن', US)])]


PARENT = {}          # page: its parent, filled in main()


def a(slug, text, cur, cls=''):
    c = f' class="{cls}"' if cls else ''
    if slug.startswith('https:'):
        return f'<a{c} href="{slug}">{text}</a>'
    if slug == PARENT.get(cur) and cur not in {i[0] for i in FOR}:   # a page below this one is open, and has no link of its own
        return f'<a{c} href="{slug}.html" aria-current="true">{text}</a>'
    return f'<a{c} href="{slug}.html"{" aria-current=page" if slug == cur else ""}>{text}</a>'.replace('aria-current=page', 'aria-current="page"')


def group(items, cur):
    return '\n          '.join(a(s, f'<b>{t}</b><small>{x[0]}</small>' if x else t, cur) for s, t, *x in items)


def header(cur, old):
    """Keep the logo, icons and buttons from the original header; replace only the link lists."""
    chev = re.search(r'<svg class="chev".*?</svg>', old, re.S).group(0)

    def here(cols):
        slugs = {i[0] for _, items in cols for i in items}
        return cur in slugs or PARENT.get(cur) in slugs

    def col(title, items):
        return (f'<p class="mega-title">{title}</p>\n          ' if title else '') + group(items, cur)

    bar = []
    for k, t, cols in MENUS:
        mark = ' aria-current="true"' if here(cols) else ''
        bar.append(f'<button class="nav-link nav-menu-btn" type="button" aria-expanded="false" aria-controls="menu-{k}"{mark}>{t} {chev}</button>')
    bar.insert(2, a('pricing', 'الأسعار', cur, 'nav-link'))
    links = '<nav class="nav-links" aria-label="الرئيسية">\n        ' + '\n        '.join(bar) + '\n      </nav>'
    old = re.sub(r'<nav class="nav-links".*?</nav>', lambda m: links, old, count=1, flags=re.S)

    panels, folds = [], []
    for k, name, cols in MENUS:
        cards = '' if cols[0][0] else ' is-cards'
        inner = '\n'.join('          ' + col(t, i) if cards else f'        <div class="mega-col">\n          {col(t, i)}\n        </div>' for t, i in cols)
        panels.append(f'<div class="mega" id="menu-{k}" hidden>\n      <div class="wrap mega-grid{cards}">\n{inner}\n      </div>\n    </div>')
        opened = ' open' if here(cols) else ''
        folds.append(f'        <details name="mobile-menu"{opened}>\n          <summary>{name} {chev}</summary>\n          ' + '\n          '.join(col(t, i) for t, i in cols) + '\n        </details>')
    folds.insert(2, '        ' + a('pricing', 'الأسعار', cur, 'm-top'))
    mob = ('<div class="mobile-menu" id="mobile-menu" hidden>\n      <div class="wrap">\n' + '\n'.join(folds)
           + '\n        <a class="m-top" href="https://web.zamn.app/signin">تسجيل الدخول</a>\n      </div>\n    </div>')
    start = old.index('<!-- Solutions panel')
    menus = '\n    '.join(panels)
    return old[:start] + f'<!-- Solutions panel (desktop) -->\n    {menus}\n\n    <!-- Mobile menu -->\n    {mob}\n  </header>'


def icon(name):
    drawn = {
        'instagram': '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.4"/></g><circle cx="17.4" cy="6.6" r="1.4" fill="currentColor"/>',
        'linkedin': '<path fill="currentColor" d="M2.5 8.5h4.2V22H2.5zM4.6 2a2.4 2.4 0 1 1 0 4.8 2.4 2.4 0 0 1 0-4.8zM9.4 8.5h4v1.9c.7-1.2 2.1-2.2 4.1-2.2 3.6 0 4.9 2.2 4.9 5.9V22h-4.2v-7.1c0-1.9-.6-3-2.2-3-1.7 0-2.4 1.2-2.4 3V22H9.4z"/>',
    }
    body = drawn.get(name) or re.search(r'<path.*?/>', (SITE / 'assets' / 'logos' / f'{name}.svg').read_text(), re.S)[0].replace('<path', '<path fill="currentColor"')
    return f'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">{body}</svg>'


SOCIAL = [('x', 'زامن على X', 'https://x.com/zamn_app'), ('instagram', 'زامن على إنستغرام', 'https://www.instagram.com/zamn_sa/'), ('linkedin', 'زامن على لينكدإن', 'https://www.linkedin.com/company/zamn/'),
          ('youtube', 'زامن على يوتيوب', 'https://www.youtube.com/@zamn_app'), ('whatsapp', 'قناة زامن على واتساب', 'https://www.whatsapp.com/channel/0029VaEe8Mu17EmyaJBH6y0V')]
USES = [('use-training-centers', 'مراكز ومعاهد التدريب'), ('use-trainers', 'المدرّبون'), ('use-creators', 'صنّاع المحتوى'), ('use-consultants', 'المستشارون والكوتشز'), ('use-companies', 'الشركات'), ('use-associations', 'الجهات غير الربحية'), ('customers', 'قصص العملاء')]
VERSUS = [('vs-teachable', 'زامن وTeachable'), ('vs-kajabi', 'زامن وKajabi'), ('vs-moodle', 'زامن وMoodle'), ('vs-zoom', 'زامن وZoom'), ('vs-custom-development', 'البرمجة الخاصة'), ('vs-separate-tools', 'الأدوات المنفصلة'), ('vs-ai-coding', 'البرمجة بالذكاء الاصطناعي')]


def footer(cur, old):
    """The brand block and the badges stay as written; the link columns and social icons are written here."""
    brand = old[:old.index('<nav aria-label=')]
    brand = re.sub(r'\s*<ul class="social">.*?</ul>', '', brand, flags=re.S)
    social = '<ul class="social">' + ''.join(f'<li><a href="{u}" rel="noopener" aria-label="{t}">{icon(i)}</a></li>' for i, t, u in SOCIAL) + '</ul>'
    end = brand.rindex('</div>')
    brand = brand[:end].rstrip() + f'\n          {social}\n        ' + brand[end:]
    bottom = old[old.index('<div class="foot-bottom">'):]
    bottom = re.sub(r'<div class="foot-legal">.*?</div>', lambda m: '<div class="foot-legal">' + a('policy', 'سياسة الاستخدام', cur) + a('cookie-policy', 'سياسة الكوكيز', cur) + '</div>', bottom, flags=re.S)
    about = [('pricing', 'الأسعار'), ('launch-your-platform', 'أطلق منصتك'), ('move-to-zamn', 'الانتقال إلى زامن'), ('security', 'الأمان وحماية البيانات'), ('demo', 'احجز عرضًا توضيحيًا'), ('about', 'عن زامن'), ('contact', 'تواصل معنا'), ('blog', 'المدونة'), ('free-tools', 'أدوات مجانية')]
    extra = '\n          <a href="https://help.zamn.app/">مركز المساعدة</a>\n          <a href="https://changelog.zamn.app/">مركز التحديثات</a>\n          <a href="https://docs.google.com/forms/d/e/1FAIpQLSeZEPzmxeuyCMt6-_2VTYCWxnxLAAWM52AlEqRYMsMSIFHeig/viewform" target="_blank" rel="noopener">انضم لفريقنا</a>'
    cols = [('الحلول', EDU + SELL, ''), ('الأدوات', TOOLS + ALL, ''), ('حسب نشاطك', USES, ''), ('قارن زامن', VERSUS, ''), ('زامن', about, extra)]
    navs = '\n        '.join(f'<nav aria-label="{t}">\n          <p class="foot-title">{t}</p>\n          {group(i, cur)}{x}\n        </nav>' for t, i, x in cols)
    return brand + navs + '\n      </div>\n      ' + bottom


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
NO_LABEL = {'404', 'policy', 'cookie-policy', 'blog'}


def with_share(text, slug, image=None):
    text = re.sub(r'\n  <(?:meta (?:property="og:(?:image|site_name)[^"]*"|name="twitter:card")|link rel="(?:alternate|describedby)")[^>]*>', '', text)
    size = '' if image else '\n  <meta property="og:image:width" content="1200">\n  <meta property="og:image:height" content="630">'
    tags = f'''
  <meta property="og:site_name" content="زامن">
  <meta property="og:image" content="{image or SHARE}">{size}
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
    if p.get('extra'):
        data[0] = kit.ld(p['extra'])
    qs = p.get('faq')
    if qs:
        data.append(kit.ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': kit.strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': kit.strip(x)}} for q, x in qs[1]]}))
    crumbs = f'<nav class="wrap crumbs" aria-label="مسار الصفحة"><a href="{p["parent"][0]}.html">{p["parent"][1]}</a> / <span aria-current="page">{e(p["name"])}</span></nav>' if p.get('parent') else ''
    robots = '\n  <meta name="robots" content="noindex">' if p.get('noindex') else f'\n  <link rel="canonical" href="{p.get("canonical", url)}">'
    main = p['body'] if slug in NO_LABEL or p.get('post') else named(p['body'], p['name'])
    body = '\n'.join([crumbs, main, kit.faq(*qs) if qs else '', related(slug), p.get('final', '')])
    hs, he = cut(pre, 'header')
    fs, fe = cut(post, 'footer')
    tail = post[fe:].replace('<script src="assets/js/solution.js" defer></script>', '<script src="assets/js/solution.js" defer></script>\n  <script src="assets/js/pages.js" defer></script>')
    own_css = f'\n  <link rel="stylesheet" href="assets/css/{p["css"]}.css">' if p.get('css') else ''
    if p.get('js'):
        tail = tail.replace('<script src="assets/js/pages.js" defer></script>', f'<script src="assets/js/pages.js" defer></script>\n  <script src="assets/js/{p["js"]}.js" defer></script>')
    return f'''{head}<title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">{robots}
  <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
  <meta name="color-scheme" content="light dark">
  <meta property="og:type" content="{"article" if p.get("post") else "website"}">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:locale" content="ar_SA">
  {boot}
  <link rel="stylesheet" href="assets/css/style.css">
  <link rel="stylesheet" href="assets/css/solution.css">
  <link rel="stylesheet" href="assets/css/pages.css">{own_css}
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


ASSET = re.compile(r'(assets/(?:css|js)/[\w-]+\.(?:css|js))(?:\?v=\w+)?"')


def stamp():
    """Add ?v=<fingerprint> to every style and script address. A browser that kept yesterday's file then asks for the new one,
    so a page never runs with an older script (that once left the header menus dead for returning visitors)."""
    marks = {f'assets/{f.parent.name}/{f.name}': hashlib.sha256(f.read_bytes()).hexdigest()[:8] for d in ('css', 'js') for f in (SITE / 'assets' / d).iterdir()}
    for f in [*SITE.glob('*.html'), *(SITE / 'blog').glob('*.html')]:
        old = f.read_text(encoding='utf8')
        new = ASSET.sub(lambda m: f'{m[1]}?v={marks[m[1]]}"', old)
        if new != old:
            f.write_text(new, encoding='utf8')


def main():
    pages = pages_solutions.PAGES + pages_product.PAGES + pages_compare.PAGES + pages_company.PAGES + pages_trust.PAGES + pages_free_tools.PAGES
    slugs = {p['slug'] for p in pages} | set(HAND)
    PARENT.update({p['slug']: p['parent'][0] for p in pages if p.get('parent')})
    assert len(slugs) == len(pages) + len(HAND), 'duplicate slug'
    src = ASSET.sub(r'\1"', (SITE / 'educational-platforms.html').read_text(encoding='utf8'))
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
    out = SITE / 'blog'
    out.mkdir(exist_ok=True)
    posts = blog.load()
    known = {**{p['slug']: p['href'] for p in posts}, **blog.MOVED}
    names = set()
    for p in posts:
        spec = blog.post_page(p, posts, known)
        PARENT[spec['slug']] = 'blog'
        text = with_share(localise(page(spec, tpl), slugs), spec['slug'], spec['image'])
        (out / f'{p["slug"]}.html').write_text(blog.lift(text), encoding='utf8')
        (out / f'{p["slug"]}.md').write_text(blog.markdown_copy(p), encoding='utf8')
        names.add(unicodedata.normalize('NFC', p['slug']))
    for f in out.iterdir():                   # a post that was renamed, or is no longer published
        if unicodedata.normalize('NFC', f.stem) not in names:
            f.unlink()
    # some hosts answer /blog with the folder instead of blog.html
    (out / 'index.html').write_text(f'<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>مدونة زامن</title><link rel="canonical" href="{BASE}blog"><meta http-equiv="refresh" content="0;url=../blog.html"><a href="../blog.html">مدونة زامن</a></html>\n', encoding='utf8')
    office_files.write_all(SITE)
    stamp()
    n = ai_files.write_all(SITE, posts)
    print(f'{len(posts)} blog posts')
    print(f'{len(pages)} pages written, {len(HAND)} refreshed, {n} Markdown copies')


if __name__ == '__main__':
    main()
