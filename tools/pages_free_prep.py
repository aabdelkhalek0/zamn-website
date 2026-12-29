"""The free tools used before a course: the price calculator, the course plan and the training needs form.
Plan and approved texts: design/free-tools-plan-2.md. Scripts: pricing-tool.js (calculator) and paper.js (the two papers)."""
from kit import CHEV, bento, bn, final, hero, link, logos, rng, row2, rows, sec, seq
from pages_free_tools import COURSE, END, OWNER, POST, add, box, check, data, editor, fld, h1, pick

CREDIT = check('data-x="credit"', 'سطر «صُممت على zamn.app» أسفل الورقة', True)
SETUP = POST + '%D8%A5%D8%B9%D8%AF%D8%A7%D8%AF-%D8%AF%D9%88%D8%B1%D8%A9-%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9'
KIT = POST + '%D8%A7%D9%84%D8%AD%D9%82%D8%A7%D8%A6%D8%A8-%D8%A7%D9%84%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9'
BLOOM = POST + 'blooms-taxonomy'
NEED = POST + '%D8%A7%D9%84%D8%A7%D8%AD%D8%AA%D9%8A%D8%A7%D8%AC%D8%A7%D8%AA-%D8%A7%D9%84%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9'

# ---------------------------------------------------------------- course-pricing-calculator


def num(key, label, value, modes='', video='', unit='ريال', hint=''):
    m = f' data-for="{modes}"' if modes else ''
    v = f' data-video="{video}"' if video else ''
    h = f'<p class="hint">{hint}</p>' if hint else ''
    return f'<div{m}><label class="fld"><span><span{v}>{label}</span><small>{unit}</small></span><input type="number" data-n="{key}" value="{value}" min="0" step="any" inputmode="decimal" autocomplete="off"></label>{h}</div>'


PRICE = (box('طريقة التدريب', pick('mode', 'طريقة التدريب', [('room', 'حضوري'), ('live', 'عن بُعد مباشر'), ('video', 'مسجّل')]))
         + box('تكاليف ثابتة', '<p class="hint">تدفعها مهما كان عدد المتدربين.</p>',
               num('trainer', 'أجر المدرّب', 6000, hint='إن كنت أنت المدرّب، فاكتب أجر وقتك أيضًا.'), num('hall', 'القاعة', 3000, 'room'), num('film', 'التصوير والمونتاج', 4000, 'video'),
               '<div class="ed-two">' + num('ads', 'التسويق', 1500) + num('other', 'تكاليف أخرى', 0) + '</div>')
         + box('تكلفة كل متدرب', num('each', 'المواد والضيافة', 100, video='المواد والدعم'), num('fee', 'رسوم الدفع الإلكتروني', 2.5, unit='%', hint='الرقم مثال. اكتب النسبة من عقدك مع مزود الدفع.'))
         + box('هدفك', num('count', 'عدد المتدربين المتوقع', 20, video='عدد المبيعات المتوقع خلال سنة', unit=''), num('profit', 'الربح الذي تريده', 6000),
               '<div>' + check('data-n="vat"', 'أضف ضريبة القيمة المضافة 15%') + '<p class="hint">فعّله إذا كانت جهتك مسجّلة في الضريبة.</p></div>', '<button type="button" class="txt-btn" data-clear>امسح الأرقام</button>'))
CASES = ''.join(f'<li data-case><span>{t}</span><small></small><b></b></li>' for t in ('نصف العدد', 'العدد المتوقع', 'زيادة الربع'))
CALC = (f'<div class="ed pr" data-price><div class="ed-form">{PRICE}</div><div class="ed-view"><div class="pv-box pr-box"><span class="pv-tag">مثال</span>'
        '<div class="pr-top"><span>سعر المتدرب</span><b class="pr-sum" data-sum>950 ريالًا</b><span data-out="vat" hidden></span><span data-out="goal" hidden></span><span class="warn" data-out="wrong" role="status" hidden></span></div>'
        '<div class="pr-live"><div class="seats" aria-hidden="true"></div><p class="pr-even" data-out="even" role="status">المقعد 13 يغطي التكلفة، وما بعده ربح.</p><span class="hint" data-out="scale" hidden></span>'
        '<div><label class="rng"><span>جرّب سعرًا آخر</span><input type="range" min="470" max="1900" step="10" value="950" data-try></label><button type="button" class="txt-btn" data-back hidden>ارجع إلى السعر المحسوب</button></div>'
        f'<ul class="pr-cases">{CASES}</ul></div></div>'
        '<div class="ed-do"><p class="pr-stick" aria-hidden="true"><span>سعر المتدرب</span><b data-sum>950 ريالًا</b></p><button type="button" class="btn btn-primary" data-copy>انسخ النتيجة</button></div>'
        '<p class="hint">نتيجة تقديرية للتخطيط، ولا تشمل الزكاة أو ضريبة الدخل.</p><p class="hint ed-say" role="status"></p>'
        '<noscript><p class="warn">تحتاج هذه الأداة إلى تفعيل JavaScript في المتصفح.</p></noscript></div></div>')
PAYS = ('<div class="panel"><div class="plate cpn" role="img" aria-label="مثال لكوبون خصم في زامن"><span>كوبون</span><b dir="ltr">EARLY10</b><p>خصم 10% لأول 20 متدربًا</p></div>' + logos('tabby', 'tamara', 'jeel') + '</div>')
add('course-pricing-calculator', 'حاسبة التسعير', 'حاسبة تسعير الدورات التدريبية ونقطة التعادل | زامن',
    'احسب سعر دورتك التدريبية من التكاليف وعدد المتدربين والربح الذي تريده، واعرف كم متدربًا يغطي التكلفة. حاسبة مجانية بالريال ودون تسجيل.',
    hero(h1('حاسبة التسعير المجانية للدورات', 'كم سعر دورتك؟ ابدأ من التكلفة.'), 'اكتب تكاليفك وعدد المتدربين، وشاهد السعر والمقعد الذي يبدأ عنده الربح.', CALC, tool=True)
    + sec('كيف تحدد سعر دورة تدريبية؟', 'اجمع التكاليف الثابتة والربح الذي تريده، واقسمها على عدد المتدربين المتوقع. ثم أضف تكلفة المتدرب الواحد ورسوم الدفع.',
          seq([('اجمع', 'تكاليف 10,500 ريال، وربح 6,000 ريال، والمجموع 16,500 ريال.'), ('اقسم وأضف', 'على 20 متدربًا، ثم أضف 100 ريال لكل متدرب. الناتج 925 ريالًا.'), ('احسب الرسوم', 'مع رسوم 2.5% والتقريب إلى أقرب عشرة أعلى، السعر 950 ريالًا.')]))
    + sec('أخطاء تأكل الربح.', '', bento(
        bn('نسيان أجر وقتك', 'التحضير والتقديم والمتابعة ساعات عمل، فاحسبها.', 'bn-big'),
        bn('خصم بلا حساب', 'خصم 20% على سعر 950 يرفع نقطة التعادل من 13 متدربًا إلى 17.', 'bn-big is-inverted'),
        bn('التسعير على قاعة ممتلئة', 'جرّب نصف العدد قبل أن تعلن السعر.', 'bn-big'),
        bn('سعر دون توضيح الضريبة', 'اكتب للمتدرب المبلغ الذي سيدفعه فعلًا.', 'bn-big'), band=True), band=True)
    + rows(row2('وحين يبدأ البيع؟', 'لا تأخذ زامن نسبة من مبيعاتك. أنشئ كوبونًا بعدد مرات وتاريخ انتهاء، ودع المتدرب يقسّط عبر تابي أو تمارا أو جيل باي.', PAYS, more=link('شاهد زامن باي', 'zamn-pay.html'))),
    ('أسئلة عن التسعير.', [('ما نقطة التعادل؟', 'عدد المتدربين الذي يغطي التكاليف دون ربح أو خسارة. إذا كانت 13 متدربًا، فكل متدرب بعدهم يضيف إلى ربحك.'),
                           ('كيف أسعّر دورة مسجّلة؟', 'اختر «مسجّل»، واكتب عدد المبيعات الذي تتوقعه خلال سنة. تكلفة التصوير ثابتة، فكل عملية بيع بعد التعادل تضيف إلى ربحك.'),
                           ('هل أضيف ضريبة القيمة المضافة؟', 'إذا كانت جهتك مسجّلة فيها. وإن لم تكن متأكدًا، فراجع <a href="https://zatca.gov.sa/ar/RulesRegulations/VAT/Pages/default.aspx" rel="noopener">هيئة الزكاة والضريبة والجمارك</a> أو محاسبك.'),
                           ('هل السعر المحسوب مناسب للسوق؟', f'الحاسبة تعطيك السعر الذي يحقق هدفك. قارنه بدورات مشابهة، وإن كان مرتفعًا فراجع التكاليف أو العدد. واقرأ <a href="{SETUP}">خطوات إعداد دورة تدريبية</a>.'),
                           ('هل تُحفظ أرقامي؟', 'لا. تُحسب في متصفحك، وتختفي عند إغلاق الصفحة.')]),
    final('السعر جاهز. ابدأ البيع.', END), js='pricing-tool')

# ---------------------------------------------------------------- course-plan
VERBS = ['يشرح', 'يطبّق', 'يحلّل', 'يقارن', 'يقيّم', 'يصمّم']
PLAN = (box('جدول الأيام', rng('عدد الأيام', 1, 5, 1, 1, 'data-x="days"').replace('<output>', '<output data-for="days">1'),
            '<div class="ed-two">' + fld('وقت البداية', 'data-x="from" value="09:00"', 'time') + fld('وقت النهاية', 'data-x="to" value="12:00"', 'time') + '</div>',
            '<p class="warn" data-note="clock" role="status" hidden>اجعل وقت النهاية بعد وقت البداية.</p><div data-days></div><p class="hint">تُحفظ الخطة على جهازك فقط.</p>')
        + box('الأهداف', '<p>في نهاية الدورة يستطيع المتدرب أن:</p><div data-goals></div><p class="err" id="e-goals" role="alert" hidden>اكتب هدفًا واحدًا على الأقل.</p>',
              '<p class="warn" data-note="vague" role="status" hidden>«يفهم» و«يعرف» يصعب قياسهما. جرّب «يشرح» أو «يطبّق».</p>',
              '<button type="button" class="txt-btn" data-goal-add>أضف هدفًا</button>',
              '<div><h3>ابدأ بفعل يمكن قياسه</h3><div class="opts">' + ''.join(f'<button type="button" data-verb="{v}">{v}</button>' for v in VERBS) + '</div></div>',
              fld('الفئة المستهدفة', 'data-x="who"', more='maxlength="90" autocomplete="off" placeholder="مشرفو الفرق الجدد"'), fld('متطلبات الحضور (اختياري)', 'data-x="need"', more='maxlength="90" autocomplete="off"'))
        + COURSE + OWNER + box('الورقة', CREDIT))
AIM = [('يفهم إدارة الوقت', 'يرتّب مهام أسبوعه حسب الأولوية'), ('يعرف أساسيات Excel', 'يبني جدولًا يحسب مجموع المبيعات'), ('يتعلم خدمة العملاء', 'يرد على شكوى مكتوبة في خمس خطوات')]
AIMS = ('<div class="cmp-wrap"><table class="cmp aims"><caption class="sr-only">أمثلة لتحويل الهدف العام إلى هدف تقيسه</caption><colgroup><col><col></colgroup><thead><tr><th scope="col">هدف عام</th><th scope="col">هدف تقيسه</th></tr></thead><tbody>'
        + ''.join(f'<tr><th scope="row">{a}</th><td data-l="هدف تقيسه">{b}</td></tr>' for a, b in AIM) + '</tbody></table></div>')
OPENS = '<div class="panel"><ul class="avg" aria-label="مثال لأقسام دورة بتواريخ فتحها">' + ''.join(f'<li><span>{t}</span><b>{v}</b></li>' for t, v in [('بداية المشروع', 'مفتوح الآن'), ('المهام والمواعيد', 'يفتح 10 يناير'), ('المتابعة والتقارير', 'يفتح 17 يناير')]) + '</ul></div>'
NAV = (f'<div class="pv-nav"><button type="button" data-go="-1" aria-label="الورقة السابقة">{CHEV}</button><span data-at aria-live="polite">1 من 1</span><button type="button" data-go="1" aria-label="الورقة التالية">{CHEV}</button></div>')
add('course-plan', 'مخطط الدورة', 'نموذج خطة دورة تدريبية بجدول زمني جاهز وWord | زامن',
    'اكتب أهداف دورتك التدريبية ومحاورها، ورتّب أنشطة كل يوم بالدقائق ليُحسب الجدول الزمني تلقائيًا. اطبع الخطة أو نزّل نموذج Word مجانًا.',
    hero(h1('مخطط الدورات المجاني', 'خطة دورة تدريبية، محسوبة بالدقيقة.'), 'اكتب الأهداف، ورتّب أنشطة اليوم، ثم اطبع الخطة لك أو لفريقك.',
         editor('plan', PLAN, 'معاينة خطة الدورة', tall=True, nav=NAV, files='<a class="btn btn-tonal" href="assets/files/course-plan.docx" download>نزّل نموذج Word</a>', below='<p class="hint">نموذج Word فارغ بالأقسام نفسها، تكتب فيه خطتك.</p>'), tool=True)
    + sec('ماذا تكتب في خطة الدورة؟', 'اسم الدورة ومدتها، والفئة المستهدفة، والأهداف، والمحاور، وجدول كل يوم، وطريقة التقييم.', AIMS)
    + sec('جدول يصمد في القاعة.', '', bento(
        bn('ابدأ من الهدف', 'اكتب التمرين الذي يثبت الهدف، ثم الشرح الذي يسبقه.', 'bn-big is-inverted'),
        bn('اترك وقتًا للأسئلة', 'ضعه في الجدول، ولا تنتظر أن يبقى وقت.', 'bn-big'),
        bn('اختبر التمرين قبل الدورة', 'نفّذه بنفسك، وسجّل الوقت الذي أخذه.', 'bn-big'),
        bn('حدد ما ستختصره', 'اختر نشاطًا تتركه إذا تأخرت البداية.', 'bn-big'), band=True), band=True)
    + rows(row2('من خطة على ورق إلى دورة منشورة.', 'اكتب لزامن AI موضوع دورتك، فيعطيك مسودة تعدّلها. ثم حدد تاريخ فتح كل قسم، وتظهر اللقاءات في تقويم الدورة.', OPENS, more=link('شاهد زامن AI', 'ai.html'))),
    ('أسئلة عن خطة الدورة.', [('ما الفرق بين خطة الدورة والحقيبة التدريبية؟', f'الخطة ترتّب الأهداف والوقت. <a href="{KIT}">الحقيبة التدريبية</a> تضيف المادة العلمية والتمارين وأدلة المدرّب والمتدرب.'),
                              ('كم هدفًا تحتاج الدورة؟', f'ما يمكنك التدريب عليه وقياسه في وقتها. يبدأ النموذج بثلاثة أهداف. ولترتيبها من التذكر إلى الإنشاء، اقرأ <a href="{BLOOM}">شرح تصنيف بلوم</a>.'),
                              ('هل تُحفظ خطتي؟', 'على جهازك فقط، لتعود إليها لاحقًا. ويمكنك حذفها بضغطة.'),
                              ('هل تصلح لدورة عن بُعد؟', 'نعم. اكتب كل لقاء كأنه يوم، وقصّر الجلسات، وزد الاستراحات.')]),
    final('الخطة جاهزة. ابنِ دورتك.', END))

# ---------------------------------------------------------------- training-needs-assessment
TEAMS = [('any', 'مهارات عامة'), ('sales', 'المبيعات'), ('care', 'خدمة العملاء'), ('lead', 'المشرفون')]
SKILLS = {
    'any': ['تنظيم الوقت والأولويات', 'الكتابة المهنية', 'العرض والتقديم', 'العمل مع الفريق', 'استخدام Excel', 'حل المشكلات', 'حماية المعلومات', 'استخدام أدوات الذكاء الاصطناعي'],
    'sales': ['فهم احتياج العميل', 'عرض المنتج', 'الرد على الاعتراضات', 'التفاوض', 'إغلاق الصفقة', 'متابعة العملاء', 'استخدام نظام العملاء', 'قراءة أرقام المبيعات'],
    'care': ['الاستماع للعميل', 'الرد الكتابي', 'التعامل مع الشكاوى', 'معرفة المنتج', 'تصعيد المشكلة', 'توثيق الحالات', 'إدارة وقت الرد', 'التعامل مع عميل غاضب'],
    'lead': ['توزيع المهام', 'المتابعة وقياس الأداء', 'تقديم الملاحظات', 'إدارة الاجتماعات', 'حل الخلافات', 'تدريب الموظف الجديد', 'اتخاذ القرار', 'التخطيط للفريق'],
}
ENDS = [('slow', 'ما المهمة التي تأخذ منك وقتًا أطول مما ينبغي؟'), ('want', 'ما التدريب الذي سيساعدك هذا العام؟')]


def skill_boxes():
    out = ''
    for i, (m, t) in enumerate(TEAMS):
        out += f'<div data-mode="{m}"{" hidden" if i else ""}><h3>{t}</h3>' + ''.join(check(f'value="{m}{k}"', s, True) for k, s in enumerate(SKILLS[m])) + '</div>'
    return out + '<div><h3>أسئلة مفتوحة</h3>' + ''.join(check(f'value="{i}"', t, True) for i, t in ENDS) + '</div><div data-own hidden><h3>مهاراتك</h3></div>'


NEEDS = (box('الفريق', pick('mode', 'الفريق', TEAMS))
         + box('المهارات', '<p class="hint">أزل ما لا يناسب عمل الفريق، وأضف مهاراتك.</p><div data-asks>' + skill_boxes() + '</div><p class="err" id="e-asks" role="alert" hidden>اختر مهارة واحدة على الأقل.</p>',
               '<div><label class="fld"><span>أضف مهارة</span><input type="text" data-x="add" maxlength="80" autocomplete="off"></label><button type="button" class="txt-btn" data-add>أضف إلى النموذج</button></div>',
               '<div>' + check('data-x="name"', 'خانة لاسم الموظف') + '<p class="hint">اطلب الاسم إذا كنت ستبني خطة لكل موظف.</p></div>', CREDIT, '<p class="hint">تُحفظ قائمة المهارات على جهازك فقط.</p>')
         + OWNER.replace('تُحفظ بيانات الجهة والدورة على جهازك فقط.', 'تُحفظ بيانات الجهة على جهازك فقط.'))
FILES = ('<a class="btn btn-tonal" data-word="assets/files/training-needs-*.docx" href="assets/files/training-needs-any.docx" download>نزّل نموذج Word</a>'
         '<a class="btn btn-tonal" href="assets/files/training-needs-results.xlsx" download>نزّل ملف Excel للنتائج</a>')
GAPS = [('الرد على الاعتراضات', 4.6, 2.4), ('متابعة العملاء', 4.4, 3.1), ('عرض المنتج', 4.5, 3.8), ('استخدام نظام العملاء', 3.2, 2.9)]
GAP = ('<div class="panel gap" data-gap><div class="gap-in">' + ''.join(
    f'<fieldset data-skill><legend>{t}</legend>' + rng('الأهمية', 1, 5, a, .1).replace('<output>', f'<output>{a}') + rng('المستوى', 1, 5, b, .1).replace('<output>', f'<output>{b}') + '</fieldset>' for t, a, b in GAPS)
    + '</div><div class="gap-out"><h3>ابدأ بأكبر فجوة</h3><ol class="avg" aria-live="polite">' + ''.join(f'<li><span>{t}</span><b>{a - b:.1f}</b><i style="--v:{(a - b) / 4:.3f}"></i></li>' for t, a, b in GAPS) + '</ol></div></div>')
DONE = '<div class="panel"><ul class="avg" aria-label="مثال لإكمال التدريب حسب الفريق">' + ''.join(f'<li><span>{t}</span><b dir="ltr">{v}%</b><i style="--v:{v / 100}"></i></li>' for t, v in [('المبيعات', 92), ('خدمة العملاء', 78), ('المشرفون', 64)]) + '</ul></div>'
LIST = ('<div class="cmp-wrap"><table class="cmp asks"><caption class="sr-only">المهارات الجاهزة لكل فريق</caption><colgroup><col class="c0"><col></colgroup><thead><tr><th scope="col">الفريق</th><th scope="col">المهارات</th></tr></thead><tbody>'
        + ''.join(f'<tr><th scope="row">{t}</th><td data-l="المهارات">{"، ".join(SKILLS[m])}.</td></tr>' for m, t in TEAMS) + '</tbody></table></div>')
SOURCE = ('<details class="srcs"><summary>المصدر وتاريخ المراجعة</summary><p>فكرة قياس الفجوة، وأن التدريب ليس الحل دائمًا، من <a href="https://www.opm.gov/policy-data-oversight/training-and-development/planning-evaluating/tabs/training-needs-assessment/" rel="noopener nofollow">دليل الاحتياجات التدريبية في مكتب إدارة الموظفين الأمريكي (OPM)</a>. راجعناه يوم 29 ديسمبر 2026.</p></details>')
add('training-needs-assessment', 'الاحتياجات التدريبية', 'نموذج تحديد الاحتياجات التدريبية للموظفين Word وExcel | زامن',
    'نموذج احتياجات تدريبية يقيس أهمية كل مهارة ومستوى الموظف فيها. عدّل المهارات واطبع النموذج، ثم رتّب الأولويات في ملف Excel مجاني.',
    hero(h1('نموذج الاحتياجات التدريبية المجاني', 'على ماذا تدرّب فريقك أولًا؟'), 'اسأل الموظفين عن أهمية كل مهارة ومستواهم فيها، وابدأ بأكبر فجوة.',
         editor('needs', NEEDS, 'معاينة نموذج الاحتياجات التدريبية', tall=True, files=FILES, below='<p class="hint">ضع متوسط الإجابات في ملف Excel، ويرتّب المهارات حسب الفجوة.</p><p class="warn" data-note="over" role="status" hidden>النموذج أطول من صفحة واحدة. احذف مهارة أو أكثر.</p>')
         + data([[f'{m}{k}', s] for m, _ in TEAMS for k, s in enumerate(SKILLS[m])], ENDS), tool=True)
    + sec('كيف تحدد الاحتياجات التدريبية؟', 'قارن أهمية كل مهارة بمستوى الفريق فيها. الفرق بينهما هو الفجوة، وابدأ بأكبرها. مهارة أهميتها 4.6 ومستواها 2.4 فجوتها 2.2.', GAP)
    + sec('مهارات جاهزة لأربعة فرق.', 'ابدأ بالقائمة الأقرب لعمل الفريق، ثم عدّلها.', LIST, band=True)
    + sec('قبل أن تحجز الدورة.', '', bento(
        bn('اسأل المدير أيضًا', 'قد يقيّم الموظف مستواه أعلى أو أقل من الواقع.', 'bn-big'),
        bn('هل التدريب هو الحل؟', 'قد يكون السبب أداة ناقصة أو إجراءً غير واضح.', 'bn-big is-inverted'),
        bn('راجع الأدلة', 'قارن الإجابات بالشكاوى والأخطاء المتكررة وتقارير الأداء.', 'bn-big'),
        bn('ابدأ بمهارة أو اثنتين', 'ثم أعد القياس بعد التدريب.', 'bn-big')) + SOURCE)
    + rows(row2('عرفت الأولويات. ماذا بعد؟', 'أنشئ في زامن مسارًا لكل فريق، واختبارًا يقيس الفهم، وتابع من أكمل التدريب من لوحة واحدة.', DONE, more=link('شاهد زامن للشركات', 'use-companies.html')), band=True),
    ('أسئلة عن الاحتياجات.', [('من يملأ النموذج؟', 'الموظف عن نفسه، ومديره عنه في نسخة ثانية. الفرق بين الإجابتين يستحق محادثة.'),
                              ('متى نقيس الاحتياجات؟', f'قبل وضع خطة التدريب السنوية، وعند تغيير الأنظمة أو المهام. واقرأ <a href="{NEED}">طرق تحديد الاحتياجات التدريبية في المؤسسات</a>.'),
                              ('كم مهارة نضع؟', 'ما يتسع في صفحة واحدة. يبدأ النموذج بثماني مهارات.'),
                              ('هل تُحفظ إجابات الموظفين؟', 'لا تصل الإجابات إلى الأداة. تُكتب على الورق أو في ملفك.')]),
    final('حوّل الأولويات إلى تدريب.', END))
