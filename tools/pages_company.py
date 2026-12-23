"""Demo, about, blog, legal pages and 404. Legal text lives in tools/legal/ and is never reworded here."""
import re
from pathlib import Path

import blog
from kit import *  # noqa: F401,F403

PAGES = []
HERE = Path(__file__).resolve().parent


def add(slug, name, title, desc, body, qs=None, end='', kind='WebPage', **kw):
    PAGES.append(dict(slug=slug, name=name, title=title, desc=desc, body=body, faq=qs, final=end, type=kind, **kw))


# ---------------------------------------------------------------- demo
# Zamn's own Calendly calendar, first thing on the page as on the live site. pages.js loads it in the page's theme.
CALL = ('<div class="call"><div class="call-top"><span class="okline">مشاركة شاشة</span><b>عرض زامن</b><span>عن بُعد</span></div>'
        '<figure class="call-screen"><img src="assets/showcase/s6.webp" width="640" height="444" alt="واجهة منصة ليرون للتدريب المهني" decoding="async"><figcaption>منصة ليرون، من عملاء زامن</figcaption></figure>'
        '<div class="call-two"><div class="vc-tile" style="--h:210">ز<b>فريق زامن</b></div><div class="vc-tile" style="--h:150">أ<b>أنت</b></div></div>'
        '<div class="call-say"><h2>نشاركك الشاشة، وتقود أنت الحديث.</h2><p>العرض مخصّص لنشاطك، فاسأل عن أي شيء أثناءه.</p></div></div>')
BOOKING = ('<section class="ph is-book"><div class="wrap"><div class="ph-copy"><h1 class="display">شاهد نشاطك على زامن.</h1><p class="lede">اختر موعدًا، ونعرض لك في 15 دقيقة كيف تبيع خدماتك وتديرها من منصة باسمك.</p></div>'
           f'<div class="meet"><div class="cal" id="book" data-w="calendly" data-url="{CALENDLY}"><div class="cal-top"><h2>اختر موعدك</h2><ul class="chips"><li>15 دقيقة</li><li>مجاني</li><li>عن بُعد</li></ul></div>'
           f'<div class="cal-box"><p class="cal-wait" role="status">يُحمَّل جدول المواعيد من Calendly…</p></div><p class="fineprint">لا يظهر الجدول؟ <a href="{CALENDLY}" rel="noopener">افتحه في صفحة مستقلة</a> أو <a href="{WHATSAPP}" rel="noopener">راسلنا على واتساب</a>.</p></div>{CALL}</div></div></section>')
LADDER = '<ul class="ladder">' + ''.join(f'<li style="--v:{v}"><b>{n}</b><span>{t}</span></li>' for v, n, t in [(.12, 100, 'البداية'), (.45, 249, 'النمو'), (1, 499, 'الاحترافية')]) + '</ul>'
GOES = '<ul class="goes">' + ''.join(f'<li>{t}<span class="tag {c}">{s}</span></li>' for t, s, c in [('الفيديو والملفات', 'ينتقل', 'go'), ('قائمة الطلاب', 'ينتقل', 'go'), ('صفحات البيع', 'يُعاد بناؤه', 're')]) + '</ul>'
PAYS = '<ul class="payways">' + ''.join(f'<li>{t}</li>' for t in ['مدى', 'Visa', 'Apple Pay', 'تابي', 'تمارا']) + '</ul>'
add('demo', 'احجز عرضًا توضيحيًا', 'احجز عرضًا توضيحيًا مع زامن | 15 دقيقة عن نشاطك',
    'احجز اجتماعًا تعريفيًا مجانيًا عن بُعد مدته 15 دقيقة: عرض مخصّص لنشاطك، وخطة إطلاق، والخطة والتكلفة، وإجابات عن الترخيص والدفع.',
    BOOKING
    + sec('أربعة أسئلة نجيبك عنها.', 'اخرج من الاجتماع وأنت تعرف التكلفة والخطوة التالية.', bento(
          bn('كم ستدفع؟', 'نحدّد الخطة التي تكفيك اليوم. الأسعار بالريال شهريًا.', 'bn-big', LADDER),
          bn('ماذا تنقل من منصتك الحالية؟', 'نراجع ما لديك، ونخبرك بما ينتقل كما هو.', 'bn-big tinted', GOES),
          bn('هل تحتاج إلى ترخيص؟', 'زامن مزوّد مرخّص من المركز الوطني للتعليم الإلكتروني، ونشرح لك ما يخص نشاطك.', 'bn-big is-inverted', '<p><img src="assets/img/nelc.png" width="138" height="50" alt="المركز الوطني للتعليم الإلكتروني" loading="lazy"></p>'),
          bn('كيف يدفع عملاؤك؟', 'بالبطاقات والمحافظ والتقسيط، دون عمولة من زامن على المبيعات.', 'bn-big', PAYS)), band=True),
    ('قبل أن تحجز.', [('هل الاجتماع ملزم؟', 'لا. هو تعريفي ومجاني، وتقرر بعده بهدوء.'), ('هل أحضّر شيئًا؟', 'فكّر في ثلاثة أمور: ماذا تقدّم، وكم عميلًا لديك، وما الأدوات التي تستخدمها الآن.'),
                      ('هل أستطيع التجربة بنفسي أولًا؟', f'ممتاز. <a href="{SIGNUP}">ابدأ تجربتك المجانية</a> 14 يومًا، واحجز لاحقًا إذا احتجت.')]),
    final('اختر الوقت الذي يناسبك.', 'فريقنا متاح من الأحد إلى الخميس، 10 صباحًا إلى 6 مساءً بتوقيت الرياض.', first=btn('اختر موعدك', '#book'), second=link('راسلنا على واتساب', WHATSAPP)))

# ---------------------------------------------------------------- about
YEARS = [('2020', 'البداية', 'ضمن أفضل 10 شركات ناشئة في برنامج LaunchPad من مسك'), ('2021', 'الابتكار', 'ضمن أفضل 20 مشروعًا في جائزة الابتكار من منشآت'), ('2022', 'الترخيص', 'ترخيص المركز الوطني للتعليم الإلكتروني'),
         ('2023', 'الاستثمار', 'جولة Seed بقيادة Flat6Labs'), ('2024', 'الاحتضان', 'برنامج NLDTP من هيئة الاتصالات وتقنية المعلومات'), ('2025', 'الذكاء الاصطناعي', 'مبادرة AI Sandbox من المركز الوطني')]
TEAMP = [('محمد ختعن', 'م', 210, 'الرئيس التنفيذي والمؤسس', 'أكثر من 15 عامًا في تقنيات التعليم والتحول الرقمي.', 'https://www.linkedin.com/in/mohammadkhataan/'), ('محمد إبراهيم', 'م', 150, 'المدير التقني والشريك المؤسس', 'أكثر من 15 عامًا في هندسة البرمجيات والمشاريع مفتوحة المصدر.', 'https://www.linkedin.com/in/mabras/'), ('مريم ربيع', 'م', 330, 'مديرة العمليات والشريك المؤسس', 'أكثر من 15 عامًا في الإدارة والمالية ودعم أنظمة التعليم.', 'https://www.linkedin.com/in/mariamrabiem/')]
add('about', 'عن زامن', 'عن زامن | شركة سعودية لمنصات التعليم والخدمات الرقمية',
    'زامن علامة تابعة لشركة عتاد الرقمية في الرياض، تأسست عام 2020 لتساعد الأفراد والجهات على إطلاق منصاتهم الرقمية. تعرّف على قصتنا وفريقنا وأرقامنا.',
    hero('بنينا ما تمنّينا أن نجده.', 'حاول مؤسسو زامن بناء منصاتهم من الصفر، ودفعوا ثمن التعقيد والأعطال. ثم صنعوا منصة تختصر الطريق على غيرهم.', note='', first=btn('ابدأ تجربتك المجانية', SIGNUP), second=link('تواصل معنا', '#contact'))
    + '<section class="pg-sec"><div class="wrap">' + head('من الرياض، منذ 2020.', center=False) + '</div><ol class="years" tabindex="0" aria-label="محطات زامن">' + ''.join(f'<li style="background:var(--mist)"><b>{y}</b><div><h3>{t}</h3><p style="color:var(--ink-2)">{p}</p></div></li>' for y, t, p in YEARS) + '</ol></section>'
    + sec('حتى مايو 2026.', '', nums([('+40,000', 'مستخدم في المنطقة'), ('+120,000', 'دقيقة مسجّلة من المحتوى واللقاءات'), ('+3M', 'ريال عالجتها زامن باي'), ('4.7', 'من 5 رضا العملاء')]), band=True, center=False)
    + sec('ما نؤمن به.', '', bento(bn('علاقة لا تنتهي بالاشتراك', 'نجاحنا أن تجدّد لأنك تريد ذلك.', 'bn-big is-inverted'), bn('نتعلّم ممّا خسرناه', 'كل عقبة مررنا بها حاولنا إزالتها من طريقك.', 'bn-big'),
          bn('تطوير تراه', 'ننشر تحديثاتنا كل شهر في <a href="https://changelog.zamn.app/" rel="noopener" style="color:var(--link)">سجل التحديثات</a>.', 'bn-big'), bn('جودة موثّقة', 'مزوّد مرخّص من المركز الوطني للتعليم الإلكتروني.', 'bn-big tinted')))
    + sec('فريق القيادة.', 'أكثر من 45 عامًا من الخبرة مجتمعة.', '<ul class="people">' + ''.join(f'<li style="background:var(--card)">{face(l, h)}<h3>{n}</h3><b style="font-weight:500">{r}</b><p>{p}</p><a class="link-arrow" href="{u}" rel="noopener" aria-label="حساب {n} على LinkedIn">LinkedIn</a></li>' for n, l, h, r, p, u in TEAMP) + '</ul>', band=True)
    + sec('زرنا أو تواصل معنا.', '', '<div class="trio"><a class="lk" href="tel:920031527"><b>الهاتف</b><p dir="ltr" style="text-align:right">920031527</p></a><a class="lk" href="' + WHATSAPP + '" rel="noopener"><b>واتساب</b><p>من الأحد إلى الخميس، 10 صباحًا إلى 6 مساءً</p></a><div class="lk"><b>العنوان</b><p>الرياض، طريق المطار، البوابة الاقتصادية، مبنى سيرف كورب، الطابق الثاني</p></div></div>', anchor='contact'),
    None, final('ابنِ منصتك معنا.'), kind='AboutPage')


# ---------------------------------------------------------------- legal
def legal(name):
    text = (HERE / 'legal' / f'{name}.html').read_text(encoding='utf8')
    heads = []

    def mark(m):
        heads.append(strip(m.group(2)).rstrip(':'))
        return f'<{m.group(1)} id="s{len(heads)}">{m.group(2)}</{m.group(1)}>'
    text = re.sub(r'<(h[23])>(.*?)</\1>', mark, text, flags=re.S)
    toc = '<nav class="toc" aria-label="أقسام الصفحة">' + ''.join(f'<a href="#s{i + 1}">{h}</a>' for i, h in enumerate(heads)) + '</nav>'
    return f'<div class="wrap legal" data-w="toc">{toc}<article class="legal-body">{text}</article></div>'


add('policy', 'سياسة الاستخدام', 'سياسة الاستخدام والخصوصية | زامن', 'اطّلع على سياسة الاستخدام والخصوصية في منصة زامن: جمع المعلومات وحمايتها، والاشتراكات، وآليات الدعم الفني.', legal('policy'))
add('cookie-policy', 'سياسة الكوكيز', 'سياسة ملفات تعريف الارتباط | زامن', 'تعرّف على ملفات تعريف الارتباط وأدوات التحليل والتسويق التي تستخدمها زامن، وكيف تتحكم في اختياراتك ومدة الاحتفاظ بالبيانات.', legal('cookie-policy'))

# ---------------------------------------------------------------- blog (posts are files in content/blog/, see blog.py)
add('blog', 'المدونة', 'مدونة زامن | أدلة عملية للتدريب والبيع الرقمي', 'مدونة زامن: أدلة عملية وقصص عملاء ومقارنات تساعدك على إطلاق دوراتك وخدماتك الرقمية وبيعها عبر الإنترنت، يكتبها فريق زامن.',
    blog.index_body(blog.load()), None, final('اقرأ، ثم جرّب.', 'أنشئ منصتك وطبّق ما قرأته خلال 14 يومًا مجانًا.'), kind='Blog')

# ---------------------------------------------------------------- 404
add('404', 'الصفحة غير موجودة', 'الصفحة غير موجودة | زامن', 'لم نجد الصفحة المطلوبة.',
    '<section class="nf"><p class="fig" aria-hidden="true">404</p><h1 class="headline">هذا الرابط لا يفتح شيئًا.</h1><p class="lede">ربما نُقلت الصفحة أو كُتب العنوان بخطأ صغير.</p>' + cta(btn('ارجع إلى الرئيسية', 'index.html'), link('ابحث في الميزات', 'features.html')) + '</section>', noindex=True)
