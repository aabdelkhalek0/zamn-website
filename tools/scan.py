#!/usr/bin/env python3
"""Whole-site scan: security (H), old addresses (R), speed (P) and outside links (L).

    python3 -B tools/scan.py             offline checks, a few seconds
    python3 -B tools/scan.py --links     also open every outside link (about a minute)
    python3 -B tools/scan.py --headers   print the security headers the host should send

Scope: the files in this repository. It does not touch web.zamn.app or any server.
"""
import base64
import collections
import concurrent.futures as cf
import gzip
import hashlib
import html
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

import blog
from dom import parse

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
# Free tools: the logo and the signature are read inside the browser (paper.js) and never sent
LOCAL_FILES = {'course-certificate.html', 'course-evaluation-form.html', 'attendance-sheet.html', 'course-plan.html', 'training-needs-assessment.html'}
FRAMES = {'calendly.com', 'www.youtube.com', 'www.youtube-nocookie.com'}   # who may be shown inside our pages
SECRET = re.compile(r'AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{24,}|[sr]k_live_\w+|AIza[\w-]{35}|xox[abpr]-[\w-]{10,}'
                    r'|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[\w-]{20,}\.eyJ[\w-]+|(?i:password|passwd|secret|api_?key|access_?token)["\']?\s*[:=]\s*["\'][^"\'\s]{8,}["\']')
PRIVATE = re.compile(r'(^|/)(\.env[^/]*|[^/]+\.(pem|key|p12|sql|csv|bak|log)|id_rsa[^/]*|credentials[^/]*)$', re.I)
SINK = re.compile(r'\beval\(|new Function\(|document\.write|\.outerHTML\s*=|insertAdjacentHTML|createContextualFragment|setTimeout\(\s*["\'`]')
KB = 1024
BUDGET = {'html': 60 * KB, 'code': 60 * KB, 'image': 300 * KB, 'first': 700 * KB}   # html and code are compressed sizes


def nfc(s):
    return unicodedata.normalize('NFC', s)


def pages():
    return sorted(SITE.glob('*.html')) + sorted((SITE / 'blog').glob('*.html'))


def name(f):
    return nfc(str(f.relative_to(SITE)))


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True).stdout.decode('utf8', 'replace')


def security():
    bad = []
    add = lambda c, w, m: bad.append((c, w, m))
    for f in pages():
        r = parse(f.read_text(encoding='utf8')).root
        for x in r.all('script', 'iframe', 'object', 'embed', 'form', 'base', 'a', 'link', 'img', 'meta', 'input', 'svg', 'div', 'button', 'body', 'video', 'source'):
            a, w = x.attrs, name(f)
            for k, v in a.items():
                if k.startswith('on'):
                    add('H1', w, f'code inside an attribute: {k}')
                if k in ('href', 'src', 'action', 'data-url') and re.match(r'\s*(javascript|vbscript|data:text/html)', v or '', re.I):
                    add('H1', w, f'code inside a link: {v[:40]}')
                if k in ('href', 'src', 'action') and (v or '').startswith('http://') and x.tag != 'a':
                    add('H3', w, f'loads over http: {v[:60]}')
            src = a.get('src') or ''
            if x.tag == 'script' and re.match('https?:|//', src) and not a.get('integrity'):
                add('H2', w, f'script from another site: {src[:60]}')
            if x.tag == 'link' and a.get('rel') == 'stylesheet' and re.match('https?:|//', a.get('href', '')):
                add('H2', w, f'styles from another site: {a["href"][:60]}')
            if x.tag in ('iframe', 'object', 'embed') and urlsplit(src).hostname not in FRAMES:
                add('H4', w, f'frame from a site not on the list: {src[:60]}')
            if x.tag == 'form':
                add('H5', w, 'a form that can send data')
            if x.tag == 'input' and a.get('type') in ('password', 'file') and not (a['type'] == 'file' and str(w) in LOCAL_FILES):
                add('H5', w, f'{a["type"]} field on a public page')
            if x.tag == 'base':
                add('H1', w, 'base tag')
            if a.get('target') == '_blank' and 'noopener' not in a.get('rel', ''):
                add('H6', w, 'opens a new window without noopener')
    for f in sorted((SITE / 'assets/js').glob('*.js')):
        for i, s in enumerate(f.read_text(encoding='utf8').splitlines(), 1):
            if SINK.search(s):
                add('H7', f'{f.name}:{i}', 'runs text as code: ' + s.strip()[:60])
            if 'innerHTML' in s and re.search(r'innerHTML\s*\+?=.*(\.value\b|location|URLSearchParams|localStorage)', s):
                add('H7', f'{f.name}:{i}', 'puts visitor input into the page: ' + s.strip()[:60])
    for f in sorted(blog.SRC.glob('*.md')):
        if re.search(r'<\s*(script|iframe|object|embed|form|style|svg)\b|\]\(\s*javascript:|\son\w+\s*=\s*["\']', f.read_text(encoding='utf8'), re.I):
            add('H8', f.name, 'active code inside a blog post')
    for f in SITE.rglob('*.svg'):
        if re.search(r'<script|\son\w+=|<foreignObject', f.read_text(encoding='utf8', errors='replace'), re.I):
            add('H8', name(f), 'active code inside a drawing')
    known = [x for x in git('ls-files', '-z', '-co', '--exclude-standard').split('\0') if x]
    for x in known:
        if PRIVATE.search(x):
            add('H9', x, 'a private kind of file in the repository')
        p = ROOT / x
        if p.is_file() and p.suffix in {'.html', '.md', '.js', '.css', '.py', '.json', '.yml', '.txt', '.xml', '.svg'} and x != 'tools/scan.py':
            if SECRET.search(p.read_text(encoding='utf8', errors='replace')):
                add('H9', x, 'looks like a key or password')
    past = git('log', '-p', '--all', '--no-color', '--no-ext-diff', '--', '.', ':(exclude)tools/scan.py', ':(exclude)*.webp')
    for hit in {m.group(0)[:12] for line in past.splitlines() if line[:1] in '+-' for m in [SECRET.search(line)] if m}:
        add('H9', '(git history)', f'looks like a key or password: {hit}…')
    for x in set(git('log', '--all', '--name-only', '--format=').splitlines()):
        if PRIVATE.search(x):
            add('H9', '(git history)', f'private kind of file: {x}')
    return bad


def headers():
    """What the host should send. The hashes allow only the small theme scripts already in the pages."""
    sums = set()
    for f in pages():
        for body in re.findall(r'<script>(.*?)</script>', f.read_text(encoding='utf8'), re.S):
            sums.add("'sha256-" + base64.b64encode(hashlib.sha256(body.encode()).digest()).decode() + "'")
    csp = ("default-src 'self'; script-src 'self' " + ' '.join(sorted(sums)) + "; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; "
           'frame-src ' + ' '.join('https://' + h for h in sorted(FRAMES)) + "; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests")
    return {'Content-Security-Policy': csp, 'Strict-Transport-Security': 'max-age=31536000', 'X-Content-Type-Options': 'nosniff',
            'Referrer-Policy': 'strict-origin-when-cross-origin', 'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=()', 'X-Frame-Options': 'SAMEORIGIN'}


def old_addresses():
    bad = []
    have = {name(f)[:-5] for f in pages()}
    waiting = {nfc(f.stem) for f in blog.SRC.glob('*.md')} - {nfc(p['slug']) for p in blog.load()}
    for line in (ROOT / 'tools/live-urls.txt').read_text(encoding='utf8').splitlines():
        if not line.startswith('/'):
            continue
        slug = nfc(line.strip('/')) or 'index'
        post = slug.removeprefix('blog/')
        if slug in have or (slug != post and post in blog.MOVED):
            continue
        bad.append(('R3', line, 'live today, but the copy here waits for a decision (status: review)') if post in waiting else ('R1', line, 'no page here for this live address'))
    for f in pages():                          # links between our own pages
        for u in set(re.findall(r'(?:href|src)="([^"#?]+)', f.read_text(encoding='utf8'))):
            u = html.unescape(u)
            if re.match(r'[a-z][a-z0-9+.-]*:|//', u):
                if not u.startswith('https://zamn.app/'):
                    continue
                p = nfc(unquote(u[17:])).strip('/') or 'index'
                if p not in have and not (SITE / p).exists() and p.removeprefix('blog/') not in blog.MOVED:
                    bad.append(('R2', name(f), f'points to a missing address: {unquote(u)[:80]}'))
            elif not (f.parent / unquote(u)).exists() and not (SITE / unquote(u).lstrip('/')).exists():
                bad.append(('R2', name(f), f'points to a missing file: {unquote(u)[:80]}'))
    return bad


def speed():
    bad = []
    size = lambda p: len(gzip.compress(p.read_bytes(), 6)) if p.suffix in {'.html', '.css', '.js', '.svg'} else p.stat().st_size
    for f in pages():
        t = f.read_text(encoding='utf8')
        r = parse(t).root
        first = own = size(f)
        code = 0
        for x in r.all('script', 'link'):
            u = x.attrs.get('src') or (x.attrs.get('href') if x.attrs.get('rel') in ('stylesheet', 'preload') else '') or ''
            p = f.parent / u
            if u and not re.match('https?:', u) and p.exists():
                first += size(p)
                if p.suffix in ('.css', '.js'):
                    code += size(p)
            if x.tag == 'script' and x.attrs.get('src') and 'defer' not in x.attrs and 'async' not in x.attrs:
                bad.append(('P3', name(f), 'script that blocks the page'))
        for x in r.all('img'):
            u = html.unescape(x.attrs.get('src') or '')
            p = f.parent / unquote(u)
            if x.attrs.get('loading') != 'lazy' and p.exists():
                first += size(p)
            if not (x.attrs.get('width') and x.attrs.get('height')):
                bad.append(('P4', name(f), f'image without its size, so the page jumps: {u[-50:]}'))
        for what, n in (('html', own), ('code', code), ('first', first)):
            if n > BUDGET[what]:
                bad.append(('P1', name(f), f'{what} {n // KB} KB, limit {BUDGET[what] // KB} KB'))
    for f in (SITE / 'assets').rglob('*'):
        if f.suffix in {'.webp', '.png', '.jpg', '.gif'} and f.stat().st_size > BUDGET['image']:
            bad.append(('P2', name(f), f'image {f.stat().st_size // KB} KB, limit {BUDGET["image"] // KB} KB'))
    return bad


def outside():
    where = collections.defaultdict(set)
    for f in pages():
        for u in re.findall(r'<a [^>]*href="(https?://[^"]+)"', f.read_text(encoding='utf8')):
            u = html.unescape(u)
            if urlsplit(u).hostname != 'zamn.app':
                where[u.split('#')[0]].add(name(f))

    def ask(u):
        r = subprocess.run(['curl', '-sL', '-o', '/dev/null', '-m', '9', '--compressed', '-A', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15',
                            '-w', '%{http_code} %{exitcode}', '--', u], capture_output=True, text=True)
        code, err = r.stdout.split()
        return u, int(code), int(err)
    bad = []
    with cf.ThreadPoolExecutor(40) as pool:
        for u, code, err in pool.map(ask, sorted(where)):
            at = f'{len(where[u])} pages' if len(where[u]) > 2 else ', '.join(sorted(where[u]))
            if code in (404, 410):
                bad.append(('L1', at, f'{code} {unquote(u)[:150]}'))
            elif err == 60:
                bad.append(('L1', at, f'the site has a broken certificate {unquote(u)[:150]}'))
            elif err == 6:
                bad.append(('L1', at, f'site no longer exists {unquote(u)[:150]}'))
            elif err or code >= 400:
                bad.append(('L2', at, f'look by eye ({code or "no answer"}, {err}) {unquote(u)[:150]}'))
    print(f'{len(where)} outside links opened')
    return bad


if __name__ == '__main__':
    if '--headers' in sys.argv:
        print('\n'.join(f'{k}: {v}' for k, v in headers().items()))
        sys.exit()
    found = security() + old_addresses() + speed() + (outside() if '--links' in sys.argv else [])
    for c, w, m in found:
        print(f'[{c}] {w}: {m}')
    hard = [x for x in found if x[0] not in ('L2', 'R3')]      # these two need a person, not a fix
    print('\nTOTAL', len(hard), dict(sorted(collections.Counter(c for c, _, _ in found).items())))
    sys.exit(1 if hard else 0)
