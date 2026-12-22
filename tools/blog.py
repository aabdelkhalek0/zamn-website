"""The blog: every file in content/blog/ becomes one page in site/blog/. All posts share one plain template.

A post is a Markdown file. The lines between the two --- hold its settings:

    title        shown as the headline and in search results
    description  one or two sentences for search results
    date         2026-12-22
    category     one of CATS below
    author       optional
    image        optional cover, used when the post is shared
    status       published, draft or review (only published posts are built)

Supported in the text: ## and ### headings, **bold**, links, images, lists, numbered lists, tables, > quotes, `code`, ---.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote, unquote

import kit

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'content' / 'blog'
BASE = 'https://zamn.app/'
CATS = {  # id: label, the product page that fits it, its call to action
    'learn': ('التعليم الإلكتروني', 'educational-platforms', 'أنشئ منصتك التعليمية'),
    'live': ('الفصول الافتراضية', 'virtual-classroom', 'شاهد الفصول الافتراضية'),
    'sell': ('البيع الرقمي', 'digital-products', 'ابدأ بيع منتجاتك الرقمية'),
    'market': ('التسويق', 'connecting-with-marketing-platforms', 'شاهد أدوات التسويق'),
    'work': ('الشركات والموظفون', 'use-companies', 'درّب فريقك على زامن'),
    'news': ('أخبار زامن', 'features', 'شاهد كل الميزات'),
    'story': ('قصص العملاء', 'customers', 'اقرأ قصص العملاء'),
}
MOVED = {'launch-permanent-solutions-center': 'story-permanent-solutions.html'}
MONTHS = 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split()


def date_ar(d):
    y, m, day = d.split('-')
    return f'{int(day)} {MONTHS[int(m) - 1]} {y}'


def load():
    posts = []
    for f in sorted(SRC.glob('*.md')):
        text = f.read_text(encoding='utf8')
        m = re.match(r'---\n(.*?)\n---\n(.*)', text, re.S)
        assert m, f'{f.name}: the settings between --- are missing'
        p = {'slug': f.stem}
        for line in m[1].split('\n'):
            k, _, v = line.partition(':')
            v = v.strip()
            p[k.strip()] = json.loads(v) if v.startswith('"') else v.strip("'")
        for k in ('title', 'description', 'date', 'category'):
            assert p.get(k), f'{f.name}: "{k}" is empty'
        p['date'] = p['date'][:10]
        assert re.fullmatch(r'\d{4}-\d\d-\d\d', p['date']), f'{f.name}: write the date like 2026-12-22'
        assert p['category'] in CATS, f'{f.name}: unknown category {p["category"]}'
        p['body'], p['href'] = m[2].strip(), f'blog/{quote(p["slug"])}.html'
        posts.append(p)
    posts.sort(key=lambda p: (p['date'], p['slug']), reverse=True)
    return [p for p in posts if p.get('status', 'published') == 'published']


MEDIA = Path(__file__).resolve().parent.parent / 'site' / 'assets' / 'blog'
MEDIA_URL = 'https://zamn.app/assets/blog/'


def image_size(path):
    """Width and height from the file header (PNG, GIF, WebP, JPEG), or None when unknown."""
    if not path.exists():
        return None
    b = path.read_bytes()
    n = lambda i, k, order='little': int.from_bytes(b[i:i + k], order)
    if b[:4] == b'\x89PNG':
        return n(16, 4, 'big'), n(20, 4, 'big')
    if b[:3] == b'GIF':
        return n(6, 2), n(8, 2)
    if b[8:12] == b'WEBP':
        if b[12:16] == b'VP8X':
            return n(24, 3) + 1, n(27, 3) + 1
        if b[12:16] == b'VP8L':
            v = n(21, 4)
            return (v & 0x3fff) + 1, (v >> 14 & 0x3fff) + 1
        return n(26, 2) & 0x3fff, n(28, 2) & 0x3fff
    i = 2
    while b[:2] == b'\xff\xd8' and i + 9 < len(b):
        if b[i + 1] in (0xc0, 0xc1, 0xc2):
            return n(i + 7, 2, 'big'), n(i + 5, 2, 'big')
        i += 2 + n(i + 2, 2, 'big')
    return None


class Md:
    """The small part of Markdown the posts use."""

    def __init__(self, known):
        self.known, self.toc = known, []

    def href(self, u):
        u = html.unescape(u)
        m = re.match(r'(?:https?://(?:www\.)?zamn\.app)?/blog/([^?#]+)', u)
        if m:
            s = unquote(m[1]).strip('/')
            return self.known.get(s)            # None: that post is not published, so keep the words and drop the link
        return u if re.match(r'(https?://|mailto:|tel:|#|[\w-]+\.html)', u) else None

    def line(self, s):
        keep = []

        def hold(x):
            keep.append(x)
            return f'\x00{len(keep) - 1}\x00'

        def img(m):
            u = m[2]
            size = None
            if u.startswith(MEDIA_URL):         # our own picture: a relative address, and its real size so the page does not jump
                size = image_size(MEDIA / unquote(u[len(MEDIA_URL):]))
                u = 'assets/blog/' + u[len(MEDIA_URL):]
            wh = f' width="{size[0]}" height="{size[1]}"' if size else ''
            return hold(f'<img src="{u}"{wh} alt="{m[1]}" loading="lazy" decoding="async">')

        def link(m):
            u = self.href(m[2])
            return f'{hold(f"""<a href="{html.escape(u)}"{kit.ext(u)}>""")}{m[1]}{hold("</a>")}' if u else m[1]
        s = html.escape(s, quote=False).replace('"', '&quot;')
        s = re.sub(r'`([^`]+)`', lambda m: hold(f'<code dir="ltr">{m[1]}</code>'), s)
        s = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', img, s)
        s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, s)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'(?<![\\\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s).replace('\\*', '*')
        while '\x00' in s:
            s = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m[1])], s)
        return s

    def listing(self, rows):
        out, i = [], 0
        ordered = bool(re.match(r'\s*\d+\.', rows[0]))
        base = len(rows[0]) - len(rows[0].lstrip())
        while i < len(rows):
            text = re.sub(r'^\s*(?:[-*+]|\d+\.)\s+', '', rows[i])
            j = i + 1
            while j < len(rows) and len(rows[j]) - len(rows[j].lstrip()) > base:
                j += 1
            out.append(f'<li>{self.line(text)}{self.listing(rows[i + 1:j]) if j > i + 1 else ""}</li>')
            i = j
        tag = 'ol' if ordered else 'ul'
        return f'<{tag}>{"".join(out)}</{tag}>'

    def render(self, text):
        out = []
        last = 1
        for b in re.split(r'\n\s*\n', text):
            b = b.strip('\n')
            if not b.strip():
                continue
            m = re.match(r'(#{1,6}) +(.*)', b)
            if m:
                n = min(max(2, len(m[1])), last + 1, 4)       # never skip a level
                last, words = n, m[2].strip().rstrip('#').replace('**', '')
                i = f'h{len(self.toc) + 1}' if n == 2 else ''
                if n == 2:
                    self.toc.append((i, kit.strip(self.line(words))))
                out.append(f'<h{n}{f" id={chr(34)}{i}{chr(34)}" if i else ""}>{self.line(words)}</h{n}>')
                rest = b.split('\n', 1)
                if len(rest) > 1:
                    out.append(self.render(rest[1]))
            elif re.fullmatch(r'\s*(-{3,}|\*{3,})\s*', b):
                out.append('<hr>')
            elif re.match(r'\s*\|', b):
                rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in b.split('\n') if not re.fullmatch(r'[\s|:-]+', r)]
                head = ''.join(f'<th scope="col">{self.line(c)}</th>' for c in rows[0])
                body = ''.join('<tr>' + ''.join(f'<td>{self.line(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
                out.append(f'<div class="tbl" tabindex="0" role="region" aria-label="جدول"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            elif re.match(r'\s*([-*+]|\d+\.)\s+', b):
                rows = []
                for r in b.split('\n'):
                    if re.match(r'\s*([-*+]|\d+\.)\s+', r):
                        rows.append(r)
                    else:
                        rows[-1] += ' ' + r.strip()
                out.append(self.listing(rows))
            elif b.startswith('>'):
                out.append(f'<blockquote><p>{self.line(re.sub(r"(?m)^> ?", "", b))}</p></blockquote>')
            elif re.fullmatch(r'\s*!\[[^\]]*\]\([^)]+\)\s*', b):
                out.append(f'<figure>{self.line(b.strip())}</figure>')
            else:
                out.append(f'<p>{self.line(" ".join(b.split()))}</p>')
        return '\n'.join(out)


def row(p):
    label = CATS[p['category']][0]
    return (f'<li data-f="{p["category"]}"><a href="{p["href"]}"><b>{html.escape(p["title"])}</b><span>{label}</span>'
            f'<time datetime="{p["date"]}">{date_ar(p["date"])}</time></a></li>')


def near(p, posts, n=3):
    same = [x for x in posts if x is not p and x['category'] == p['category']]
    i = next((k for k, x in enumerate(same) if x['date'] <= p['date']), 0)
    i = max(0, min(i, len(same) - n))
    return same[i:i + n]


def post_page(p, posts, known):
    md = Md(known)
    body = md.render(p['body'])
    label, target, action = CATS[p['category']]
    mins = max(1, round(len(p['body'].split()) / 200))
    toc = ''.join(f'<a href="#{i}">{t}</a>' for i, t in md.toc)
    toc = f'<nav class="toc" aria-label="محتويات المقال">{toc}</nav>' if len(md.toc) > 1 else '<span></span>'
    by = f'<p class="by">{html.escape(p["author"])}</p>' if p.get('author') else ''
    more = near(p, posts)
    title = html.escape(p['title'])
    article = (f'<header class="art-head wrap"><span class="meta">{label}<time datetime="{p["date"]}">{date_ar(p["date"])}</time><span>{"قراءة دقيقة" if mins == 1 else "قراءة دقيقتين" if mins == 2 else f"قراءة {mins} دقائق" if mins < 11 else f"قراءة {mins} دقيقة"}</span></span>'
               f'<h1 class="display">{title}</h1>{by}</header>'
               f'<div class="wrap legal" data-w="toc">{toc}<article class="legal-body prose">{body}'
               f'<aside class="inline-cta"><div><b>{action}</b><p>جرّب زامن 14 يومًا مجانًا بكل الميزات.</p></div>{kit.btn("اعرف كيف", target + ".html")}</aside></article></div>'
               + (kit.sec('اقرأ بعده.', '', f'<ul class="plist">{"".join(row(x) for x in more)}</ul>', center=False) if more else ''))
    data = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'], 'description': p['description'], 'datePublished': p['date'],
            'author': {'@type': 'Organization' if p.get('author', '').startswith('فريق') or not p.get('author') else 'Person', 'name': p.get('author') or 'فريق زامن'},
            'publisher': {'@type': 'Organization', 'name': 'زامن', 'url': BASE}, 'mainEntityOfPage': BASE + 'blog/' + quote(p['slug'])}
    if p.get('image'):
        data['image'] = p['image']
    return dict(slug='blog/' + quote(p['slug']), name=p['title'], title=p['title'], desc=p['description'], body=article, final='', type='WebPage',
                parent=('blog', 'المدونة'), extra=data, image=p.get('image'), post=True)


def lift(text):
    """Pages in site/blog/ sit one folder down, so their relative addresses need ../"""
    return re.sub(r'(\s(?:href|src)=")(?!https?:|#|/|mailto:|tel:|data:|\.\./)', r'\1../', text)


def markdown_copy(p):
    return f'# {p["title"]}\n\n> {p["description"]}\n\nالصفحة: {BASE}blog/{p["slug"]}\nالتاريخ: {p["date"]}\n\n{p["body"]}\n'


def index_body(posts):
    first, cats = posts[0], [c for c in CATS if any(p['category'] == c for p in posts)]
    others = posts[1:]
    return ('<section class="ph is-bare"><div class="wrap blog-top"><h1 class="display">مدونة زامن</h1>'
            f'<a class="blog-lead" href="{first["href"]}"><span class="meta">الأحدث<time datetime="{first["date"]}">{date_ar(first["date"])}</time></span><b>{html.escape(first["title"])}</b><span>{html.escape(first["description"])}</span></a></div></section>'
            + kit.sec('', '', '<h2 class="sr-only">كل المقالات</h2><div data-w="filter" data-limit="20"><div class="finder"><label class="fld"><span class="sr-only">ابحث في المقالات</span><input type="search" placeholder="ابحث في المقالات" style="background:var(--mist)"></label>'
              '<div class="opts" role="group" aria-label="تصنيف المقالات" data-set="f">' + ''.join(f'<button type="button" value="{v}" {kit.pressed(v == "*")}>{t}</button>' for v, t in [('*', 'الكل')] + [(c, CATS[c][0]) for c in cats]) + '</div>'
              '<p class="count" aria-live="polite" data-tpl="عدد المقالات: #" data-none="لا مقال بهذه الكلمات. جرّب كلمة أقصر."></p></div>'
              f'<ul class="plist">{"".join(row(p) for p in others)}</ul><div class="cta-row center"><button type="button" class="btn btn-tonal" data-more hidden>اعرض مقالات أكثر</button></div></div>'))
