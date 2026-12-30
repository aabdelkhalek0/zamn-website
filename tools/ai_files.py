"""Files for AI tools and search engines: page.md beside every page, llms.txt, llms-full.txt, sitemap.xml, robots.txt."""
import re
from urllib.parse import quote

import markdown

BASE = 'https://zamn.app/'
UPDATED = '2026-12-22'          # day the page content was last changed; update it with the content

NEW = dict.fromkeys(('free-tools', 'course-certificate', 'course-evaluation-form', 'attendance-sheet', 'course-pricing-calculator', 'course-plan', 'training-needs-assessment'), '2026-12-29')      # pages written after UPDATED

PRICES = '17 ديسمبر 2026'       # day the prices were read from the live pricing page (design/pricing-data.md)

# One line per page. Used by llms.txt and by the "related pages" lists on the site.
ABOUT = {
    'move-to-zamn': ('الانتقال إلى زامن', 'ما ينتقل من منصتك الحالية وكيف'),
    'security': ('الأمان وحماية البيانات', 'الدفع والدخول وحماية المحتوى والبيانات'),
    'contact': ('تواصل معنا', 'قنوات التواصل وأوقات العمل'),
    'index': ('زامن', 'ما هي زامن، وما الذي تبيعه بها، وآراء العملاء'),
    'pricing': ('الأسعار والخطط', 'أسعار كل الخطط بالريال، وجدول مقارنة الميزات'),
    'educational-platforms': ('المنصات التعليمية', 'أكاديمية كاملة باسمك ونطاقك'),
    'e-learning-management': ('الدبلومات والبرامج الطويلة', 'مقررات ومجموعات وفصول دراسية'),
    'online-training': ('الدورات القصيرة', 'دورات مسجّلة تنشرها وتبيعها'),
    'virtual-classroom': ('الفصول الافتراضية', 'لقاءات مباشرة من المتصفح بسبورة وتسجيل'),
    'learning-analytics': ('تحليلات التعلّم', 'تقدّم كل متدرب وحضوره واختباراته'),
    'private-lessons': ('الدروس الخصوصية', 'حصص فردية بالحجز والمتابعة'),
    'nelc': ('ترخيص المركز الوطني', 'خطوات الترخيص وقائمة الجاهزية والباقات'),
    'reservations-and-appointments': ('الحجوزات والاستشارات', 'مواعيد مدفوعة وتذكير تلقائي'),
    'digital-products': ('المنتجات الرقمية', 'كتب وقوالب وفيديو تُسلَّم بعد الدفع'),
    'communities': ('المجتمعات', 'نقاش الأعضاء داخل منصتك'),
    'zamn-pay': ('زامن باي', 'وسائل الدفع والتقسيط والاشتراكات'),
    'ai': ('زامن AI', 'مساعد ينشئ الدورات ويصحّح ويرد على التذاكر'),
    'page-builder': ('مصمّم المواقع', 'صفحات بالسحب والإفلات دون برمجة'),
    'blogs-and-articles': ('المدونة والمقالات', 'مقالات على نطاقك تظهر في البحث'),
    'connecting-with-marketing-platforms': ('أدوات التسويق', 'بكسل وكوبونات وتسويق بالعمولة'),
    'cloud-storage': ('التخزين السحابي', 'مساحة كل خطة وحماية الملفات'),
    'integrations': ('التكاملات', 'التطبيقات التي تعمل مع منصتك'),
    'features': ('كل الميزات', 'ابحث عن أي ميزة واعرف خطتها'),
    'launch-your-platform': ('أطلق منصتك', 'ثلاث خطوات من الاسم إلى أول دورة'),
    'use-cases': ('حالات الاستخدام', 'أمثلة لستة أنواع من الأنشطة'),
    'use-training-centers': ('مراكز ومعاهد التدريب', 'برامج ومدرّبون وترخيص'),
    'use-trainers': ('المدرّبون', 'دورات وواجبات وشهادات باسمك'),
    'use-creators': ('صنّاع المحتوى', 'منتجات واشتراكات ومجتمع لمتابعيك'),
    'use-consultants': ('المستشارون والكوتشز', 'مواعيد مدفوعة ومتابعة شهرية'),
    'use-companies': ('الشركات', 'بيع التدريب وتأهيل الموظفين'),
    'use-associations': ('الجمعيات والجهات غير الربحية', 'برامج مجانية وموافقة على الطلبات'),
    'compare': ('المقارنات', 'متى تختار زامن ومتى تختار البديل'),
    'vs-teachable': ('زامن وTeachable', 'الرسوم ودول الدفع والميزات'),
    'vs-kajabi': ('زامن وKajabi', 'الأسعار وأدوات التسويق'),
    'vs-moodle': ('زامن وMoodle', 'من يتولى الاستضافة والتحديث والدفع'),
    'vs-zoom': ('زامن وZoom', 'متى يكفي الاجتماع ومتى تحتاج إلى منصة'),
    'vs-custom-development': ('زامن والبرمجة الخاصة', 'أن تبني منصتك أو تبدأ بمنصة جاهزة'),
    'vs-separate-tools': ('زامن والأدوات المنفصلة', 'منصة واحدة أو عدة أدوات'),
    'vs-ai-coding': ('زامن والبرمجة بالذكاء الاصطناعي', 'ما يحتاجه النموذج قبل أول عميل'),
    'customers': ('قصص العملاء', 'منصات حقيقية وآراء أصحابها'),
    'story-permanent-solutions': ('قصة مركز الحلول الدائمة', 'منصة مرخّصة خلال 14 يوم عمل'),
    'blog': ('المدونة', 'أدلة عملية وقصص ومقارنات'),
    'free-tools': ('أدوات مجانية', 'ست أدوات لدورتك، من الخطة إلى الشهادة'),
    'course-certificate': ('أداة شهادات الدورات', 'شهادة لكل متدرب من قائمة أسماء'),
    'course-evaluation-form': ('نموذج تقييم الدورة', 'أسئلة جاهزة للطباعة وWord'),
    'attendance-sheet': ('كشف حضور المتدربين', 'بعدد أيام دورتك، وبصيغة Word وExcel'),
    'course-pricing-calculator': ('حاسبة تسعير الدورات', 'السعر ونقطة التعادل من تكاليفك'),
    'course-plan': ('مخطط الدورة', 'أهداف وجدول محسوب بالدقيقة'),
    'training-needs-assessment': ('نموذج الاحتياجات التدريبية', 'فجوة كل مهارة وأولويات التدريب'),
    'demo': ('احجز عرضًا توضيحيًا', 'اجتماع من 15 دقيقة عن نشاطك'),
    'about': ('عن زامن', 'القصة والفريق ومحطات الشركة'),
    'policy': ('سياسة الاستخدام والخصوصية', 'النص القانوني الكامل'),
    'cookie-policy': ('سياسة الكوكيز', 'أدوات التحليل والتسويق المستخدمة'),
}

RELATED = {
    'move-to-zamn': 'launch-your-platform page-builder pricing', 'security': 'zamn-pay nelc cloud-storage', 'contact': 'about pricing blog',
    'virtual-classroom': 'online-training vs-zoom attendance-sheet', 'e-learning-management': 'nelc learning-analytics use-training-centers',
    'learning-analytics': 'use-training-centers use-companies virtual-classroom',
    'online-training': 'digital-products communities course-certificate', 'private-lessons': 'reservations-and-appointments virtual-classroom use-consultants',
    'reservations-and-appointments': 'private-lessons use-consultants zamn-pay', 'digital-products': 'online-training use-creators connecting-with-marketing-platforms',
    'zamn-pay': 'digital-products security vs-teachable', 'communities': 'online-training use-creators vs-separate-tools',
    'nelc': 'e-learning-management use-training-centers story-permanent-solutions', 'ai': 'online-training blogs-and-articles vs-ai-coding',
    'page-builder': 'launch-your-platform blogs-and-articles vs-custom-development', 'blogs-and-articles': 'page-builder connecting-with-marketing-platforms blog',
    'connecting-with-marketing-platforms': 'digital-products use-creators vs-kajabi', 'cloud-storage': 'digital-products online-training features',
    'integrations': 'connecting-with-marketing-platforms zamn-pay vs-separate-tools', 'features': 'integrations cloud-storage compare',
    'launch-your-platform': 'page-builder zamn-pay move-to-zamn', 'use-cases': 'educational-platforms customers use-associations',
    'compare': 'features customers launch-your-platform', 'vs-teachable': 'zamn-pay vs-kajabi use-trainers', 'vs-kajabi': 'connecting-with-marketing-platforms vs-teachable use-trainers',
    'vs-moodle': 'e-learning-management vs-custom-development use-companies', 'vs-zoom': 'virtual-classroom vs-separate-tools private-lessons',
    'vs-custom-development': 'vs-ai-coding vs-moodle launch-your-platform', 'vs-separate-tools': 'integrations vs-zoom launch-your-platform',
    'vs-ai-coding': 'vs-custom-development page-builder ai', 'customers': 'use-training-centers use-associations about',
    'story-permanent-solutions': 'nelc e-learning-management use-training-centers', 'about': 'customers contact security',
    'free-tools': 'online-training virtual-classroom use-training-centers', 'course-certificate': 'attendance-sheet course-evaluation-form online-training',
    'course-evaluation-form': 'course-certificate attendance-sheet use-training-centers', 'attendance-sheet': 'course-certificate course-evaluation-form use-training-centers',
    'course-pricing-calculator': 'course-plan zamn-pay use-trainers', 'course-plan': 'course-pricing-calculator attendance-sheet online-training',
    'training-needs-assessment': 'course-plan course-evaluation-form use-companies',
    'demo': 'use-cases contact compare', 'blog': 'use-cases compare customers',
}

SECTIONS = [
    ('الأساسيات', 'index pricing features move-to-zamn security about demo contact'),
    ('التعليم والتدريب', 'educational-platforms e-learning-management online-training virtual-classroom private-lessons learning-analytics nelc'),
    ('البيع والخدمات', 'reservations-and-appointments digital-products communities zamn-pay'),
    ('الأدوات', 'ai page-builder blogs-and-articles connecting-with-marketing-platforms cloud-storage integrations launch-your-platform'),
    ('حالات الاستخدام', 'use-cases use-training-centers use-trainers use-creators use-consultants use-companies use-associations'),
    ('المقارنات', 'compare vs-teachable vs-kajabi vs-moodle vs-zoom vs-custom-development vs-separate-tools vs-ai-coding'),
    ('أدوات مجانية', 'free-tools training-needs-assessment course-plan course-pricing-calculator attendance-sheet course-evaluation-form course-certificate'),
    ('قصص وأدلة', 'customers story-permanent-solutions blog'),
    ('Optional', 'policy cookie-policy'),
]

INTRO = '''# زامن (Zamn)

> زامن منصة عربية تنشئ بها موقعًا باسمك لبيع الدورات والاستشارات والمنتجات الرقمية وإدارة الفصول المباشرة، دون برمجة. وهي علامة تابعة لشركة عتاد الرقمية في الرياض منذ 2020.

Zamn is a Saudi no-code platform for selling courses, consultations and digital products and running live classes on your own domain. It is a brand of Etad Digital, Riyadh, since 2020. The site is in Arabic.

**حقائق أساسية**

- لمن: مراكز ومعاهد التدريب، والمدرّبون وصنّاع المحتوى، والمستشارون، والشركات، والجهات غير الربحية.
- المنتجات: المواقع الإلكترونية، والفصول الافتراضية، وباقات المركز الوطني للتعليم الإلكتروني. لكل منتج خطط مستقلة.
- المواقع الإلكترونية شهريًا: {sites}.
- الفصول الافتراضية شهريًا: {rooms}.
- الدفع السنوي يساوي عشرة أشهر. لا تأخذ زامن عمولة على المبيعات، وتطبّق بوابة الدفع رسوم معالجة على كل عملية.
- التجربة المجانية: 14 يومًا بكل الميزات.
- الترخيص: مزوّد منصات مرخّص من المركز الوطني للتعليم الإلكتروني منذ 2022.
- أرقام زامن المنشورة: أكثر من 800 عميل، وأكثر من 5,000 منتج رقمي، وتقييم 4.7 من 5.

**طريقة قراءة هذه الملفات**

- كل رابط يفتح نسخة Markdown من الصفحة. سطر «الصفحة» في أولها يحمل عنوان الصفحة الأصلية.
- الأسعار بالريال السعودي، وآخر مراجعة لها {date}. صفحة الأسعار هي المرجع عند أي اختلاف.
- صفحات المقارنة تذكر مصادرها وتاريخ مراجعتها، ومتى يكون البديل أنسب من زامن.
'''


def plans(pricing_html):
    """Plan names and monthly prices, read from the pricing page so they can never drift from it."""
    out = {}
    for product in ('websites', 'classrooms'):
        s = pricing_html.index(f'data-product="{product}"')
        e = pricing_html.find('role="tabpanel"', s)
        found = re.findall(r'<h3 class="plan-name"[^>]*>(.*?)</h3>.*?<div class="price" data-m="(\d+)"', pricing_html[s:e], re.S)
        out[product] = [(re.sub('<.*?>', '', n).strip(), int(m)) for n, m in found]
    return out


def write_all(site, posts=()):
    slugs = [s for _, names in SECTIONS for s in names.split()]
    texts = {}
    for s in slugs:
        texts[s] = markdown.write((site / f'{s}.html').read_text(encoding='utf8'), s)
        (site / f'{s}.md').write_text(texts[s], encoding='utf8')
    p = plans((site / 'pricing.html').read_text(encoding='utf8'))
    line = lambda k: '، و'.join(f'{n} {m} ريالًا' if m % 100 else f'{n} {m} ريال' for n, m in p[k])
    intro = INTRO.format(sites=line('websites'), rooms=line('classrooms'), date=PRICES)
    parts = [intro.rstrip()]
    for title, names in SECTIONS:
        parts.append(f'## {title}\n\n' + '\n'.join(f'- [{ABOUT[s][0]}]({BASE}{s}.md): {ABOUT[s][1]}' for s in names.split()))
    parts.append('## روابط خارجية\n\n- [مركز المساعدة](https://help.zamn.app/): شروحات الاستخدام والدعم\n- [مركز التحديثات](https://changelog.zamn.app/): ما أضيف إلى المنصة\n- [النص الكامل للموقع](' + BASE + 'llms-full.txt): كل الصفحات في ملف واحد')
    (site / 'llms.txt').write_text('\n\n'.join(parts) + '\n', encoding='utf8')
    # legal text is long and has its own files, so the full file links to it instead of repeating it
    full = [intro.rstrip()] + [texts[s].rstrip() for s in slugs if s not in ('policy', 'cookie-policy')]
    (site / 'llms-full.txt').write_text('\n\n---\n\n'.join(full) + '\n', encoding='utf8')

    urls, news = [], {}
    for s in slugs:
        html = (site / f'{s}.html').read_text(encoding='utf8')
        urls.append(re.search(r'<link rel="canonical" href="([^"]+)"', html)[1])
        news[urls[-1]] = NEW.get(s, UPDATED)
    days = news | {f'{BASE}blog/{quote(p["slug"])}': p['updated'] for p in posts}
    (site / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>' for u, d in days.items()) + '\n</urlset>\n', encoding='utf8')
    (site / 'robots.txt').write_text(ROBOTS, encoding='utf8')
    return len(slugs)


# Same policy as the robots.txt published on zamn.app when read on 2026-12-22, plus Claude's two search agents.
ROBOTS = '''User-agent: *
Allow: /

# AI search and assistants: allowed
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: PerplexityBot
Allow: /

# Training-only crawlers: blocked
User-agent: CCBot
User-agent: Bytespider
User-agent: Google-Extended
Disallow: /

Sitemap: https://zamn.app/sitemap.xml
'''
