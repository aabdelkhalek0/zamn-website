"""Building blocks shared by every generated page. Each helper returns an HTML string."""
import json
import re
from pathlib import Path

SIGNUP = 'https://web.zamn.app/signup'
WHATSAPP = 'https://wa.me/966506040820'
CALENDLY = 'https://calendly.com/mk-zamn/clone'   # the booking link Zamn's own demo page uses

ARR = '<svg class="cta-arrow" width="16" height="12" viewBox="0 0 16 12" aria-hidden="true"><path d="M6.5 1.5 2 6l4.5 4.5M2.4 6H14" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHEV = '<svg width="8" height="12" viewBox="0 0 8 12" aria-hidden="true"><path d="M6 1.5 1.8 6 6 10.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def ext(href):
    return ' rel="noopener"' if href.startswith('http') else ''


def btn(text, href, kind='primary'):
    arrow = '' if kind == 'primary' else ' ' + ARR
    return f'<a class="btn btn-{kind}" href="{href}"{ext(href)}>{text}{arrow}</a>'


def link(text, href):
    return f'<a class="link-arrow" href="{href}"{ext(href)}>{text} {CHEV}</a>'


START = btn('ابدأ تجربتك المجانية', SIGNUP)


def cta(*items, center=True):
    return f'<div class="cta-row{" center" if center else ""}">{"".join(items)}</div>'


def hero(h1, lede, art='', split=False, tool=False, second=None, first=None, note=''):
    """split: words beside one still scene. tool: a calculator or a search the visitor came for, straight after one line.
    Never put tabs that hide content here; see the hero rule in the project skill."""
    second = second if second is not None else link('احجز عرضًا توضيحيًا', 'demo.html')
    actions = cta(first or START, second, center=not split)
    fine = f'<p class="fineprint">{note}</p>' if note else ''
    words = f'<h1 class="display">{h1}</h1><p class="lede">{lede}</p>'
    pic = f'<div class="ph-art">{art}</div>' if art else ''
    if tool:
        return f'<section class="ph is-tool"><div class="wrap"><div class="ph-copy">{words}{fine}</div>{pic}</div></section>'
    return f'<section class="ph{" is-split" if split else ""}{"" if art else " is-bare"}"><div class="wrap"><div class="ph-copy">{words}{actions}{fine}</div>{pic}</div></section>'


def head(title, sub='', center=True):
    sub = f'<p class="lede">{sub}</p>' if sub else ''
    return f'<div class="pg-head{" center" if center else ""}"><h2 class="headline">{title}</h2>{sub}</div>'


def sec(title, sub, inner, band=False, center=True, wrap='wrap', anchor=''):
    top = head(title, sub, center) if title else ''
    if top and wrap is None:
        top = f'<div class="wrap">{top}</div>'
    body = f'<div class="{wrap}">{top}{inner}</div>' if wrap else top + inner
    a = f' id="{anchor}"' if anchor else ''
    return f'<section class="pg-sec{" band" if band else ""}"{a}>{body}</section>'


def ticks(items, no=()):
    return '<ul class="ticks">' + ''.join(f'<li><span>{i}</span></li>' for i in items) + ''.join(f'<li class="no"><span>{i}</span></li>' for i in no) + '</ul>'


def row2(title, text, art, points=(), flip=False, more=''):
    pts = ticks(points) if points else ''
    return (f'<div class="row2{" flip" if flip else ""}"><div class="row2-copy"><h2 class="headline" style="font-size:var(--t-statement)">{title}</h2>'
            f'<p>{text}</p>{pts}{more}</div><div class="row2-art">{art}</div></div>')


def rows(*items, band=False):
    return sec('', '', ''.join(items), band)


def bn(title, text, cls='', art=''):
    art = f'<div class="bn-art">{art}</div>' if art else ''
    return f'<article class="bn {cls}"><div class="bn-copy"><h3>{title}</h3><p>{text}</p></div>{art}</article>'


def bento(*cards, band=False):
    return f'<div class="bento{"" if band else " on-canvas"}">{"".join(cards)}</div>'


def pressed(on):
    return f'aria-pressed="{"true" if on else "false"}"'


def picks(label, items):
    """items: (id, title, small)"""
    return f'<div class="picks" role="group" aria-label="{label}">' + ''.join(
        f'<button type="button" data-t="{i}" {pressed(k == 0)}><b>{t}</b><span>{s}</span></button>' for k, (i, t, s) in enumerate(items)) + '</div>'


def panels(items, cls=''):
    return '<div class="swap">' + ''.join(
        f'<div data-p="{i}" class="{cls}{" is-on" if k == 0 else ""}">{h}</div>' for k, (i, h) in enumerate(items)) + '</div>'


def opts(label, items, attr='value', center=False):
    return f'<div class="opts{" center" if center else ""}" role="group" aria-label="{label}">' + ''.join(
        f'<button type="button" {attr}="{v}" {pressed(k == 0)}>{t}</button>' for k, (v, t) in enumerate(items)) + '</div>'


def rng(label, lo, hi, val, step=1, extra=''):
    return f'<label class="rng"><span>{label}<output></output></span><input type="range" min="{lo}" max="{hi}" step="{step}" value="{val}" {extra}></label>'


def face(letter, h):
    return f'<i class="face" style="--h:{h}" aria-hidden="true">{letter}</i>'


def seq(items):
    """Numbered steps. The line above each step is coloured up to that step: a third, two thirds, then all of it."""
    return '<ol class="seq">' + ''.join(f'<li style="--v:{k / len(items):.3f}"><b>{t}</b><p>{p}</p></li>' for k, (t, p) in enumerate(items, 1)) + '</ol>'


def nums(items):
    return '<ul class="nums">' + ''.join(f'<li><b dir="ltr" style="text-align:right">{n}</b><span>{t}</span></li>' for n, t in items) + '</ul>'


def lks(items, cols=3):
    return f'<div class="links{cols}">' + ''.join(
        f'<a class="lk" href="{h}"{ext(h)}><b>{t}</b><p>{p}</p><span class="btn btn-sm btn-tonal">{c} {ARR}</span></a>' for h, t, p, c in items) + '</div>'


def doors(items):
    """Direct links as large, whole-card buttons. items: (href, title, small, text)"""
    return '<ul class="doors">' + ''.join(f'<li><a href="{h}"><span class="door-t"><b>{t}</b><small>{s}</small></span><p>{x}</p><span class="door-go" aria-hidden="true">{ARR}</span></a></li>' for h, t, s, x in items) + '</ul>'


def trio(items):
    return '<div class="trio">' + ''.join(f'<article class="panel mini"><h3>{h}</h3>{x}</article>' for h, x in items) + '</div>'


def table(other, data, caption=None):
    """data: (question, zamn, other)"""
    caption = caption or f'مقارنة بين زامن و{other}'
    body = ''.join(f'<tr><th scope="row">{q}</th><td class="z" data-l="زامن">{z}</td><td data-l="{other}">{o}</td></tr>' for q, z, o in data)
    return (f'<div class="cmp-wrap"><table class="cmp"><caption class="sr-only">{caption}</caption><colgroup><col class="c0"><col><col></colgroup><thead><tr><th scope="col"><span class="sr-only">وجه المقارنة</span></th>'
            f'<th scope="col" class="z">زامن</th><th scope="col">{other}</th></tr></thead><tbody>{body}</tbody></table></div>')


def versus(other_title, other_points, zamn_points):
    return (f'<div class="vs"><div><h3>{other_title}</h3>{ticks(other_points)}</div>'
            f'<div class="is-inverted"><h3>اختر زامن إذا</h3>{ticks(zamn_points)}</div></div>')


def sources(items, date='22 ديسمبر 2026'):
    links = '، '.join(f'<a href="{h}" rel="noopener nofollow">{t}</a>' for t, h in items)
    return f'<details class="srcs"><summary>المصادر وتاريخ المراجعة</summary><p>راجعنا المعلومات يوم {date} من: {links}. قد تتغيّر الأسعار والميزات، فتأكد من الموقع الرسمي قبل قرارك.</p></details>'


def quote(text, name, role, avatar='m'):
    return (f'<figure><blockquote>{text}</blockquote><figcaption><img class="avatar" src="assets/img/avatar-{avatar}.svg" width="48" height="48" alt="" loading="lazy">'
            f'<b>{name}</b><span>{role}</span></figcaption></figure>')


def faq(title, qs):
    items = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in qs)
    return f'<section class="faq" aria-labelledby="faq-title"><div class="wrap faq-grid"><h2 id="faq-title" class="headline">{title}</h2><div class="faq-list">{items}</div></div></section>'


def final(title, lede='14 يومًا مجانًا بكل الميزات، وفريقنا معك في كل خطوة.', first=None, second=None):
    second = second if second is not None else link('احجز عرضًا توضيحيًا', 'demo.html')
    return f'<section class="final" aria-labelledby="final-title"><div class="wrap center"><h2 id="final-title" class="display">{title}</h2><p class="lede">{lede}</p>{cta(first or START, second)}</div></section>'


def logo(name):
    return f'<span class="ic">{mark(name)}</span>'


# Official colour logos, from Zamn's own integrations page. bank, wallet and api are plain drawings.
LOGOS = {'mada': 'مدى', 'applepay': 'Apple Pay', 'visa': 'Visa', 'mastercard': 'Mastercard', 'tabby': 'تابي', 'tamara': 'تمارا', 'jeel': 'جيل باي', 'instapay': 'InstaPay', 'bank': 'تحويل بنكي', 'wallet': 'المحافظ الإلكترونية',
         'calendly': 'Calendly', 'googlesheets': 'Google Sheets', 'genially': 'Genially', 'webhooks': 'Webhooks', 'api': 'API', 'zoom': 'Zoom', 'googlemeet': 'Google Meet', 'microsoftteams': 'Microsoft Teams', 'youtube': 'YouTube', 'googledrive': 'Google Drive', 'googleanalytics': 'Google Analytics', 'googletagmanager': 'Google Tag Manager',
         'meta': 'Meta Pixel', 'tiktok': 'TikTok Pixel', 'snapchat': 'Snapchat Pixel', 'mailerlite': 'MailerLite', 'hubspot': 'HubSpot', 'zapier': 'Zapier', 'make': 'Make', 'n8n': 'n8n', 'openai': 'ChatGPT', 'claude': 'Claude', 'gemini': 'Gemini'}


def mark(name, alt=''):
    d, site = 'assets/logos/color/', Path(__file__).resolve().parent.parent / 'site'
    file = next(d + name + x for x in ('.svg', '.webp') if (site / (d + name + x)).exists())
    return f'<img src="{file}" width="40" height="40" alt="{alt}" loading="lazy" decoding="async">'


def logos(*names, cls=''):
    """A row of logo tiles. The names are read out, so the row can stand without text."""
    return f'<ul class="lgs {cls}">' + ''.join(f'<li>{mark(n, LOGOS[n])}</li>' for n in names) + '</ul>'


def cell(text, *names):
    """Table text with the logos of the tools it names. The text already names them, so the logos stay silent."""
    return f'{text}<span class="lgs is-mini" aria-hidden="true">' + ''.join(f'<span>{mark(n)}</span>' for n in names) + '</span>'


def strip(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html)).strip()


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'


SITES = [  # real customer platforms, same list as the homepage showcase
    (5, 'معهد إيلاف العالي للتدريب', 'معهد تدريب', 'https://elaf-training.zamn.app/', 'centers'),
    (13, 'EduFusion', 'تدريب طبي', 'https://edufusion.zamn.app/', 'health'),
    (6, 'ليرون', 'تدريب مهني', 'https://training.leoron.com/', 'centers'),
    (1, 'Samia Saudi Arabic', 'تعليم اللهجة السعودية', 'https://www.samiasaudiarabic.com/', 'people'),
    (8, 'مركز جوهر للتدريب', 'مركز تدريب', 'https://online.jtraining.sa/', 'centers'),
    (10, 'مجلس الجمعيات', 'تدريب القطاع غير الربحي', 'https://www.cscstraining.sa/', 'npo'),
    (2, 'نبض السياحة السعودية', 'تدريب سياحي', 'https://alkhanfari.zamn.app/', 'centers'),
    (9, 'معهد أبجدية العالي للتدريب', 'معهد تدريب', 'https://www.abjadeyah.edu.sa/', 'centers'),
    (7, 'المركز البريطاني للتدريب والاستشارات', 'تدريب واستشارات', 'https://uktc.zamn.app', 'centers'),
    (4, 'مركز أنعش قلبي', 'تدريب صحي', 'https://www.anashqalbi.com/', 'health'),
    (3, 'يوسف المعارك', 'منصة شخصية', 'https://ymaarik.zamn.app/', 'people'),
    (11, 'مؤسسة أطياف المجتمع', 'قطاع غير ربحي', 'https://atyaf.zamn.app/', 'npo'),
    (12, 'معهد روح التميز للتدريب', 'معهد تدريب', 'https://thqif.zamn.app', 'centers'),
]


def sites(ids=None):
    chosen = [s for s in SITES if ids is None or s[0] in ids]
    return '<div class="sites">' + ''.join(
        f'<a href="{u}" rel="noopener" data-f="{k}"><img src="assets/showcase/s{i}.webp" width="640" height="444" loading="lazy" decoding="async" alt="واجهة منصة {n}"><b>{n}</b><span>{d}</span></a>'
        for i, n, d, u, k in chosen) + '</div>'
