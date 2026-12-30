"""Tool pages: AI, page builder, blog tool, marketing, storage, integrations, all features, launch."""
from pathlib import Path

from features import GROUPS, NEWS
from kit import *  # noqa: F401,F403
from pages_people import shot

PAGES = []
ROOT = Path(__file__).resolve().parent.parent


def add(slug, name, title, desc, body, qs=None, end='', kind='Service', **kw):
    PAGES.append(dict(slug=slug, name=name, title=title, desc=desc, body=body, faq=qs, final=end, type=kind, **kw))


# ---------------------------------------------------------------- ai
def out(ask, inner):
    return f'<p class="ask">{ask}</p><div class="out">{inner}</div>'


CMD = [
    ('course', 'أنشئ دورة', 'وحدات ودروس جاهزة للتعديل', 'أنشئ دورة عن أساسيات التسويق في أربع وحدات', '<p class="muted">مسودة جاهزة للمراجعة</p><ol><li>اعرف عميلك قبل منتجك</li><li>اكتب رسالة واضحة</li><li>اختر القناة المناسبة</li><li>قِس وحسّن</li></ol>'),
    ('stats', 'اسأل عن أرقامك', 'إحصاء فوري من بياناتك', 'كم متدربًا سجّل هذا الأسبوع؟', '<p class="fig">38</p><p>متدربًا جديدًا، منهم 21 في دورة التسويق.</p><p class="muted">أرقام توضيحية من منصة تجريبية</p>'),
    ('grade', 'صحّح الواجبات', 'اقتراح درجة تقبله أو ترفضه', 'راجع واجب ليان في الوحدة الثانية', '<p>الدرجة المقترحة: <b>8 من 10</b></p><ul><li>التحليل واضح ومدعوم بمثالين</li><li>ينقصه ربط النتيجة بالجمهور المستهدف</li></ul><p class="muted">بانتظار اعتمادك</p>'),
    ('ticket', 'رُدّ على التذاكر', 'رد مقترح أو إرسال مباشر', 'اكتب ردًا على تذكرة الشهادة', '<p>أهلًا سارة، تصدر شهادتك تلقائيًا بعد اجتياز الاختبار النهائي. بقي لك درس واحد في الوحدة الرابعة.</p><p class="muted">عدّل الرد أو أرسله</p>'),
    ('article', 'انشر مقالًا', 'مقالات وصفحات تعريفية', 'اكتب مقالًا قصيرًا عن اختيار الدورة المناسبة', '<p><b>كيف تختار دورتك القادمة؟</b></p><p>ابدأ من المهارة التي تحتاجها في عملك خلال الشهور الثلاثة القادمة، ثم اسأل عن المدرّب والمخرجات.</p><p class="muted">مسودة في مدونتك</p>')]
ASK = f'<div class="console one">{out(CMD[0][3], CMD[0][4])}</div>'
CMDS = '<ul class="cmds">' + ''.join(f'<li><p class="cmd-t"><b>{t}</b><span>{s}</span></p><p class="ask">{q}</p><div class="cmd-a">{o}</div></li>' for _, t, s, q, o in CMD[1:]) + '</ul>'
add('ai', 'زامن AI', 'زامن AI | مساعد ينشئ الدورات ويصحّح ويرد على التذاكر',
    'اطلب من زامن AI إنشاء دورة أو تصحيح واجب أو الرد على تذكرة أو قراءة أرقامك، بالكتابة أو الصوت، واربط منصتك مع ChatGPT وClaude وGemini. جرّبه 14 يومًا مجانًا.',
    hero('اطلب بالعربية، وراجع قبل النشر.', 'مساعد يعرف منصتك ودوراتك ومتدربيك. تكتب الطلب، فتعود إليك مسودة تعدّلها.', ASK, split=True)
    + sec('أربعة طلبات أخرى، بالطريقة نفسها.', '', CMDS)
    + rows(row2('منصتك داخل ChatGPT وClaude وGemini.', 'اربط حسابك وأدر منصتك من المحادثة التي تستخدمها كل يوم. أنت تحدد ما يُسمح للمساعد بقراءته أو تعديله.', '<div class="panel"><div style="display:flex;flex-wrap:wrap;gap:14px;margin-block-end:18px"><div class="app" style="flex:1 1 180px;background:var(--card)">' + logo('openai') + '<b>ChatGPT</b><p>متصل</p></div><div class="app" style="flex:1 1 180px;background:var(--card)">' + logo('claude') + '<b>Claude</b><p>متصل</p></div><div class="app" style="flex:1 1 180px;background:var(--card)">' + logo('gemini') + '<b>Gemini</b><p>متصل</p></div></div><div class="groups"><ul><li style="background:var(--card)"><span>قراءة التقارير</span><i>مسموح</i></li><li style="background:var(--card)"><span>إنشاء مسودة دورة</span><i>مسموح</i></li><li style="background:var(--card)"><span>حذف المستخدمين</span><i>ممنوع</i></li></ul></div></div>', ['جدولة مهام متكررة من ChatGPT', 'إعداد حملة بريدية مع MailerLite']),
           row2('تكلّم بدل أن تكتب.', 'سجّل طلبك صوتيًا، وراجع النص المكتوب وعدّله قبل التنفيذ.', '<div class="panel" style="display:grid;gap:18px"><div class="bars" style="height:72px;gap:5px">' + ''.join(f'<i style="--v:{v};background:var(--zamn)"></i>' for v in [.2, .45, .8, .55, .95, .6, .35, .7, 1, .5, .3, .65, .85, .4, .2, .55, .75, .3]) + '</div><p class="plate">جهّز اختبارًا من عشرة أسئلة عن الوحدة الأولى</p></div>', flip=True), band=True)
    + sec('القرار يبقى لك.', '', bento(
        bn('مسودة أولًا', 'المقترح لا يصل إلى متدربيك قبل أن تعتمده.', 'bn-big is-inverted'), bn('اقبل أو ارفض', 'درجة الواجب اقتراح، وتضيف ملاحظاتك عليه.', 'bn-big'),
        bn('صلاحيات تحددها', 'امنح كل اتصال ما يحتاجه فقط.', 'bn-big'), bn('يعمل مع بياناتك', 'الإجابات عن الأرقام من منصتك مباشرة.', 'bn-big tinted'))),
    ('أسئلة عن زامن AI.', [('هل ينشر المساعد شيئًا دون إذني؟', 'أنت تختار. يقترح المساعد الرد أو الدرجة لتعتمدها، أو تسمح له بالإرسال في مهام تحددها.'),
                           ('هل أحتاج إلى اشتراك في ChatGPT أو Claude أو Gemini؟', 'فقط إذا أردت إدارة منصتك من داخل هذه التطبيقات. المساعد داخل زامن لا يحتاج إلى ذلك.')]),
    final('اطلب أول دورة.'))

# ---------------------------------------------------------------- page-builder
COLORS = [('#0787ff', 'أزرق'), ('#0f7b6c', 'أخضر'), ('#8b3ff0', 'بنفسجي'), ('#d9480f', 'برتقالي')]
PB = ('<div class="pb" data-w="builder"><div class="pb-side"><p class="pb-t">أقسام الصفحة</p><ul class="pb-list"></ul><div class="pb-add">' + ''.join(f'<button type="button" value="{v}">+ {t}</button>' for v, t in [('hero', 'الواجهة'), ('courses', 'الدورات'), ('quote', 'رأي متدرب'), ('prices', 'الأسعار'), ('video', 'فيديو'), ('form', 'نموذج')])
      + '</div><p class="pb-t">لون الهوية</p><div class="pb-colors">' + ''.join(f'<button type="button" value="{c}" style="--c:{c}" aria-label="{n}" {pressed(i == 0)}></button>' for i, (c, n) in enumerate(COLORS)) + '</div></div>'
      '<div class="pb-view" data-dev="desk"><div class="opts center"><button type="button" data-dev-btn value="desk" aria-pressed="true">كمبيوتر</button><button type="button" data-dev-btn value="phone" aria-pressed="false">جوال</button></div><div class="pb-canvas"></div></div></div>')
add('page-builder', 'مصمّم المواقع', 'مصمّم المواقع بالسحب والإفلات | صفحات لدوراتك من زامن',
    'صمّم موقع أكاديميتك بالسحب والإفلات: أقسام جاهزة، ومعاينة على كل جهاز، وتحسين لمحركات البحث، ونطاقك الخاص. جرّب زامن 14 يومًا مجانًا.',
    hero('رتّبها كما تتخيّلها.', 'هذا مصمّم مصغّر يعمل الآن. أضف قسمًا، وغيّر الترتيب واللون، وشاهد الجوال.', PB, tool=True)
    + rows(row2('أقسام مرسومة، تنتظر كلامك.', 'اختر القسم من صورته، ثم ضع نصك وصورتك. ولكل قسم أكثر من شكل.', shot('v5-sections', 812, 644, 'نافذة إضافة قسم في مصمّم زامن: قوالب جاهزة تختار منها بالصورة', phone=(404, 522))), band=True)
    + sec('كل ما تحتاجه الصفحة الجيدة.', '', bento(
        bn('ابدأ من قالب', 'صفحة هبوط أو تعريف أو بيع، وعدّل عليها.', 'bn-big'), bn('حفظ تلقائي', 'أغلق المتصفح وارجع لتجد عملك.', 'bn-big tinted'),
        bn('جاهز لمحركات البحث', 'عنوان ووصف ورابط لكل صفحة، وبيانات Schema.', 'bn-big is-inverted', cta(btn('جرّب معاينة جوجل', 'blogs-and-articles.html#preview', 'tonal'), center=False)),
        bn('سريع وآمن', 'تحميل تدريجي للصور، وشبكة توزيع محتوى، وشهادة SSL.', 'bn-big')), band=False)
    + rows(row2('لديك مبرمج؟ المساحة مفتوحة.', 'أضف HTML وCSS وJavaScript حيث تحتاج، ودون أن تبني الموقع من الصفر.', '<pre tabindex="0" role="region" aria-label="مثال على كود CSS" dir="ltr" style="margin:0;background:#1d1d1f;color:#f5f5f7;border-radius:var(--r-card);padding:28px;font-size:.9375rem;line-height:1.9;overflow-x:auto;text-align:left"><code>.course-card {\n  border-radius: 24px;\n  background: #eef6ff;\n}</code></pre>', ['تخصيص كامل بـCSS وJS', 'ربط نطاقك الخاص']), band=True)
    + sec('مواقع بُنيت على زامن.', '', sites([5, 1, 10]) + cta(btn('شاهد كل المنصات', 'customers.html', 'tonal')) ),
    ('أسئلة عن المصمّم.', [('هل أحتاج إلى خبرة تصميم؟', 'لا. تبدأ من قالب متناسق وتغيّر النصوص والصور والألوان.'),
                           ('هل يظهر شعار زامن في موقعي؟', 'لا. تزيل العلامة المائية ويبقى شعارك وحده.'),
                           ('هل أغيّر ألوان المنصة كاملة؟', 'نعم، ومعها نوع الخط.')]),
    final('ابنِ صفحتك الأولى.'))

# ---------------------------------------------------------------- blogs-and-articles
SERP = ('<div class="row2" data-w="serp"><div class="panel" style="display:grid;gap:22px"><label class="fld"><span>عنوان المقال في البحث <small></small></span><input type="text" maxlength="90" value="كيف تختار دورة إدارة المشاريع المناسبة لمستواك؟" placeholder="اكتب عنوان المقال"></label>'
        '<label class="fld"><span>الوصف <small></small></span><textarea rows="4" maxlength="220" placeholder="اكتب وصفًا مختصرًا">خمسة أسئلة تساعدك على اختيار الدورة: المستوى، والمدة، والمدرّب، والتطبيق العملي، والشهادة. مع جدول مقارنة جاهز للاستخدام.</textarea></label></div>'
        '<div class="serp" aria-live="polite"><p class="site"><i>أ</i><span>أكاديمية المهارات<br><span dir="ltr">example.sa/blog</span></span></p><p class="t"></p><p class="d"></p></div></div>')
FOUND = ('<div class="found"><p class="q">كيف أختار دورة إدارة مشاريع؟</p><div class="serp"><p class="site"><i>أ</i><span>أكاديمية المهارات<br><span dir="ltr">example.sa/blog</span></span></p><p class="t">كيف تختار دورة إدارة المشاريع المناسبة لمستواك؟</p><p class="d">خمسة أسئلة قبل التسجيل: المستوى، والمدة، والمدرّب، والتطبيق العملي، والشهادة.</p></div>'
         '<div class="serp ghost" aria-hidden="true"><i></i><i></i><i></i></div><div class="serp ghost" aria-hidden="true"><i></i><i></i></div></div>')
add('blogs-and-articles', 'المدونة والمقالات', 'أنشئ مدونة لأكاديميتك ومقالات تظهر في البحث | زامن',
    'اكتب مقالات في منصتك نفسها، واضبط عنوانها ووصفها في نتائج البحث، واربطها بدوراتك ليصل القارئ إلى التسجيل. جرّب زامن 14 يومًا مجانًا.',
    hero('مقال اليوم يجلب متدرب الشهر القادم.', 'يبحث الناس عن سؤال، فيجدون إجابتك على نطاقك، وبجانبها دورتك.', FOUND, split=True)
    + sec('من القراءة إلى التسجيل.', '', seq([('يبحث القارئ', 'ويجد إجابة سؤاله في مقالك.'), ('يتعرّف عليك', 'مقال مفيد على نطاقك وبهويتك.'), ('يرى الدورة', 'رابط أو زر داخل المقال في المكان المناسب.'), ('يسجّل', 'في الموقع نفسه، دون انتقال إلى متجر آخر.')]), band=True)
    + sec('جرّب عنوانك قبل النشر.', 'اكتب العنوان والوصف، وشاهد شكلهما في نتيجة البحث.', SERP, anchor='preview')
    + sec('اكتب أسرع، وانشر بثقة.', '', bento(
        bn('مسودة من زامن AI', 'اطلب مقالًا أو صفحة، ثم عدّلها بأسلوبك.', 'bn-big is-inverted', cta(btn('تعرّف على زامن AI', 'ai.html', 'tonal'), center=False)), bn('صور وفيديو وتنسيق', 'عناوين وقوائم وروابط ووسائط داخل المقال.', 'bn-big'),
        bn('مشاركة سهلة', 'رابط واضح لكل مقال ينتشر في الشبكات.', 'bn-big'), bn('تحكم كامل في SEO', 'عنوان ووصف ورابط تضبطها لكل مقال.', 'bn-big tinted'))),
    ('أسئلة عن المدونة.', [('هل المدونة على نطاقي؟', 'نعم، مقالاتك على نطاقك الخاص، فتستفيد منصتك من زياراتها.'),
                           ('هل يضمن ضبط العنوان والوصف ظهوري أولًا؟', 'لا أحد يضمن ذلك. الضبط الجيد يساعد محرك البحث والقارئ على فهم المقال، والمحتوى المفيد هو الأساس.')]),
    final('اكتب أول مقال.'))

# ---------------------------------------------------------------- marketing
SRC = [('ig', 'إنستغرام', 'إعلان قصة', ['يشاهد إعلان الدورة', 'يصل إلى صفحة هبوط بعرض محدد', 'يسجّل بريده أو يشتري', 'يقيس Meta Pixel النتيجة']),
       ('tt', 'تيك توك', 'فيديو قصير', ['يشاهد مقطعًا تعليميًا', 'يفتح رابط الصفحة', 'يجرّب درسًا مجانيًا ثم يشتري', 'يسجّل TikTok Pixel عملية الشراء']),
       ('sc', 'سناب شات', 'إعلان عام', ['يسحب للأعلى', 'يصل إلى عرض الموسم', 'يستخدم كود الخصم', 'يقيس Snapchat Pixel العائد']),
       ('gg', 'بحث جوجل', 'مقال من مدونتك', ['يبحث عن سؤال', 'يقرأ مقالك', 'يفتح الدورة من داخل المقال', 'يعرض Google Analytics المسار كاملًا'])]
FLOW = ('<div class="receipt"><p class="rc-top"><span class="okline">اشتراك جديد</span><b>299 ر.س</b></p><p class="rc-name">دورة التسويق بالمحتوى</p><ol class="trace"><li><b>إعلان قصة في سناب شات</b><span>يراك</span></li><li><b>صفحة هبوط: عرض الموسم</b><span>يزورك</span></li><li><b>كود الخصم <bdi dir="ltr">SNAP15</bdi></b><span>يقرر</span></li><li><b>دفع بمدى، وسجّله Snapchat Pixel</b><span>تعرف النتيجة</span></li></ol><p class="fineprint">مثال توضيحي لطريق حملة واحدة.</p></div>')
LG = {'ig': 'meta', 'tt': 'tiktok', 'sc': 'snapchat', 'gg': 'googleanalytics'}
WAYS = '<div class="ways">' + ''.join(f'<article><h3>{t}<small>{s}</small></h3><p>{st[0]}، ثم {st[1]}.</p><div class="way-end">{logos(LG[k])}<p class="okline">{st[3]}</p></div></article>' for k, t, s, st in SRC) + '</div>'
add('connecting-with-marketing-platforms', 'أدوات التسويق', 'أدوات التسويق للدورات | بكسل وبريد وكوبونات وعمولة | زامن',
    'اربط منصتك مع Meta وTikTok وSnapchat وGoogle Analytics وHubSpot وMailerLite، وتابع الحملة من الإعلان إلى الشراء. جرّب زامن 14 يومًا مجانًا.',
    hero('من أين جاء هذا المشترك؟', 'اربط قنواتك مرة، وتتبّع كل عملية بيع حتى الإعلان الذي بدأت منه.', FLOW, split=True)
    + sec('لكل قناة طريق، ولكل طريق قياس.', '', WAYS)
    + rows(row2('بريد يصل في وقته.', 'اربط MailerLite وابنِ سلسلة رسائل تعمل وحدها، من قوالب جاهزة.', '<ol class="mails">' + ''.join(f'<li><small>{d}</small><span>{t}</span></li>' for d, t in [('فورًا', 'أهلًا بك، هذا درسك المجاني'), ('بعد يومين', 'كيف طبّقت سارة ما تعلّمته'), ('بعد 5 أيام', 'خصم ينتهي الخميس على الدورة كاملة')]) + '</ol>', ['جدولة الإرسال حسب وقت جمهورك', 'رسالة لمن ترك السلة قبل الدفع'], more=logos('mailerlite')), band=True)
    + rows(row2('لكل حملة كود، فتعرف أثرها.', 'خصم بنسبة أو مبلغ، بعدد مرات وتاريخ انتهاء. وترى كم مرة استُخدم كل كود.', shot('v3-coupons-phone', 510, 538, 'أكواد خصم في زامن مع قيمة كل كود وعدد مرات استخدامه')),
           row2('شركاؤك يبيعون معك.', 'لكل مسوّق رمز إحالة، وترى الزيارات والمبيعات التي جاءت منه وعمولته.', shot('v3-referrals-phone', 580, 276, 'أرقام الإحالات في زامن'), flip=True))
    + sec('وتصل إلى أدواتك الأخرى.', '', bento(
        bn('إدارة علامات جوجل', 'كل أكواد التتبع في مكان واحد دون تعديل الموقع.', 'bn-big tinted', logos('googletagmanager', 'googleanalytics')), bn('CRM مع HubSpot', 'بيانات المهتمين تصل إلى فريق المبيعات.', 'bn-big', logos('hubspot'))))
    + '<div class="wrap">' + cta(btn('شاهد كل التكاملات', 'integrations.html', 'tonal')) + '</div>',
    ('أسئلة عن التسويق.', [('هل أحتاج إلى مبرمج لإضافة البكسل؟', 'لا. تضع معرّف الحساب في الإعدادات، أو تضيف كل الأكواد عبر Google Tag Manager.'),
                           ('هل أعرف من ترك السلة قبل الدفع؟', 'نعم. يعرض لك تقرير السلة المتروكة من توقّف قبل الدفع، فتعود إليه بعرض مناسب.')]),
    final('أطلق حملتك القادمة وأنت تعرف نتيجتها.'))

# ---------------------------------------------------------------- cloud-storage
TANK = ('<div class="duo panel" data-w="storage"><div style="display:flex;flex-direction:column;gap:28px;justify-content:center">'
        + ''.join(rng(t, 0, m, v, s, f'data-gb="{g}"') for t, m, v, s, g in [('ساعات فيديو', 60, 10, 1, .7), ('ملفات PDF', 500, 80, 10, .005), ('عروض تقديمية', 200, 20, 5, .02), ('ساعات صوت', 100, 8, 1, .06)])
        + '<p class="fineprint">تقدير منّا: ساعة الفيديو 0.7 جيجا، والصوت 60 ميجا، والعرض 20 ميجا، وملف PDF خمسة ميجا. تختلف حسب الجودة.</p></div><div class="tank" aria-live="polite"><div><span class="big" data-gb>8.3</span> جيجا</div><p style="font-weight:700">المساحة التي تحتاج إليها</p></div></div>')
add('cloud-storage', 'التخزين السحابي', 'التخزين السحابي لملفات الدورات | زامن',
    'احفظ ملفات دوراتك وفريقك في مكان واحد مشفّر، وشاركها برابط، ووسّع المساحة عند الحاجة. احسب المساحة التي تكفيك وجرّب زامن 14 يومًا مجانًا.',
    hero('كم مساحة تكفي دوراتك؟', 'مساحة إضافية فوق خطتك، ترقّيها عندما تحتاجها. حرّك الأرقام لتعرف ما يكفيك.', TANK, tool=True)
    + rows(row2('الملف مع الدورة، لا في بريد قديم.', 'فيديو الدرس وعرضه وواجبه في مكان واحد، يصل إليها فريقك من أي جهاز.', '<div class="panel"><div class="groups"><ul>' + ''.join(f'<li style="background:var(--card)"><span>{a}</span><i>{b}</i></li>' for a, b in [('الوحدة الأولى، فيديو', '640 ميجا'), ('عرض اللقاء المباشر', '18 ميجا'), ('نموذج الواجب', '2 ميجا')]) + '</ul></div></div>', ['مشاركة برابط مع من تختار', 'تعديل مشترك على الملف نفسه', 'ملفات مشفّرة']), band=True),
    ('أسئلة عن التخزين.', [('ماذا لو امتلأت المساحة؟', 'تضيف مساحة باشتراك شهري أو سنوي، والسنوي أوفر.'),
                           ('هل أستطيع استضافة الفيديو خارج زامن؟', 'نعم. ضمّن مقاطع YouTube وملفات Google Drive داخل الدروس، فلا تُحسب من مساحتك.')]),
    final('ارفع أول ملف.'))

# ---------------------------------------------------------------- integrations
APPS = [('pay', 'الدفع والتقسيط', [('Apple Pay', 'دفع بلمسة على أجهزة Apple', 'applepay'), ('مدى', 'بطاقات الشبكة السعودية', 'mada'), ('Visa', 'بطاقات الائتمان والخصم', 'visa'), ('Mastercard', 'بطاقات محلية ودولية', 'mastercard'), ('تابي', 'تقسيم المبلغ على دفعات', 'tabby'), ('تمارا', 'اشترِ الآن وادفع لاحقًا', 'tamara'), ('جيل باي', 'خيار تقسيط إضافي', 'jeel'), ('InstaPay', 'مدفوعات فورية في مصر', 'instapay'), ('المحافظ الإلكترونية', 'فودافون كاش وأورنج واتصالات', 'wallet'), ('التحويل البنكي', 'إيصال تراجعه ثم توافق', 'bank')]),
        ('ai', 'الذكاء الاصطناعي', [('ChatGPT', 'أدر منصتك من المحادثة', 'openai'), ('Claude', 'أنشئ واسأل عن أرقامك', 'claude'), ('Gemini', 'أدر منصتك بمساعد Google', 'gemini'), ('Cursor', 'للمطوّرين في فريقك', 'cursor'), ('VS Code', 'اربط بيئة البرمجة', 'vscode')]),
        ('content', 'المحتوى', [('H5P', 'أنشطة تفاعلية داخل الدرس', 'h5p'), ('YouTube', 'ضمّن الفيديو في الدرس', 'youtube'), ('Google Drive', 'ملفات وعروض من حسابك', 'googledrive'), ('Google Sheets', 'تصدير بيانات الطلاب والطلبات', 'googlesheets'), ('Microsoft 365', 'مستندات أوفيس السحابية', 'microsoft365'), ('Genially', 'عروض تفاعلية', 'genially'), ('Slideshare', 'عروض منشورة', 'slideshare'), ('Scribe', 'أدلة خطوة بخطوة', 'scribe'), ('Safe Exam Browser', 'اختبارات في بيئة مقفلة', 'safeexam')]),
        ('mkt', 'التسويق والتحليل', [('Google Analytics', 'مصادر الزيارات والتحويل', 'googleanalytics'), ('Google Tag Manager', 'كل الأكواد في مكان', 'googletagmanager'), ('Meta Pixel', 'قياس إعلانات فيسبوك وإنستغرام', 'meta'), ('TikTok Pixel', 'أداء إعلانات الفيديو', 'tiktok'), ('Snapchat Pixel', 'عائد إعلانات القصص', 'snapchat'), ('X Pixel', 'تحويلات إعلانات X', 'x'), ('LinkedIn Insight Tag', 'حملات موجّهة للشركات', 'linkedin'), ('Hotjar', 'خرائط حرارية للصفحات', 'hotjar'), ('Microsoft Clarity', 'تسجيل سلوك الزوار', 'clarity'), ('HubSpot', 'إدارة علاقات العملاء', 'hubspot'), ('MailerLite', 'رسائل ونشرات بريدية', 'mailerlite')]),
        ('live', 'اللقاءات والتواصل', [('Zoom', 'افتح لقاءات Zoom من الأكاديمية', 'zoom'), ('Google Meet', 'دروس مباشرة برابط', 'googlemeet'), ('Microsoft Teams', 'اجتماعات فريقك وطلابك', 'microsoftteams'), ('Calendly', 'جدولة المواعيد', 'calendly'), ('واتساب', 'زر تواصل مباشر', 'whatsapp')]),
        ('auto', 'الأتمتة والمطوّرين', [('Zapier', 'اربط آلاف التطبيقات', 'zapier'), ('Make', 'سيناريوهات تعمل وحدها', 'make'), ('n8n', 'مسارات عمل متقدمة', 'n8n'), ('API', 'صل بياناتك بأنظمتك', 'api'), ('Webhooks', 'إشعار فوري عند كل حدث', 'webhooks')]),
        ('gov', 'الجهات الرسمية', [('المركز الوطني للتعليم الإلكتروني', 'متطلبات الجودة والترخيص', 'nelc'), ('المركز السعودي للأعمال', 'توثيق متجرك ونشاطك', 'sbc')])]
total = sum(len(x[2]) for x in APPS)
VIA = [('Slack', 'رسالة لفريقك عند كل عملية بيع', 'slack'), ('Gmail', 'بريد مخصص بعد الشراء', 'gmail'), ('Google Calendar', 'موعد متابعة في تقويمك', 'googlecalendar'), ('Notion', 'صفحة لكل عميل جديد', 'notion'), ('Airtable', 'سجل لكل طلب', 'airtable'), ('Trello', 'بطاقة متابعة لكل عملية', 'trello'), ('Telegram', 'تنبيه بيع على جوالك', 'telegram'), ('Discord', 'إشعار في قناة فريقك', 'discord')]  # not Zamn integrations: apps listed on zapier.com, checked 2026-12-23
GRID = ('<div data-w="filter"><div class="finder"><label class="fld"><span class="sr-only">ابحث عن تطبيق</span><input type="search" placeholder="ابحث: زووم، مدى، Zapier" style="background:var(--mist)"></label>'
        '<div class="opts" role="group" aria-label="نوع التكامل" data-set="f"><button type="button" value="*" aria-pressed="true">الكل</button>' + ''.join(f'<button type="button" value="{k}" aria-pressed="false">{t}</button>' for k, t, _ in APPS)
        + '</div><p class="count" aria-live="polite" data-tpl="النتائج: # من التكاملات" data-none="لا نتيجة بهذا الاسم. اسألنا عبر واتساب، فقد يصل إليه Zapier أو Make."></p></div><div class="grid-apps">'
        + ''.join(f'<article class="app" data-f="{k}">{logo(i)}<b>{n}</b><p>{d}</p>{"<span class=sr-only>زووم</span>" if n == "Zoom" else ""}</article>' for k, _, xs in APPS for n, d, i in xs) + '</div></div>')
FAN = ('<div class="fan"><div class="fan-sale is-inverted"><small>عملية شراء جديدة</small><b>أساسيات التسويق</b><span>ريم عبدالله، 299 ر.س</span></div><ul>'
       + ''.join(f'<li>{mark(i, n)}<b>{n}</b><span>{d}</span></li>' for i, n, d in [('meta', 'Meta Pixel', 'يحسب الشراء لإعلانك'), ('googlesheets', 'Google Sheets', 'يضيف ريم إلى جدول المتدربين'), ('mailerlite', 'MailerLite', 'يضمّها إلى قائمة رسائلك'), ('webhooks', 'Webhooks', 'يبلّغ نظام جهتك بالدفع'), ('zapier', 'Zapier', 'يرسل تنبيهًا إلى فريقك')]) + '</ul></div>')
HOW = trio([('مفتاح تنسخه مرة', '<p>تنسخ مفتاح الربط من حسابك هناك، وتضعه في إعدادات زامن.</p>' + logos('zoom', 'calendly', 'mailerlite', cls='is-small')), ('معرّف للتتبع', '<p>رقم حساب الإعلانات أو التحليل، وتبدأ القياس.</p>' + logos('meta', 'googletagmanager', 'googleanalytics', cls='is-small')),
            ('تضمين في الدرس', '<p>تلصق الرابط فيظهر المحتوى بين دروسك.</p>' + logos('youtube', 'genially', 'googledrive', cls='is-small')), ('للمطوّرين', '<p>إشعار عند الدفع أو طالب جديد أو تسليم أو تذكرة، ومعه API.</p>' + logos('webhooks', 'api', cls='is-small'))]).replace('class="trio"', 'class="trio is-four"')
add('integrations', 'التكاملات', f'تكاملات زامن | {total} تطبيقًا للدفع والتسويق والذكاء الاصطناعي',
    'اربط منصتك مع مدى وApple Pay وتابي وZoom وChatGPT وGemini وZapier وغيرها. ابحث عن التطبيق الذي تستخدمه في قائمة تكاملات زامن.',
    hero('أدواتك التي تعرفها، موصولة.', 'ابحث عن التطبيق الذي تستخدمه، أو تصفّح حسب المهمة.', GRID, tool=True)
    + sec('عملية شراء واحدة. كل أدواتك تعرف.', 'اشترت ريم دورة التسويق. هذا ما يصل بعدها، دون أن تنسخ شيئًا بيدك.', FAN, band=True)
    + sec('كيف يتم الربط؟', 'أربع طرق، ومعظمها لا يحتاج إلى مبرمج.', HOW)
    + rows(row2('لم تجد تطبيقك؟ صِله بنفسك.', 'عندما يشتري متدرب، يصل الإشعار إلى الأداة التي تريدها: جدول أو CRM أو رسالة لفريقك.', '<div class="panel"><ol class="flow" style="--n:3"><li><b>شراء جديد</b><p>في منصتك</p></li><li><b>Zapier أو Make</b><p>يستلم الحدث</p>' + logos('zapier', 'make', 'n8n', cls='is-small') + '</li><li><b>أداتك</b><p>تنفّذ الخطوة</p></li></ol></div>', ['Zapier وMake وn8n دون برمجة', 'API وWebhooks لفريقك التقني']), band=True)
    + sec('وتصل إلى هذه عبر Zapier.', 'أمثلة تعمل وحدها بعد كل عملية شراء.', '<div class="grid-apps">' + ''.join(f'<article class="app">{logo(i)}<b>{n}</b><p>{d}</p></article>' for n, d, i in VIA) + '</div>'),
    ('أسئلة عن التكاملات.', [('هل التكاملات ضمن الاشتراك؟', 'معظمها ضمن الاشتراك، والربط مع المركز الوطني باقة منفصلة. تجد القائمة الكاملة في <a href="pricing.html">صفحة الأسعار</a>.'),
                             ('هل أدفع اشتراك التطبيق نفسه؟', 'نعم إذا كان تطبيقًا مدفوعًا مثل Zoom أو Zapier. زامن تصل بينهما ولا تبيع اشتراكه.')]),
    final('اربط أول أداة.'))


# ---------------------------------------------------------------- features (the list lives in features.py)
n_features = sum(len(x) for _, _, x in GROUPS)
COUNT = {k: len(x) for k, _, x in GROUPS}


def job(verb, text, go, art, cls=''):
    """One job card: what you do, a scene from the platform, and a way into the full list."""
    name = next(n for k, n, _ in GROUPS if k == go)
    return (f'<article class="bn {cls}"><div class="bn-copy"><h2>{verb}</h2><p>{text}</p></div><div class="bn-art" aria-hidden="true">{art}</div>'
            f'<a class="link-arrow" href="#find" data-go="{go}">{name}: {COUNT[go]} {"ميزات" if COUNT[go] < 11 else "ميزة"} {CHEV}</a></article>')


WAVE = ''.join(f'<i style="--v:{v}"></i>' for v in (.3, .55, .9, .6, .35, .75, 1, .5, .7, .4, .85, .6, .3, .5, .8, .45, .65, .35))
EYES = ((0, 0), (12, 0), (0, 12))   # the three corner squares of a QR code; the rest is a drawing, not a working code
QR = ('<svg viewBox="0 0 19 19"><path fill="#1d1d1f" d="' + ''.join(f'M{x} {y}h1v1h-1z' for y in range(19) for x in range(19)
      if (x * 5 + y * 3 + x * y) % 7 % 2 and not any(a - 1 <= x <= a + 7 and b - 1 <= y <= b + 7 for a, b in EYES))
      + ''.join(f'M{a} {b}h7v7h-7zM{a + 1} {b + 1}v5h5v-5zM{a + 2} {b + 2}h3v3h-3z' for a, b in EYES) + '"/></svg>')
JOBS = ('<div class="bento on-canvas jobs">'
        + job('علّم', 'رتّب الدروس في أقسام، وافتح كل قسم في يومه.', 'teach', '<ol class="fx-path"><li class="ok"><b>المقدمة</b><span>فيديو وملف</span></li><li class="on"><b>أساسيات البيع</b><span>يتابع الآن</span></li><li><b>المشروع النهائي</b><span>يفتح 12 يناير</span></li></ol>', 'bn-big')
        + job('اختبر', 'أسئلة نص وصوت، بوقت محدد وبيئة مقفلة.', 'test', f'<div class="fx-exam"><p><span>استمع ثم أجب</span><b>18:42</b></p><div class="fx-wave">{WAVE}</div><ul><li>في المطار</li><li class="on">في الفندق</li></ul></div>', 'bn-big is-inverted')
        + job('بِع', 'يمسح الرمز بالآيفون ويدفع.', 'sell', '<div class="fx-pay"><span class="fx-qr">' + QR + '</span><b>299 ر.س</b></div>')
        + job('تواصل', 'محادثة خاصة وملفات بين الطالب ومعلمه.', 'talk', '<div class="fx-chat"><p>أستاذة، هل الملخص مرفق مع الدرس الثالث؟</p><p class="me">نعم، وهذه نسخة محدّثة منه.<span dir="ltr">lesson-3.pdf</span></p><small>قُرئت</small></div>', 'bn-big tinted')
        + job('قِس', 'مصدر كل زيارة وكل عملية بيع.', 'data', '<ul class="fx-src"><li style="--v:.92"><span>بحث Google</span></li><li style="--v:.64"><span>إنستغرام</span></li><li style="--v:.38"><span>رابط مباشر</span></li></ul>')
        + job('احمِ', 'علامة مائية على الفيديو، وجلسة واحدة لكل حساب، ودخول بالبصمة.', 'safe', '<div class="fx-vid"><span>أكاديمية المهارات</span><span>أكاديمية المهارات</span><i></i></div>', 'full fx-safe')
        + '</div>')
FIND = ('<div class="fx-find" data-w="filter"><div class="finder"><label class="fld"><span class="sr-only">ابحث في الميزات</span><input type="search" placeholder="ابحث: شهادة، كوبون، حضور"></label>'
        '<p class="fx-try"><span>جرّب:</span>' + ''.join(f'<button type="button" data-q="{q}">{q}</button>' for q in ('منع الغش', 'ولي الأمر', 'كوبون', 'QR', 'بصمة')) + '</p></div>'
        '<div class="fx-cols"><div class="fx-side"><div class="opts" role="group" aria-label="قسم الميزات" data-set="f">'
        + ''.join(f'<button type="button" value="{k}" {pressed(i == 0)}>{n} <small>{len(x)}</small></button>' for i, (k, n, x) in enumerate(GROUPS))
        + f'<button type="button" value="*" aria-pressed="false">كل الأقسام <small>{n_features}</small></button></div></div><div class="fx-list">'
        '<p class="count" aria-live="polite" data-tpl="الميزات المطابقة: #" data-none="لا ميزة بهذا الاسم. جرّب كلمة أخرى أو اسألنا عبر واتساب."></p>'
        + ''.join(f'<section class="fgroup"><h3>{n}</h3><ul>' + ''.join(f'<li data-f="{k}" data-k="{w}"><b>{f}</b><p>{d}</p></li>' for f, d, w in x) + '</ul></section>' for k, n, x in GROUPS) + '</div></div></div>')
FRESH = ('<ol class="fx-news">' + ''.join(f'<li><h3>{m}</h3><ul>' + ''.join(f'<li><b>{a}</b><p>{b}</p></li>' for a, b in x) + '</ul></li>' for m, x in NEWS) + '</ol>'
         + cta(link('كل التحديثات', 'https://changelog.zamn.app')))
add('features', 'كل الميزات', 'كل ميزات زامن | التعليم والبيع والاختبارات والتقارير',
    f'تعرّف على {n_features} ميزة في زامن مع شرح كل واحدة: الدورات والاختبارات والشهادات والدفع والمحادثات والتقارير والحماية، وابحث عمّا تحتاجه.',
    hero('ستة أعمال تنجزها من لوحة واحدة.', 'من شرح الدرس إلى تحصيل ثمنه ومتابعة أثره. وتحت كل عمل ميزاته كاملة.', JOBS, second=link('ابحث عن ميزة', '#find'))
    + sec('هل زامن فيه…؟', f'اكتب ما تبحث عنه، أو تصفّح {n_features} ميزة حسب القسم.', FIND, band=True, anchor='find')
    + sec('وصل حديثًا.', 'ميزات أضفناها في الأشهر الأخيرة.', FRESH),
    ('أسئلة عن الميزات.', [('هل لدى زامن تطبيق جوال؟', 'نعم. يدير صاحب المنصة منصته من تطبيق زامن على آيفون وأندرويد. ويفتح المتدربون المنصة من متصفح الجوال أو الكمبيوتر.'),
                           ('هل أحتاج إلى مبرمج لاستخدام هذه الميزات؟', 'لا. تصمّم الصفحات بالسحب والإفلات من <a href="page-builder.html">مصمّم المواقع</a>. وتخصيص CSS والويب هوكس متاحان لمن لديه فريق تقني.'),
                           ('كيف أعرف الميزات المتاحة في كل خطة؟', 'تجد كل ميزة وخططها في جدول المقارنة في <a href="pricing.html">صفحة الأسعار</a>.')]),
    final('جرّب كل الميزات 14 يومًا.', 'التجربة تفتح لك كل شيء قبل أن تشترك.', second=link('قارن الخطط', 'pricing.html')), kind='WebPage')

# ---------------------------------------------------------------- launch-your-platform
TL = [('موقع منفصل', 4, 10, -5, 4, 6), ('رابط اجتماعات', 38, 6, 3, 52, 13), ('نموذج تسجيل', 70, 14, -3, 6, 21), ('جدول إكسل', 12, 38, 4, 50, 31), ('تحويل بنكي', 45, 32, -4, 6, 42), ('ملفات على درايف', 72, 46, 5, 44, 51), ('مجموعة واتساب', 6, 68, -3, 5, 63), ('شهادات يدوية', 40, 62, 3, 52, 72), ('تذكير بالبريد', 71, 76, -4, 7, 83)]
MERGE = ('<div class="tally"><div><p><span class="big">9</span> أدوات اليوم</p><ul>' + ''.join(f'<li style="--r:{r}deg">{t}</li>' for t, _, _, r, _, _ in TL) + '</ul></div><div class="now"><p><span class="big">1</span> منصة باسمك</p><p>دخول واحد لك ولمتدربيك: دورات وحجوزات ومدفوعات وشهادات.</p></div></div>')
add('launch-your-platform', 'أطلق منصتك', 'أطلق منصتك التعليمية في ثلاث خطوات | زامن',
    'اجمع موقعك ودوراتك وحجوزاتك ومدفوعاتك في منصة واحدة باسمك، وأطلقها في ثلاث خطوات: سجّل وخصّص وانشر. جرّب زامن 14 يومًا مجانًا.',
    hero('كم أداة تفتحها لتبيع دورة واحدة؟', 'كل أداة منفصلة تعني تسجيل دخول آخر ونسخ بيانات من جديد. ومنصتك تجمعها كلها.', MERGE, split=True)
    + sec('ثلاث خطوات وتستقبل أول متدرب.', '', seq([('سجّل', 'بريدك واسم منصتك، وتبدأ التجربة 14 يومًا.'), ('خصّص', 'شعارك ونطاقك وأول دورة أو خدمة.'), ('انشر', 'فعّل الدفع وشارك الرابط.')]), band=True)
    + sec('وصلت إلى هنا من أين؟', 'لكل بداية طريق أقصر.', lks([('compare.html', 'أستخدم أدوات منفصلة', 'اعرف ما الذي يحلّ محل كل أداة.', 'قارن'), ('use-cases.html', 'أبدأ من الصفر', 'اختر نشاطك وشاهد الأدوات المناسبة له.', 'اختر نشاطك'), ('nelc.html', 'أحتاج إلى ترخيص', 'افحص جاهزيتك لمتطلبات المركز الوطني.', 'ابدأ الفحص')])),
    ('أسئلة قبل الإطلاق.', [('كم يستغرق تجهيز المنصة؟', 'تنشئ الحساب في دقائق. ومدة الإطلاق تعتمد على جاهزية محتواك. مركز الحلول الدائمة مثلًا أطلق منصته المرخّصة خلال <a href="story-permanent-solutions.html">14 يوم عمل</a>.'),
                            ('هل تساعدونني في نقل بياناتي؟', 'نعم. نراجع معك في الاجتماع التعريفي ما يمكن نقله من أدواتك الحالية. اقرأ أولًا <a href="move-to-zamn.html">ما ينتقل وكيف</a>.')]),
    final('منصتك تبدأ باسمها.'))
