"""Turns a finished page into Markdown for AI tools: the same words, without menus, scripts or drawn examples.

What is left out: aria-hidden parts, form controls, the interactive demos (PLAY) and the drawn example screens
(class names in DRAWN), because their names and amounts are samples and could be quoted as facts.
Pages in REAL keep the picture at the top, because it holds real information.
"""
import re

from dom import Node, parse

BASE = 'https://zamn.app/'
DRAWN = {'ph-art', 'bn-art', 'row2-art', 'story-screen', 'sol-hero-art', 'stop-screen', 'ai-demo', 'role-sees', 'browser', 'steps-viz', 'panel-art', 'pv-big'}
DROP = {'script', 'style', 'svg', 'input', 'output', 'canvas', 'form', 'template', 'select', 'textarea', 'video'}
INLINE = {'a', 'b', 'strong', 'i', 'em', 'span', 'br', 'small', 'bdi', 'time', 's', 'code', 'img', 'sup', 'cite', 'abbr'}


# Pages whose hero or chooser is real information, not a drawn example
REAL = {'contact', 'compare', 'demo', 'use-cases', 'features', 'integrations', 'customers', 'story-permanent-solutions', 'vs-kajabi', 'vs-moodle',
        'vs-separate-tools', 'vs-ai-coding', 'vs-zoom', 'nelc'}
PLAY = {'rooms', 'seats', 'recurring', 'deposit', 'decide', 'fee', 'storage', 'merge', 'fade', 'price', 'lessons', 'thread', 'board', 'builder', 'host', 'serp', 'booking'}


def cls(n):
    return set(n.attrs.get('class', '').split())


def dropped(n):
    a = n.attrs
    if n.real and cls(n) & {'ph-art'}:
        return False
    if a.get('data-w') in PLAY or (a.get('data-w') == 'tabs' and not n.real):
        return True
    if a.get('aria-hidden') == 'true' or n.tag in DROP or cls(n) & DRAWN:
        return True
    return n.tag == 'button' and n.up(lambda p: p.tag == 'h3') is None


def absolute(href, slug):
    if href.startswith('#'):
        return BASE + ('' if slug == 'index' else slug) + href
    m = re.fullmatch(r'([a-z0-9-]+)\.html(#.*)?', href)
    if m:
        return BASE + ('index' if m[1] == 'index' else m[1]) + '.md'
    return href


def link(n, slug):
    t = inline(n, slug)
    return f'[{t}]({absolute(n.attrs["href"], slug)})' if t and n.attrs.get('href') else t


def inline(n, slug):
    kids = [k for k in n.kids if isinstance(k, Node) and not dropped(k) and k.tag != 'img']
    loose = ''.join(k for k in n.kids if isinstance(k, str)).strip()
    if n.parent and 'duty' in cls(n.parent) and loose and kids:
        return f'{loose}: {inline(kids[-1], slug)}'
    if not loose and len(kids) > 1 and (n.tag == 'a' or 'pt' in cls(n) or (n.tag == 'li' and len(kids) == 2)):
        # a card or a two-part row: "name: description", without the button drawn inside a card
        parts = [inline(k, slug) if k.tag != 'a' else link(k, slug) for k in kids if 'btn' not in cls(k) and 'link-arrow' not in cls(k)]
        parts = [p.rstrip('.') if i == 0 else p for i, p in enumerate(p for p in parts if p)]
        return parts[0] + (': ' if len(parts) > 1 else '') + '. '.join(parts[1:]).replace('؟.', '؟')
    out = []
    for k in n.kids:
        if isinstance(k, str):
            out.append(k)
        elif k.tag == 'br':
            out.append(' ')
        elif dropped(k) or k.tag == 'img':
            continue
        elif k.tag == 'a' and k.attrs.get('href'):
            t = inline(k, slug)
            out.append(f' [{t}]({absolute(k.attrs["href"], slug)}) ' if t else '')
        elif k.tag == 's':
            continue                       # struck-out old prices read as current ones in plain text
        elif k.tag in ('b', 'strong') and n.tag in ('p', 'li', 'td'):
            t = inline(k, slug)
            out.append(f' **{t}** ' if t else '')
        else:
            t = inline(k, slug)
            tight = k.tag in ('span', 'i', 'bdi', 'small', 'em') and 'sr-only' not in cls(k)
            out.append(f' {t} ' if not tight or k.tag == 'small' else (f' {t} ' if t and n.tag in ('li', 'td', 'div', 'a') else t))
    s = re.sub(r'\s+', ' ', ''.join(out)).strip()
    return re.sub(r'\s+([،.؟:؛)])', r'\1', s)


def is_text(n):
    return all(isinstance(k, str) or dropped(k) or (k.tag in INLINE and is_text(k)) for k in n.kids)


def blocks(n, slug, out, depth=0):
    before = ''                # a label or a big number belongs to the text right after it
    for k in n.kids:
        if isinstance(k, str):
            if k.strip():
                out.append(re.sub(r'\s+', ' ', k).strip())
            continue
        if dropped(k):
            continue
        t = k.tag
        if k.attrs.get('data-w') == 'tabs':
            tabs(k, slug, out)
            continue
        if cls(k) & {'kicker', 'big'} and is_text(k):
            before = inline(k, slug) + (': ' if 'kicker' in cls(k) else ' ')
            continue
        if before and t in ('p', 'span', 'h2', 'h3'):
            s = inline(k, slug)
            out.append(('#' * int(t[1]) + ' ' if t[0] == 'h' else '') + before + s)
            before = ''
            continue
        if t == 'label' and next(k.all('input', 'textarea'), None):
            continue
        cards = [x for x in k.kids if isinstance(x, Node)]
        if t == 'div' and len(cards) > 2 and all(x.tag == 'a' for x in cards):
            out.append('\n'.join('- ' + link(x, slug) for x in cards))
            continue
        if 'lessons' in cls(k):
            out.append('\n'.join('- ' + inline(b, slug) for b in k.all('button')))
            continue
        if t in ('h1', 'h2', 'h3', 'h4'):
            s = inline(k, slug)
            if s:
                out.append('#' * int(t[1]) + ' ' + s)
        elif t == 'summary':
            out.append('### ' + inline(k, slug))
        elif t == 'table':
            table(k, slug, out)
        elif t in ('ul', 'ol'):
            lines = []
            for i, li in enumerate([x for x in k.kids if isinstance(x, Node) and x.tag == 'li' and not dropped(x)]):
                sub = []
                if is_text(li):
                    sub = [inline(li, slug)]
                else:
                    blocks(li, slug, sub, depth + 1)
                sub = [re.sub(r'^#+ (.*)', r'**\1**', x) for x in sub if x]
                if not sub:
                    continue
                no = ' (غير متاح)' if 'no' in cls(li) else ''
                flat = [x for x in sub if not x.startswith(('- ', '1. '))]
                nested = ['\n   ' + x.replace('\n', '\n   ') for x in sub if x not in flat]
                lines.append((f'{i + 1}. ' if t == 'ol' else '- ') + ': '.join(flat[:2]).replace('::', ':').replace('.**:', '**:') + (' ' + ' '.join(flat[2:]) if flat[2:] else '') + no + ''.join(nested))
            if lines:
                out.append('\n'.join(lines))
        elif t == 'dl':
            pairs = [x for x in k.all('dt', 'dd')]
            out.append('\n'.join(f'- {inline(a, slug)}: {inline(b, slug)}' for a, b in zip(pairs[::2], pairs[1::2])))
        elif t == 'blockquote':
            out.append('> ' + inline(k, slug))
        elif t in ('p', 'figcaption', 'label') or (t in INLINE) or (t == 'div' and is_text(k)):
            s = inline(k, slug)
            if t == 'a' and s and k.attrs.get('href'):
                s = f'[{s}]({absolute(k.attrs["href"], slug)})'
            if s:
                out.append(s)
        else:
            blocks(k, slug, out, depth)


def tabs(n, slug, out):
    """Choice buttons with one panel each: every choice becomes a heading with its panel under it."""
    panels = {x.attrs['data-p']: x for x in n.all() if 'data-p' in x.attrs}
    for b in n.all('button'):
        p = panels.get(b.attrs.get('data-t'))
        if not p:
            continue
        name = next(b.all('b'), None)
        small = next(b.all('span'), None)
        out.append('### ' + (inline(name, slug) if name else inline(b, slug)))
        if name and small:
            out.append(inline(small, slug))
        sub = []
        blocks(p, slug, sub)
        out.extend(re.sub(r'^#+ (.*)', r'**\1**', x) for x in sub)


def table(n, slug, out):
    cap = next(n.all('caption'), None)
    if cap:
        out.append('**' + inline(cap, slug) + '**')
    rows = []
    for tr in n.all('tr'):
        cells = [c for c in tr.kids if isinstance(c, Node) and c.tag in ('th', 'td')]
        row = []
        for c in cells:
            s = []
            if is_text(c):
                s = [inline(c, slug)]
            else:
                blocks(c, slug, s)
            row.append(' '.join(s).replace('|', '/').replace('\n', ' ') or c.attrs.get('aria-label', ''))
            row += [''] * (int(c.attrs.get('colspan', 1)) - 1)
        if any(row):
            rows.append(row)
    if rows:
        w = max(map(len, rows))
        rows = [r + [''] * (w - len(r)) for r in rows]
        rows.insert(1, ['---'] * w)
        out.append('\n'.join('| ' + ' | '.join(r) + ' |' for r in rows))


def write(text, slug):
    """The Markdown for one page, from its final HTML."""
    root = parse(text).root
    for x in root.all():
        x.real = slug in REAL
    metas = {m.attrs.get('name'): m.attrs.get('content', '') for m in root.all('meta')}
    main = next(root.all('main'))
    out = []
    blocks(main, slug, out)
    keep = []
    for i, b in enumerate(out):
        if keep and b == keep[-1]:
            continue
        nxt = out[i + 1] if i + 1 < len(out) else '# '
        if re.match(r'#{2,} ', b) and re.match(r'#{1,6} ', nxt) and len(re.match(r'#+', nxt)[0]) <= len(re.match(r'#+', b)[0]):
            continue                       # a heading whose content was only a drawing
        keep.append(b)
    first = next(i for i, b in enumerate(keep) if b.startswith('# '))
    url = next(l.attrs['href'] for l in root.all('link') if l.attrs.get('rel') == 'canonical')
    keep = [keep[first], '> ' + metas['description'], f'الصفحة: {url}'] + keep[first + 1:]
    return '\n\n'.join(keep) + '\n'


if __name__ == '__main__':
    import sys
    from pathlib import Path
    site = Path(__file__).resolve().parent.parent / 'site'
    for s in sys.argv[1:]:
        print(write((site / f'{s}.html').read_text(encoding='utf8'), s), '\n==========')
