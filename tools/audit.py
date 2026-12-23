#!/usr/bin/env python3
"""Static checks for design/quality-checklist.md: SEO, GEO, writing and HTML semantics.

    python3 -B tools/audit.py          problems per page
    python3 -B tools/audit.py --text   also list every button, link label and heading
"""
import collections
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

import ai_files
import blog
import markdown
from dom import Node, parse

SITE = Path(__file__).resolve().parent.parent / 'site'
BASE = 'https://zamn.app/'
LEGAL = {'policy', 'cookie-policy'}          # original legal text is not reworded
COLLOQUIAL = ['عندك', 'عندي', 'لسه', 'كلّمنا', 'من غير', 'لما', 'علشان', 'عشان', 'مش', 'بالعربي']
TERMS = ['اطلب اجتماعًا', 'احجز اجتماعًا', 'ورش فرعية', 'المدربين', 'المميزات', 'ابدأ التجربة']
QUOTED = re.compile('«.*?»', re.S)         # customers keep their own words
VAGUE = {'اضغط هنا', 'هنا', 'المزيد', 'اقرأ المزيد', 'اعرف المزيد', 'إرسال'}
RIVALS = ['مساق', 'Msaaq', 'Salla', 'زد كابيتال', 'Zid', 'منصة سلة', 'متجر سلة', 'Nafezly', 'نافذلي', 'تيرا', 'Classera', 'كلاسيرا']

# Zamn chose on 23 December 2026 to publish these seven old posts as they are, local platform names included
AS_IS = {'أفضل-10-منصات-للتعليم-الالكتروني-في-الوط', 'أنظمة-التعليم-الإلكتروني', 'أنواع-المنتجات-الرقمية', 'الدورات-سوق-العمل', 'برامج-التعليم-عن-بعد', 'منصات-التعليم-الالكتروني', 'منصات-التعليم-عن-بعد'}


def load():
    pages = {}
    for f in sorted(SITE.glob('*.html')):
        pages[f.stem] = parse(f.read_text(encoding='utf8'))
    return pages


def posts():
    """Every blog post shares one template, so only what an editor can break is checked here."""
    bad = []
    for p in blog.load():
        text = (SITE / 'blog' / f'{p["slug"]}.html').read_text(encoding='utf8')
        r = parse(text).root
        main = next(r.all('main'))
        add = lambda code, msg: bad.append((p['slug'], code, msg))
        if len(list(main.all('h1'))) != 1:
            add('S3', 'not one h1')
        lv = [int(h.tag[1]) for h in main.all('h1', 'h2', 'h3', 'h4')]
        if any(b > a + 1 for a, b in zip(lv, lv[1:])):
            add('S3', 'heading level skipped')
        for x in r.all('a', 'link', 'script', 'img'):
            u = x.attrs.get('href') or x.attrs.get('src') or ''
            if x.attrs.get('rel') == 'canonical' and unquote(u) != f'{BASE}blog/{p["slug"]}':
                add('S5', u)
            if u and not re.match(r'https?:|mailto:|tel:|#|data:', u) and not (SITE / 'blog' / unquote(u.split('#')[0].split('?')[0])).exists():
                add('S8', 'broken link ' + unquote(u))
        for x in main.all('img'):
            if not x.attrs.get('alt'):
                add('S11', 'picture without a description: ' + x.attrs.get('src', ''))
        if 'framerusercontent' in text:
            add('S8', 'picture still on Framer')
        if p.get('image', '').startswith(blog.MEDIA_URL) and not (blog.MEDIA / unquote(p['image'][len(blog.MEDIA_URL):])).exists():
            add('S6', 'missing share picture ' + p['image'])
        for a in main.all('a'):
            if not a.text() and not a.attrs.get('aria-label') and not next(a.all('img'), None):
                add('A4', 'empty link ' + a.attrs.get('href', ''))
        shown = main.text()
        if '**' in shown or '](' in shown:
            add('W1', 'raw Markdown shows: ' + shown[max(0, shown.find('**') - 30):shown.find('**') + 30])
        for w in RIVALS:
            if w in shown and w not in ('مساق', 'تيرا') and p['slug'] not in AS_IS:
                add('W10', 'names a local competitor: ' + w)
        if p['slug'] not in AS_IS and re.search(r'منصة (مساق|إدراك|رواق|المنتور|نفهم|سلة|زد)', shown):
            add('W10', 'names a local competitor: ' + re.search(r'منصة (مساق|إدراك|رواق|المنتور|نفهم|سلة|زد)', shown)[0])
    return bad


def audit(pages):
    out = collections.defaultdict(list)
    titles, descs, inbound = {}, {}, collections.Counter()
    ids = {n: {x.attrs['id'] for x in t.root.all() if 'id' in x.attrs} for n, t in pages.items()}
    for n, t in pages.items():
        add = lambda code, msg: out[n].append((code, msg))
        r = t.root
        metas = {m.attrs.get('name') or m.attrs.get('property'): m.attrs.get('content', '') for m in r.all('meta')}
        noindex = 'noindex' in metas.get('robots', '')
        title = next(r.all('title')).text()
        if not 30 <= len(title) <= 65 and not noindex:
            add('S1', f'title {len(title)} chars')
        if title in titles:
            add('S1', f'same title as {titles[title]}')
        titles[title] = n
        d = metas.get('description', '')
        if not 105 <= len(d) <= 165 and not noindex:
            add('S2', f'description {len(d)} chars')
        if d in descs:
            add('S2', f'same description as {descs[d]}')
        descs[d] = n
        main = next(r.all('main'))
        heads = list(main.all('h1', 'h2', 'h3', 'h4'))
        h1 = [h for h in heads if h.tag == 'h1']
        if len(h1) != 1:
            add('S3', f'{len(h1)} h1')
        lv = [int(h.tag[1]) for h in heads]
        for a, b, h in zip(lv, lv[1:], heads[1:]):
            if b > a + 1:
                add('S4', f'h{a} to h{b}: {h.text()[:30]}')
                break
        if any(not h.text() for h in heads):
            add('S4', 'empty heading')
        canon = [l.attrs['href'] for l in r.all('link') if l.attrs.get('rel') == 'canonical']
        want = BASE + ('' if n == 'index' else n)
        if not noindex and (len(canon) != 1 or canon[0] != want):
            add('S5', f'canonical {canon}')
        for k in ['og:title', 'og:description', 'og:url', 'og:type', 'og:locale', 'og:site_name', 'og:image', 'og:image:alt', 'twitter:card']:
            if not metas.get(k) and not noindex:
                add('S6', f'missing {k}')
        for s in r.all('script'):
            if s.attrs.get('type') == 'application/ld+json':
                j = json.loads(''.join(s.kids))
                if j.get('@type') == 'FAQPage':
                    shown = main.text()
                    for q in j['mainEntity']:
                        if ' '.join(q['name'].split()) not in shown:
                            add('S7', 'FAQ data not on page: ' + q['name'][:40])
        body_links = [a for a in main.all('a') if a.attrs.get('href', '').split('#')[0].endswith('.html')]
        targets = {a.attrs['href'].split('#')[0][:-5] for a in body_links} - {n}
        for x in targets:
            inbound[x] += 1
        if len(targets - {'demo', 'pricing', 'index'}) < 2 and not noindex and n not in LEGAL:
            add('S9', f'links to related pages: {sorted(targets)}')
        by = collections.defaultdict(set)
        for a in main.all('a'):
            label = a.attrs.get('aria-label') or a.text() or ' '.join(i.attrs.get('alt', '') for i in a.all('img'))
            if not label.strip():
                add('A7', f'link without a name: {a.attrs.get("href")}')
            if a.text() in VAGUE:
                add('S10', f'vague link: {a.text()}')
            by[label].add(a.attrs.get('href'))
            h = a.attrs.get('href', '')
            if h.startswith('#') and len(h) > 1 and h[1:] not in ids[n]:
                add('S9', f'dead anchor {h}')
        for l, hs in by.items():
            if len(hs) > 1 and n not in LEGAL:
                add('S10', f'"{l[:30]}" goes to {len(hs)} places')
        for i in r.all('img'):
            if 'alt' not in i.attrs:
                add('S11', 'img without alt: ' + i.attrs.get('src', ''))
            if not (i.attrs.get('width') and i.attrs.get('height')):
                add('S11', 'img without size: ' + i.attrs.get('src', ''))
        h = next(r.all('html')).attrs
        if h.get('lang') != 'ar' or h.get('dir') != 'rtl':
            add('S12', str(h))
        if t.errors:
            add('S12', 'bad nesting: ' + '; '.join(t.errors[:3]))
        seen = collections.Counter(x.attrs['id'] for x in r.all() if 'id' in x.attrs)
        for k, v in seen.items():
            if v > 1:
                add('A12', f'duplicate id {k}')
        for x in r.all():
            for at in ('aria-controls', 'aria-labelledby', 'aria-describedby', 'for'):
                for ref in x.attrs.get(at, '').split():
                    if ref not in ids[n]:
                        add('A12', f'{at}={ref} points to nothing')
            if x.tag == 'table' and not (any(True for _ in x.all('caption')) or x.attrs.get('aria-label') or x.attrs.get('aria-labelledby')) and n not in LEGAL:
                add('A13', 'table without a caption: ' + x.text()[:30])
            if x.tag == 'th' and not x.attrs.get('scope') and n not in LEGAL:
                add('A13', 'th without scope: ' + x.text()[:20])
            if x.tag in ('ul', 'ol') and any(isinstance(k, Node) and k.tag not in ('li', 'script', 'template') for k in x.kids):
                add('A12', f'<{x.tag}> has a non-li child')
            if x.tag in ('button', 'a') and x.up(lambda p: p.tag in ('button', 'a')):
                add('A12', 'nested control: ' + x.text()[:20])
            if x.tag == 'div' and x.up(lambda p: p.tag in ('button', 'span', 'p')):
                add('A12', 'div inside inline element: ' + x.text()[:20])
            if x.attrs.get('role') == 'group' and not (x.attrs.get('aria-label') or x.attrs.get('aria-labelledby')):
                add('A7', 'group without a name: ' + x.text()[:30])
            if x.tag == 'button' and not (x.text() or x.attrs.get('aria-label')):
                add('A7', 'button without a name')
            if x.tag == 'input' and not x.attrs.get('aria-label') and not x.up(lambda p: p.tag == 'label') and not any(l.attrs.get('for') == x.attrs.get('id') for l in r.all('label')):
                add('A7', 'input without a label')
            if x.attrs.get('target') == '_blank' and 'noopener' not in x.attrs.get('rel', ''):
                add('S12', 'target blank without noopener')
        for u in main.all('ul', 'div', 'a'):    # post titles are the writers' own words
            if set(u.attrs.get('class', '').split()) & {'plist', 'posts', 'post-card'}:
                u.kids = []
        if n not in LEGAL:
            blocks = [x for x in main.all('p', 'li', 'h1', 'h2', 'h3', 'button', 'a', 'summary', 'td', 'figcaption', 'small', 'span', 'b')]
            for x in blocks:
                s = x.text()
                if x.tag in ('p', 'li') and not any(isinstance(k, Node) and k.tag in ('p', 'div', 'ul', 'b', 'small') for k in x.kids):
                    for q in re.split(r'[.؟:؛]\s', s):
                        if len(q.split()) > 25:
                            add('W3', f'{len(q.split())} words: {q[:50]}')
                if x.tag in ('p', 'h1', 'h2', 'h3', 'button', 'a', 'summary', 'td'):
                    if '!' in s:
                        add('W8', 'exclamation mark: ' + s[:40])
                    if re.search('[٠-٩]', s):
                        add('W7', 'eastern digits: ' + s[:40])
                    if re.search(r'[\u0600-\u06ff]\s+[،.؟:؛]|[\u0600-\u06ff],', x.raw()):
                        add('W8', 'punctuation: ' + s[:50])
            whole = next(r.all('body')).text()
            for w in COLLOQUIAL:
                if re.search(r'(?<![\u0600-\u06ff])' + w + r'(?![\u0600-\u06ff])', QUOTED.sub('', whole)):
                    add('W1', 'colloquial: ' + w)
            for w in TERMS:
                if w in whole:
                    add('W5', f'use the agreed term instead of: {w}')
            for w in RIVALS:
                if re.search(r'(?<![\u0600-\u06ff\w])' + w + r'(?![\u0600-\u06ff\w])', whole):
                    add('W10', 'names a local competitor: ' + w)
        # GEO: what AI tools read
        if not noindex:
            links = {l.attrs.get('rel'): l.attrs.get('href') for l in r.all('link')}
            md = SITE / f'{n}.md'
            if not md.exists():
                add('G1', 'no Markdown copy')
            elif md.read_text(encoding='utf8') != markdown.write((SITE / f'{n}.html').read_text(encoding='utf8'), n):
                add('G1', 'Markdown copy is out of date, run build_pages.py')
            if links.get('alternate') != f'{n}.md' or links.get('describedby') != 'llms.txt':
                add('G3', 'head does not point to the Markdown copy and llms.txt')
            if 'زامن' not in d + title:
                add('G7', 'title and description do not name زامن')
            for x in main.all('p', 'h2', 'h3', 'b', 'span'):
                if any(k.startswith('data-') for k in x.attrs) and not x.text() and x.tag != 'span' and 'count' not in x.attrs.get('class', ''):
                    add('G6', f'empty until JavaScript runs: <{x.tag} {list(x.attrs)[0]}>')
            for q in main.all('details'):
                if 'srcs' in q.attrs.get('class', ''):   # the folded source list is not a question
                    continue
                s = next(q.all('summary')).text()
                if not s.endswith('؟') or len(q.text().split()) - len(s.split()) < 4:
                    add('G10', 'question or answer is not clear on its own: ' + s[:40])
            if n.startswith('vs-') and not any(True for _ in main.all('table')):
                add('G11', 'comparison without a table')
            if n != 'index' and not any(x.attrs.get('aria-current') for x in r.all('a')):
                add('X3', 'current page is not marked in the menus')
    for n in pages:
        if inbound[n] < 2 and n not in LEGAL | {'404', 'index'}:
            out[n].append(('S9', f'linked from the body of {inbound[n]} page(s)'))
    sm = SITE / 'sitemap.xml'
    if not sm.exists():
        out['(site)'].append(('S8', 'no sitemap.xml'))
    else:
        locs = set(re.findall('<loc>(.*?)</loc>', sm.read_text(encoding='utf8')))
        want = {BASE + ('' if n == 'index' else n) for n in pages if n != '404'} | {BASE + 'blog/' + quote(p['slug']) for p in blog.load()}
        if locs != want:
            out['(site)'].append(('S8', f'sitemap differs: {sorted(locs ^ want)}'))
    if not (SITE / 'robots.txt').exists():
        out['(site)'].append(('S8', 'no robots.txt'))
    else:
        rob = (SITE / 'robots.txt').read_text(encoding='utf8')
        for bot in ('OAI-SearchBot', 'ClaudeBot', 'PerplexityBot', 'Google-Extended', 'Sitemap:'):
            if bot not in rob:
                out['(site)'].append(('G12', f'robots.txt says nothing about {bot}'))
    llms = SITE / 'llms.txt'
    if not llms.exists() or not (SITE / 'llms-full.txt').exists():
        out['(site)'].append(('G4', 'llms.txt or llms-full.txt is missing'))
        return out
    s = llms.read_text(encoding='utf8')
    if re.search(r'^###? ', s.split('\n## ')[0][2:], re.M):
        out['(site)'].append(('G4', 'llms.txt has a heading before the link lists'))
    if not re.match(r'# .+\n\n> .+\n', s) or not re.search(r'^## .+\n\n- \[', s, re.M):
        out['(site)'].append(('G4', 'llms.txt does not follow the format: H1, blockquote, H2 link lists'))
    listed = set(re.findall(r'\]\(https://zamn\.app/([\w-]+)\.md\)', s))
    if listed != set(pages) - {'404'}:
        out['(site)'].append(('G4', f'llms.txt pages differ: {sorted(listed ^ (set(pages) - {"404"}))}'))
    for f in list(SITE.glob('*.md')) + [llms, SITE / 'llms-full.txt']:
        for x in set(re.findall(r'\]\(https://zamn\.app/([\w-]+\.(?:md|txt))\)', f.read_text(encoding='utf8'))):
            if not (SITE / x).exists():
                out['(site)'].append(('G4', f'{f.name} links to missing {x}'))
    full = (SITE / 'llms-full.txt').read_text(encoding='utf8')
    for n in pages:
        if n not in LEGAL | {'404'} and (SITE / f'{n}.md').read_text(encoding='utf8').strip() not in full:
            out['(site)'].append(('G5', f'llms-full.txt lacks {n}'))
    for product in ai_files.plans((SITE / 'pricing.html').read_text(encoding='utf8')).values():
        for name, price in product:
            if f'{name} {price} ' not in s:
                out['(site)'].append(('G8', f'llms.txt price differs from the pricing page: {name}'))
    return out


if __name__ == '__main__':
    P = load()
    res = audit(P)
    if '--text' in sys.argv:
        for n, t in P.items():
            m = next(t.root.all('main'))
            print(f'\n## {n}')
            print(' H: ' + ' | '.join(f'{h.tag[1]} {h.text()}' for h in m.all('h1', 'h2', 'h3')))
            print(' B: ' + ' | '.join(dict.fromkeys(b.text() for b in m.all('button', 'a') if b.text())))
    tot = collections.Counter()
    for n in sorted(res):
        items = collections.OrderedDict.fromkeys(res[n])
        print(f'{n}: ' + ' ; '.join(f'[{c}] {m}' for c, m in items))
        tot.update(c for c, _ in items)
    for slug, c, m in posts():
        print(f'blog/{slug}: [{c}] {m}')
        tot[c] += 1
    print('\nTOTAL', sum(tot.values()), dict(sorted(tot.items())))
    sys.exit(1 if tot else 0)
