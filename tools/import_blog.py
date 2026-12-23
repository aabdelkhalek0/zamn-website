#!/usr/bin/env python3
"""One-time move of the live blog into content/blog/*.md. Safe to run again: it never overwrites a file.

    python3 -B tools/import_blog.py <folder with saved pages>

Each saved page is one file: the first line is its address, the rest is its HTML.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

from dom import Node, parse

OUT = Path(__file__).resolve().parent.parent / 'content' / 'blog'
MOVED = {'launch-permanent-solutions-center', 'الويبنار-الرقمي'}      # already have a better page or file
CATS = [  # first match on the title wins; change it later in the file itself
    ('news', r'زامن|حصاد|شراكة|سفراء|رمضان|إطلاق|هويتك|لتحميل'),
    ('sell', r'متجر|متاجر|منتج|تجار|الربح|دفع|بيع|مكتبات الرقمية'),
    ('market', r'تسويق|إعلان|اعلان|سوشيال|محتوى|استبيان'),
    ('work', r'موظف|وظيف|عمل|شركات|سيبران|اختراق'),
    ('live', r'فصول|الفصل|ويبنار|اجتماعات|الواقع'),
    ('learn', r'')]


def inline(n):
    out = ''
    for k in n.kids:
        if isinstance(k, str):
            out += k.replace('*', '\\*')
        elif k.tag == 'br':
            out += ' '
        elif k.tag in ('strong', 'b'):
            t = inline(k)
            s = t.strip().replace('**', '')
            out += (' ' if t[:1].isspace() else '') + f'**{s}**' + (' ' if t[-1:].isspace() else '') if s else t
        elif k.tag == 'a' and k.attrs.get('href'):
            t, h = inline(k).strip(), k.attrs['href']
            h = re.sub(r'^\.\./', 'https://zamn.app/', re.sub(r'^\./', 'https://zamn.app/blog/', h))
            out += f'[{t}]({h.replace("(", "%28").replace(")", "%29").replace(" ", "%20")})' if t else ''
        elif k.tag == 'img':
            out += image(k)
        else:
            out += inline(k)
    return re.sub(r'\*\*\*\*', '', re.sub(r'\s+', ' ', out.replace('\u00a0', ' ').replace('\u200b', '')))


def image(k):
    w, h = k.attrs.get('width', ''), k.attrs.get('height', '')
    src = k.attrs.get('src', '').split('?')[0]
    return f'![{k.attrs.get("alt", "").strip()}]({src}?width={w}&height={h})' if src.startswith('http') else ''


def items(n, depth=0):
    lines = []
    for i, li in enumerate(x for x in n.kids if isinstance(x, Node) and x.tag == 'li'):
        subs = [x for x in li.all('ul', 'ol') if x.up(lambda p: p.tag == 'li') is li]
        body = Node('li', {}, None)
        body.kids = [x for x in li.kids if x not in subs]
        t = inline(body).strip()
        if t:
            lines.append('   ' * depth + (f'{i + 1}. ' if n.tag == 'ol' else '- ') + t)
        for s in subs:
            lines += items(s, depth + 1)
    return lines


def blocks(n, out):
    for k in n.kids:
        if isinstance(k, str):
            if k.strip():
                out.append(' '.join(k.split()))
        elif k.tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            t = inline(k).replace('**', '').strip()
            if t:
                out.append('#' * max(2, min(4, int(k.tag[1]))) + ' ' + t)
        elif k.tag in ('ul', 'ol'):
            out.append('\n'.join(items(k)))
        elif k.tag == 'table':
            rows = [[inline(c).strip().replace('|', '/') for c in r.all('td', 'th')] for r in k.all('tr')]
            rows = [r for r in rows if any(r)]
            if rows:
                w = max(map(len, rows))
                rows = [[c.replace('**', '') if i == 0 else c for c in r] + [''] * (w - len(r)) for i, r in enumerate(rows)]
                rows.insert(1, ['---'] * w)
                out.append('\n'.join('| ' + ' | '.join(r) + ' |' for r in rows))
        elif k.tag == 'blockquote':
            out.append('> ' + inline(k).strip())
        elif k.tag == 'p':
            t = inline(k).strip()
            if t and t != '**':
                out.append(t)
        elif k.tag == 'img':
            out.append(image(k))
        elif k.tag not in ('script', 'style', 'svg'):
            blocks(k, out)


def q(s):
    return '"' + ' '.join(s.split()).replace('\\', '').replace('"', '\\"') + '"'


def main(folder):
    OUT.mkdir(parents=True, exist_ok=True)
    n, gone = 0, []
    for f in sorted(Path(folder).glob('*.html')):
        url, text = f.read_text(encoding='utf8').split('\n', 1)
        slug = unquote(url.rsplit('/', 1)[1])
        if slug in MOVED:
            continue
        root = parse(text).root
        boxes = [x for x in root.all('div') if x.attrs.get('data-framer-component-type') == 'RichTextContainer']
        h1 = next(root.all('h1'), None)
        if not boxes or not h1:
            gone.append(slug)
            continue
        title = h1.text()
        # the article is the longest text box; short news posts are still longer than the menu labels around them
        body = max(boxes, key=lambda x: len(x.text()) if h1 not in list(x.all('h1')) else 0)
        out = []
        blocks(body, out)
        out = [re.sub(r' +([،.؟:؛!])', r'\1', b) for b in out if b.strip()]
        if out and out[0].lstrip('# ') == title:
            out = out[1:]
        meta = {m.attrs.get('name'): m.attrs.get('content', '') for m in root.all('meta')}
        date = re.search(r'<time datetime="(\d{4}-\d\d-\d\d)', text)
        author = re.search(r'"author": \{\s*"@type": "Person",\s*"name": "([^"]*)"', text)
        cover = re.search(r'"image": "([^"?]+)', text)
        cat = next(c for c, r in CATS if re.search(r, title))
        head = ['---', f'title: {q(title)}', f'description: {q(meta.get("description") or "")}', f'date: {date[1] if date else "2020-01-01"}', f'category: {cat}',
                f'author: {q(author[1] if author else "فريق زامن")}', f'image: {q(cover[1]) if cover else ""}', 'status: published', '---', '']
        file = OUT / f'{slug}.md'
        if not file.exists():
            file.write_text('\n'.join(head) + '\n' + '\n\n'.join(out) + '\n', encoding='utf8')
            n += 1
    print(n, 'files written;', len(gone), 'addresses with no article:', gone)


if __name__ == '__main__':
    main(sys.argv[1])
