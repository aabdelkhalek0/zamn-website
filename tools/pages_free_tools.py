"""The free tools: the hub, course certificates, the evaluation form and the attendance sheet. The three tools used before a course are in pages_free_prep.py.
Plans and approved texts: design/free-tools-plan.md and design/free-tools-plan-2.md. site/assets/js/paper.js draws the papers, tools/office_files.py writes the Word and Excel files."""
import json

from kit import ARR, CHEV, bento, bn, final, hero, link, opts, rng, row2, rows, sec, seq, trio

PAGES = []
HUB = ('free-tools', 'أدوات مجانية')
POST = 'https://zamn.app/blog/'      # localise() leaves blog addresses alone

# The questions of the evaluation form. The page, the paper and the Word files all read them from here.
MODES = [('room', 'حضوري'), ('live', 'عن بُعد مباشر'), ('video', 'مسجّل')]
ASKS = [
    ('المحتوى', '', [('goals', 'كانت أهداف الدورة واضحة.'), ('fit', 'المحتوى مرتبط بعملي أو دراستي.'), ('drill', 'الأمثلة والتمارين ساعدتني على الفهم.')]),
    ('المدرّب', '', [('clear', 'شرح المدرّب بوضوح.'), ('reply', 'أجاب عن الأسئلة إجابات مفيدة.')]),
    ('التنظيم', 'room', [('hall', 'كانت القاعة مناسبة للتدريب.'), ('breaks', 'كان وقت الجلسات والاستراحات مناسبًا.')]),
    ('التنظيم', 'live', [('sound', 'كان الصوت والصورة واضحين.'), ('share', 'أتيحت لي المشاركة أثناء اللقاء.')]),
    ('التنظيم', 'video', [('quality', 'كانت جودة الفيديو والصوت جيدة.'), ('length', 'كان طول الدروس مناسبًا.')]),
    ('الأثر', '', [('apply', 'أستطيع تطبيق ما تعلمته.'), ('advise', 'أنصح غيري بهذه الدورة.')]),
]
OPEN = [('first', 'ما أول شيء ستطبّقه مما تعلمته؟'), ('change', 'ما الذي تقترح تغييره في الدورة؟')]
SCALE = ['أوافق بشدة', 'أوافق', 'محايد', 'لا أوافق', 'لا أوافق بشدة']


def statements(mode):
    return [q for _, m, qs in ASKS if m in ('', mode) for q in qs]


def data(rows_, open_=OPEN):
    return '<script type="application/json" id="paper-asks">' + json.dumps({'rows': rows_, 'open': open_}, ensure_ascii=False) + '</script>'


def add(slug, name, title, desc, body, faq, end, parent=HUB, js='paper'):
    PAGES.append(dict(slug=slug, name=name, title=title, desc=desc, body=body, faq=faq, final=end, parent=parent, css='paper', js=js))


def h1(small, text):
    return f'<span class="h1-name">{small}<span class="sr-only">:</span></span> {text}'


# ---------------------------------------------------------------- pieces of the editor
COLORS = [('#0068d6', 'أزرق'), ('#0b5d4b', 'أخضر'), ('#8a2742', 'عنابي'), ('#5b3a8c', 'بنفسجي'), ('#8a5a12', 'بني ذهبي'), ('#1f2937', 'رمادي داكن')]


def fld(label, attr, kind='text', more='', err='', key=''):
    e = f'<p class="err" id="e-{key}" role="alert" hidden>{err}</p>' if err else ''
    d = f' aria-describedby="e-{key}"' if err else ''
    return f'<div><label class="fld"><span>{label}</span><input type="{kind}" {attr}{d} {more}></label>{e}</div>'


def names(limit):
    return ('<div><label class="fld"><span>الصق الأسماء، كل اسم في سطر</span><textarea data-x="names" rows="6" autocomplete="off" spellcheck="false" aria-describedby="e-names" placeholder="سارة أحمد&#10;نورة السالم&#10;فهد الحربي"></textarea></label>'
            '<p class="err" id="e-names" role="alert" hidden>الصق اسمًا واحدًا على الأقل.</p>'
            f'<p class="warn" data-note="over" role="status" hidden>{limit}</p></div>')


def upload(key, label, off, err):
    return (f'<div><div class="up"><input type="file" id="f-{key}" data-file="{key}" accept="image/png,image/jpeg,image/webp" aria-describedby="e-{key}"><label for="f-{key}">{label}</label>'
            f'<button type="button" class="txt-btn" data-off="{key}" hidden>{off}</button></div><p class="err" id="e-{key}" role="alert" hidden>{err}</p></div>')


IMG = 'اختر صورة PNG أو JPG أو WebP بحجم أقل من 5 ميجابايت.'


def check(attr, text, on=False):
    return f'<label class="ck"><input type="checkbox" {attr}{" checked" if on else ""}><span>{text}</span></label>'


def pick(key, label, items):
    return opts(label, items).replace('<div class="opts"', f'<div class="opts" data-pick="{key}"', 1)


def box(title, *inner):
    return f'<section class="ed-box"><h2>{title}</h2>{"".join(inner)}</section>'


SWATCHES = ('<div><h3>اللون</h3><div class="cols">' + ''.join(f'<button type="button" data-colour value="{c}" aria-label="{n}" aria-pressed="{"true" if i == 0 else "false"}" style="--sw:{c}"></button>' for i, (c, n) in enumerate(COLORS))
            + '<label><input type="color" data-k="color" value="#0068d6">لون آخر</label></div></div>')
OWNER = box('بيانات الجهة', fld('اسم الجهة', 'data-k="org"', more='maxlength="80" autocomplete="organization" placeholder="أكاديمية المهارات"', err='اكتب اسم الجهة أولًا.', key='org'),
            upload('logo', 'أضف الشعار', 'احذف الشعار', IMG), SWATCHES,
            '<div><p class="hint">تُحفظ بيانات الجهة والدورة على جهازك فقط.</p><button type="button" class="txt-btn ed-wipe">احذف بياناتي من هذا الجهاز</button></div>')
COURSE = box('بيانات الدورة', fld('اسم الدورة', 'data-k="course"', more='maxlength="90" autocomplete="off" placeholder="أساسيات إدارة المشاريع"', err='اكتب اسم الدورة أولًا.', key='course'),
             fld('اسم المدرّب', 'data-k="trainer"', more='maxlength="60" autocomplete="off" placeholder="خالد العمري"'),
             '<div class="ed-two">' + fld('تاريخ البداية', 'data-k="start"', 'date') + fld('تاريخ النهاية', 'data-k="end"', 'date') + '</div>',
             fld('عدد الساعات', 'data-k="hours"', 'number', 'min="1" max="999" inputmode="numeric"'))


def editor(tool, form, label, tall=False, nav='', files='', hint='', below=''):
    files = f'<div class="ed-files">{files}</div>' if files else ''
    zoom = '<button type="button" class="btn btn-sm btn-tonal pv-open">كبّر المعاينة</button>'
    return (f'<div class="ed" data-paper="{tool}"><div class="ed-form">{form}</div><div class="ed-view">'
            f'<div class="pv-box"><span class="pv-tag">مثال</span><div class="pv{" is-tall" if tall else ""}" role="img" aria-label="{label}"></div></div>'
            f'<div class="pv-bar">{nav}{zoom}</div>'
            f'<div class="ed-do"><button type="button" class="btn btn-primary ed-print">اطبع أو احفظ PDF</button></div>{files}'
            f'<p class="hint">لحفظ الملف، اختر «حفظ بتنسيق PDF» من نافذة الطباعة.{hint}</p>{below}<p class="hint ed-say" role="status"></p>'
            '<noscript><p class="warn">تحتاج هذه الأداة إلى تفعيل JavaScript في المتصفح.</p></noscript></div>'
            f'<dialog class="pv-big" aria-label="{label}"><header><span>معاينة الورقة</span><button type="button" class="btn btn-sm btn-tonal pv-close">إغلاق</button></header><div class="pv-pages" tabindex="0" role="region" aria-label="الورقة مكبّرة"></div></dialog></div>')


LAND = ' وإن سألتك النافذة عن الاتجاه، فاختر الأفقي.'
END = '14 يومًا بكل الميزات.'

# ---------------------------------------------------------------- free-tools
WHEN = [('قبل الدورة', [('training-needs-assessment', 'الاحتياجات التدريبية', 'اعرف المهارة التي يبدأ بها فريقك.', 'جهّز النموذج'),
                        ('course-plan', 'مخطط الدورة', 'أهداف وجدول محسوب بالدقيقة.', 'اكتب الخطة'),
                        ('course-pricing-calculator', 'حاسبة التسعير', 'السعر، والمقعد الذي يبدأ عنده الربح.', 'احسب السعر')]),
        ('أثناء الدورة', [('attendance-sheet', 'كشف الحضور', 'جدول بعدد أيام دورتك وجلساتها.', 'جهّز الكشف'),
                          ('course-evaluation-form', 'نموذج تقييم الدورة', 'أسئلة جاهزة للتدريب الحضوري والمباشر والمسجّل.', 'اختر الأسئلة')]),
        ('بعد الدورة', [('course-certificate', 'شهادات الدورة', 'الصق قائمة الأسماء، وتخرج لكل متدرب شهادته.', 'صمّم الشهادات')])]
add('free-tools', 'أدوات مجانية', 'أدوات مجانية للمدربين ومراكز التدريب | زامن',
    'أدوات مجانية لدورتك التدريبية: خطة الدورة وتسعيرها، وكشف الحضور، ونموذج التقييم، والشهادات. استخدمها من المتصفح دون تسجيل.',
    hero(h1('أدوات مجانية من زامن', 'جهّز دورتك التدريبية، من الخطة إلى الشهادة.'), 'ست أدوات مجانية ودون تسجيل. اكتب اسم الدورة، وشاهده على أوراقها.',
         '<div class="hub" data-paper="hub"><label class="fld"><span>ما اسم دورتك؟</span><input type="text" data-k="course" maxlength="90" autocomplete="off" placeholder="أساسيات إدارة المشاريع"></label>'
         '<div class="hub-set" role="img" aria-label="مثال: اسم الدورة على شهادة ونموذج تقييم وكشف حضور"><div data-spot="cert"></div><div data-spot="form"></div><div data-spot="att"></div></div></div>' + data(statements('room')), tool=True)
    + sec('اختر ما تحتاجه الآن.', '', '<div class="when">' + ''.join(f'<section><h3>{w}</h3>' + ''.join(f'<a class="lk" href="{s}.html"><b>{t}</b><p>{p}</p><span class="btn btn-sm btn-tonal">{c} {ARR}</span></a>' for s, t, p, c in items) + '</section>' for w, items in WHEN) + '</div>')
    + rows(row2('وحين تتكرر الدورة كل شهر؟', 'في زامن تصدر الشهادة عند إكمال الدورة، ويُجمع الحضور في تقرير، ويصل الاستبيان إلى المتدرب داخل دورته.',
                bento(bn('شهادة', 'تصدر وحدها عند الإكمال.', 'full is-inverted'), bn('حضور', 'تقرير على مستوى الدورة.', 'full tinted'), bn('استبيان', 'داخل الدورة نفسها.', 'full')), more=link('شاهد كل ميزات زامن', 'features.html'))),
    ('أسئلة عن الأدوات.', [('هل الأدوات مجانية؟', 'نعم، الأدوات الست مجانية ولا تحتاج إلى حساب.'),
                           ('أين تُحفظ بيانات المتدربين؟', 'لا تُحفظ. تبقى الأسماء في الصفحة المفتوحة أمامك، وتختفي عند إغلاقها. وتبقى خطة الدورة على جهازك حتى تحذفها.'),
                           ('هل تعمل على الجوال؟', 'نعم. وللطباعة أو مراجعة قائمة طويلة، الكمبيوتر أسهل.')]),
    final('أوراق اليوم، ومنصة الغد.', END), parent=None)

# ---------------------------------------------------------------- course-certificate
LOOKS = [('formal', 'رسمي بإطار'), ('calm', 'هادئ'), ('side', 'شريط جانبي'), ('big', 'عنوان كبير')]
CERT = (OWNER + COURSE
        + box('الشهادة', '<h3>نوع الشهادة</h3>', pick('kind', 'نوع الشهادة', [('done', 'إتمام دورة'), ('here', 'حضور دورة'), ('thanks', 'شكر للمدرّب')]),
              '<h3>الشكل</h3><div class="looks" data-pick="look" role="group" aria-label="الشكل">' + ''.join(f'<button type="button" value="{v}" aria-pressed="{"true" if i == 0 else "false"}"><i class="l-{v}" aria-hidden="true"></i><span>{t}</span></button>' for i, (v, t) in enumerate(LOOKS)) + '</div>',
              '<div><label class="fld"><span>النص بعد الاسم</span><textarea data-x="text" rows="3" maxlength="260"></textarea></label><button type="button" class="txt-btn" data-reset hidden>أعد النص الأصلي</button></div>')
        + box('المتدربون', names('تستوعب الأداة 200 اسم في المرة. قسّم القائمة على دفعتين.'), '<p class="warn" data-note="twice" role="status" hidden>تكررت أسماء في القائمة.</p>')
        + box('التوقيع', '<div class="ed-two">' + fld('اسم الموقّع', 'data-x="signer"', more='maxlength="60" autocomplete="off"') + fld('صفته', 'data-x="role"', more='maxlength="60" autocomplete="off" placeholder="مدير التدريب"') + '</div>',
              upload('sign', 'أضف صورة التوقيع (اختياري)', 'احذف التوقيع', IMG), '<p class="hint">لا تُحفظ صورة التوقيع ولا أسماء المتدربين.</p>'))
NAV = (f'<div class="pv-nav"><button type="button" data-go="-1" aria-label="الشهادة السابقة">{CHEV}</button><span data-at aria-live="polite">1 من 3</span><button type="button" data-go="1" aria-label="الشهادة التالية">{CHEV}</button></div><span data-count></span>')
WARN = '<p class="hint">تصدر الشهادة باسم جهتك وعلى مسؤوليتها، ولا تعني اعتمادًا من زامن أو من أي جهة ترخيص.</p><p class="hint" data-note="long" role="status" hidden>الاسم طويل، وصُغّر الخط ليتسع له السطر.</p>'
DIFF = [('لمن؟', 'من أنهى متطلبات الدورة', 'من حضر الجلسات'), ('ما الذي يسبقها؟', 'اختبار أو مشروع أو نسبة إكمال تحددها', 'كشف الحضور'), ('تناسب', 'الدورات والبرامج', 'اللقاءات وورش العمل')]
QR = ('<div class="panel"><div class="plate vfy" role="img" aria-label="مثال لصفحة التحقق من شهادة"><svg viewBox="0 0 21 21" aria-hidden="true" fill="currentColor"><path d="M0 0h7v7H0zm1 1v5h5V1zm1 1h3v3H2zM14 0h7v7h-7zm1 1v5h5V1zm1 1h3v3h-3zM0 14h7v7H0zm1 1v5h5v-5zm1 1h3v3H2zM9 0h2v2H9zm3 1h1v3h-1zM9 4h2v3H9zm-9 5h3v2H0zm5 0h2v2H5zm4 0h3v3H9zm5 0h2v1h-2zm4 0h3v2h-3zm-4 3h3v2h-3zm5 0h2v3h-2zM9 14h2v3H9zm4 1h2v2h-2zm3 2h2v2h-2zm-7 2h3v2H9zm5 1h1v1h-1zm5-2h2v3h-2z"/></svg>'
      '<div><span class="okline">شهادة صحيحة</span><b>سارة أحمد</b><span>أساسيات إدارة المشاريع</span></div></div></div>')
add('course-certificate', 'شهادات الدورات', 'تصميم شهادة دورة تدريبية بأسماء المتدربين مجانًا | زامن',
    'صمّم شهادة إتمام أو حضور دورة تدريبية بشعارك وتوقيعك، والصق أسماء المتدربين لتخرج شهادة لكل اسم. اطبعها أو احفظها PDF مجانًا ودون تسجيل.',
    hero(h1('أداة شهادات الدورات المجانية', 'شهادة دورة تدريبية لكل متدرب، من قائمة واحدة.'), 'اختر الشكل، والصق الأسماء، ثم اطبع كل الشهادات مرة واحدة.',
         editor('cert', CERT, 'معاينة الشهادة', nav=NAV, hint=LAND, below=WARN), tool=True)
    + sec('ماذا تكتب في شهادة الدورة؟', 'اسم المتدرب كاملًا، واسم الدورة، ومدتها بالساعات، وتاريخها، والجهة المانحة، واسم الموقّع وصفته.',
          '<div class="cmp-wrap"><table class="cmp"><caption class="sr-only">الفرق بين شهادة الإتمام وشهادة الحضور</caption><colgroup><col class="c0"><col><col></colgroup><thead><tr><th scope="col">إتمام أم حضور؟</th><th scope="col">شهادة إتمام</th><th scope="col">شهادة حضور</th></tr></thead><tbody>'
          + ''.join(f'<tr><th scope="row">{q}</th><td data-l="شهادة إتمام">{a}</td><td data-l="شهادة حضور">{b}</td></tr>' for q, a, b in DIFF) + '</tbody></table></div>')
    + sec('أخطاء تعيد طباعة الشهادات.', '', bento(
        bn('الاسم كما كُتب في واتساب', 'اطلب الاسم كما يريده المتدرب في شهادته، وأرسل له القائمة ليراجعها.', 'bn-big'),
        bn('مدة بلا وحدة', 'اكتب «12 ساعة تدريبية»، لا «12».', 'bn-big'),
        bn('طباعة الكل قبل التجربة', 'اطبع ورقة واحدة، وراجع الهوامش والألوان.', 'bn-big'),
        bn('كلمة «معتمدة» دون اعتماد', 'لا تكتبها إلا مع اسم الجهة التي اعتمدت الدورة.', 'bn-big is-inverted'), band=True), band=True)
    + rows(row2('كيف يتأكد صاحب العمل من الشهادة؟', 'الشهادة المطبوعة لا تثبت نفسها. في زامن تحمل كل شهادة رمز QR ورابطًا خاصًا للتحقق، وتصدر تلقائيًا عند إكمال الدورة.', QR, more=link('شاهد كيف تعمل الدورات في زامن', 'online-training.html'))),
    ('أسئلة عن الشهادات.', [('هل أصدر شهادات لمجموعة كاملة مرة واحدة؟', 'نعم، حتى 200 اسم في المرة. الصق الأسماء من Excel أو من رسالة، كل اسم في سطر.'),
                            ('هل أحصل على ملف منفصل لكل متدرب؟', 'تخرج الشهادات في ملف PDF واحد، كل شهادة في صفحة. ولإرسال شهادة واحدة، اختر رقم صفحتها من نافذة الطباعة.'),
                            ('هل الشهادة معتمدة؟', f'الأداة تصمّم الشهادة ولا تعتمدها. الاعتماد يأتي من الجهة المختصة بمجال دورتك. واقرأ أيضًا <a href="{POST}%D8%B4%D9%87%D8%A7%D8%AF%D8%A9-%D8%A7%D9%84%D8%AF%D9%88%D8%B1%D8%A7%D8%AA-%D8%A7%D9%84%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9">أهمية شهادة الدورات التدريبية ومتطلباتها</a>.'),
                            ('هل فيها رمز QR للتحقق؟', 'لا، لأن التحقق يحتاج إلى سجل محفوظ لكل شهادة. تجده في شهادات منصة زامن.'),
                            ('ما مقاس الورقة؟', 'مقاس الشهادة A4 بالعرض.')]),
    final('دع الشهادة تصدر وحدها.', END))

# ---------------------------------------------------------------- course-evaluation-form
def group(title, mode, qs):
    m = f' data-mode="{mode}"' + ('' if mode == 'room' else ' hidden') if mode else ''
    return f'<div{m}><h3>{title}</h3>' + ''.join(check(f'value="{i}"', t, True) for i, t in qs) + '</div>'


EVAL = (box('طريقة التدريب', pick('mode', 'طريقة التدريب', MODES)) + OWNER + COURSE
        + box('الأسئلة', '<p class="hint">ألغِ تحديد السؤال لحذفه، أو اضغط عليه في الورقة.</p><div data-asks>' + ''.join(group(*g) for g in ASKS) + group('أسئلة مفتوحة', '', OPEN) + '<div data-own hidden><h3>أسئلتك</h3></div></div>',
              '<p class="err" id="e-asks" role="alert" hidden>اختر سؤالًا واحدًا على الأقل.</p>',
              '<div><label class="fld"><span>أضف سؤالك</span><input type="text" data-x="add" maxlength="120" autocomplete="off"></label><button type="button" class="txt-btn" data-add>أضف إلى النموذج</button></div>',
              '<div>' + check('data-x="name"', 'خانة لاسم المتدرب (اختياري)') + '<p class="hint">الإجابة دون اسم تشجّع على الصراحة.</p></div>', check('data-x="credit"', 'سطر «صُممت على zamn.app» أسفل الورقة', True)))
WORD = '<a class="btn btn-tonal" data-word="assets/files/course-evaluation-*.docx" href="assets/files/course-evaluation-room.docx" download>نزّل نموذج Word</a>'
TABLE = ('<div class="cmp-wrap"><table class="cmp asks"><caption class="sr-only">أسئلة نموذج التقييم حسب طريقة التدريب</caption><colgroup><col class="c0"><col></colgroup><thead><tr><th scope="col">القسم</th><th scope="col">العبارات</th></tr></thead><tbody>'
         + ''.join(f'<tr><th scope="row">{t}{f" ({dict(MODES)[m]})" if m else ""}</th><td data-l="العبارات">{" ".join(q for _, q in qs)}</td></tr>' for t, m, qs in ASKS + [('أسئلة مفتوحة', '', OPEN)]) + '</tbody></table></div>')
AVG = '<div class="panel"><ul class="avg" aria-label="مثال لمتوسط الإجابات">' + ''.join(f'<li><span>{t}</span><b>{v}</b><i style="--v:{v / 5}"></i></li>' for t, v in [('أهداف الدورة واضحة', 4.6), ('شرح المدرّب بوضوح', 4.4), ('الأمثلة والتمارين ساعدتني', 3.2)]) + '</ul></div>'
add('course-evaluation-form', 'نموذج تقييم الدورة', 'نموذج تقييم دورة تدريبية جاهز للطباعة وWord | زامن',
    'نموذج تقييم دورة تدريبية بشعار جهتك وأسئلة جاهزة للتدريب الحضوري والمباشر والمسجّل. عدّل الأسئلة، ثم اطبع النموذج أو نزّله بصيغة Word مجانًا.',
    hero(h1('نموذج تقييم الدورات المجاني', 'نموذج تقييم دورة تدريبية بأسئلة تناسب تدريبك.'), 'اختر طريقة التدريب، واحذف ما لا تحتاجه، ثم اطبع النموذج في ورقة واحدة.',
         editor('eval', EVAL, 'معاينة نموذج التقييم', tall=True, files=WORD, below='<p class="hint">ملف Word جاهز بالأسئلة الأساسية، تضيف إليه شعارك.</p><p class="warn" data-note="over" role="status" hidden>النموذج أطول من صفحة واحدة. احذف سؤالًا أو أكثر.</p>')
         + data([q for _, _, qs in ASKS for q in qs]), tool=True)
    + sec('كيف تقيّم دورة تدريبية؟', 'اسأل عن المحتوى والمدرّب والتنظيم وإمكانية التطبيق، واترك سؤالًا مفتوحًا للاقتراحات. وزّع النموذج قبل نهاية آخر جلسة.',
          seq([('اختر طريقة التدريب', 'أسئلة القاعة لا تناسب الدورة المسجّلة.'), ('احذف ما لا ستتصرف بناءً عليه', 'كل سؤال زائد يقلل من يكمل النموذج.'), ('وزّع واترك خمس دقائق', 'قبل أن يجمع المتدربون أغراضهم.')]))
    + sec('أسئلة تقييم الدورة التدريبية.', 'يبدأ النموذج بتسع عبارات وسؤالين مفتوحين. يختلف سؤالا التنظيم حسب طريقة التدريب.', TABLE, band=True)
    + sec('كيف تقرأ النتائج؟', '', trio([('حوّل الإجابة إلى درجة', '<p>«أوافق بشدة» 5 درجات، و«لا أوافق بشدة» درجة واحدة. ثم احسب متوسط كل عبارة وحدها.</p><p>عشر إجابات مجموعها 42 تعطي متوسطًا 4.2 من 5.</p>'),
                                         ('ابدأ بالأقل', '<p>خذ أقل عبارة متوسطًا، واقرأ معها الاقتراحات المكتوبة.</p>'),
                                         ('الرضا لا يثبت التعلّم', '<p>لقياس التعلّم استخدم اختبارًا قبل الدورة وآخر بعدها.</p>')]))
    + rows(row2('وبدل تفريغ الأوراق؟', 'أضف الاستبيان داخل الدورة في زامن، ويجيب عنه المتدرب من جواله. وبعد اللقاء المباشر يقيّم الحضور الجلسة نفسها.', AVG, more=link('شاهد الفصول الافتراضية', 'virtual-classroom.html')), band=True),
    ('أسئلة عن التقييم.', [('كم سؤالًا يكفي؟', 'ما يتسع في صفحة واحدة. يبدأ النموذج بتسع عبارات وسؤالين مفتوحين.'),
                           ('متى أوزّع نموذج التقييم؟', 'قبل نهاية آخر جلسة، والمتدربون ما زالوا في القاعة أو اللقاء.'),
                           ('هل أطلب اسم المتدرب؟', 'اجعله اختياريًا، إلا إذا كنت ستتواصل معه بشأن إجابته.'),
                           ('هل أعدّل ملف Word؟', 'نعم، كل الأسئلة نص عادي قابل للتعديل.'),
                           ('كيف أقيس جودة التدريب بعد ذلك؟', f'اقرأ <a href="{POST}%D9%83%D9%8A%D9%81%D9%8A%D8%A9-%D8%AA%D9%86%D8%B8%D9%8A%D9%85-%D8%AF%D9%88%D8%B1%D8%A9-%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9-%D9%86%D8%A7%D8%AC%D8%AD%D8%A9">دليل تقييم الدورة التدريبية وطرق قياس الجودة</a> في المدونة.')]),
    final('اسمع رأي المتدرب في مكان واحد.', END))

# ---------------------------------------------------------------- attendance-sheet
ATT = (box('الجدول', rng('عدد الأيام', 1, 10, 3, 1, 'data-x="days"').replace('<output>', '<output data-for="days">3'), rng('الجلسات في اليوم', 1, 3, 2, 1, 'data-x="per"').replace('<output>', '<output data-for="per">2'),
           '<h3>طريقة التسجيل</h3>', pick('mark', 'طريقة التسجيل', [('sign', 'توقيع المتدرب'), ('tick', 'علامة حضور')]),
           '<p class="warn" data-note="tight" role="status" hidden>يحتاج التوقيع إلى مساحة. اختر «علامة حضور» أو اطبع كل يوم في ورقة.</p>',
           '<div>' + check('data-x="split"', 'ورقة لكل يوم') + check('data-x="rate"', 'عمود لنسبة الحضور') + check('data-x="credit"', 'سطر «صُممت على zamn.app» أسفل الورقة', True) + '</div>')
       + OWNER + COURSE
       + box('المتدربون', names('يستوعب الكشف 200 اسم في المرة. قسّم القائمة على دفعتين.'), '<h3>أو اطبع صفوفًا فارغة</h3>', pick('blank', 'عدد الصفوف الفارغة', [(20, '20'), (30, '30'), (40, '40')]), '<p class="hint">لا تُحفظ أسماء المتدربين.</p>'))
FILES = '<a class="btn btn-tonal" href="assets/files/attendance-sheet.docx" download>نزّل كشف Word</a><a class="btn btn-tonal" href="assets/files/attendance-sheet.xlsx" download>نزّل كشف Excel</a>'
RATE = ('<div class="panel rate" data-rate style="--v:.8"><div>' + rng('كل الجلسات', 1, 30, 10).replace('<output>', '<output>10') + rng('الجلسات التي حضرها المتدرب', 0, 10, 8).replace('<output>', '<output>8')
        + '<p>حضر 8 جلسات من 10، فنسبة حضوره 80%. غيّر الرقمين لتحسب حالة أخرى.</p></div><p class="rate-ring" data-pct aria-live="polite" dir="ltr">80%</p></div>')
REP = '<div class="panel"><ul class="avg" aria-label="مثال لنسب الحضور">' + ''.join(f'<li><span>{t}</span><b dir="ltr">{v}%</b><i style="--v:{v / 100}"></i></li>' for t, v in [('سارة أحمد', 100), ('نورة السالم', 90), ('فهد الحربي', 60)]) + '</ul></div>'
add('attendance-sheet', 'كشف الحضور', 'كشف حضور متدربين لدورة تدريبية Word وExcel | زامن',
    'كشف حضور وغياب للدورات التدريبية بشعار جهتك. حدد عدد الأيام والجلسات، والصق أسماء المتدربين، ثم اطبع الكشف أو نزّله بصيغة Word أو Excel مجانًا.',
    hero(h1('كشف الحضور المجاني', 'كشف حضور المتدربين، بعدد أيام دورتك.'), 'حدد الأيام والجلسات، والصق الأسماء، ثم اطبع الكشف قبل أول جلسة.',
         editor('att', ATT, 'معاينة كشف الحضور', nav='<span data-count>20 صفًا فارغًا</span>', files=FILES, hint=LAND, below='<p class="hint">ملفا Word وExcel فارغان، ويحسب ملف Excel نسبة الحضور تلقائيًا.</p>'), tool=True)
    + sec('كيف تحسب نسبة الحضور؟', 'اقسم عدد الجلسات التي حضرها المتدرب على كل الجلسات، ثم اضرب في 100.', RATE)
    + sec('كشف يصلح للمراجعة بعد شهور.', '', bento(
        bn('سجّل كل جلسة وحدها', 'من حضر الصباح قد يغيب بعد الاستراحة.', 'bn-big'),
        bn('لا تترك خانة فارغة', 'اكتب «غ» للغائب، فلا تُملأ لاحقًا.', 'bn-big is-inverted'),
        bn('اكتب التأخر في الملاحظات', 'مع وقت الوصول.', 'bn-big'),
        bn('احتفظ بنسخة', 'صوّر الكشف في نهاية كل يوم.', 'bn-big'), band=True), band=True)
    + rows(row2('وفي اللقاءات عن بُعد؟', 'في فصول زامن الافتراضية يجمع تقرير الحضور حضور كل طالب على مستوى الدورة، دون ورقة تدور بين المتدربين.', REP, more=link('شاهد الفصول الافتراضية', 'virtual-classroom.html'))),
    ('أسئلة عن الحضور.', [('ما بيانات كشف الحضور؟', 'اسم الجهة والدورة والمدرّب، والتاريخ، وأسماء المتدربين، وخانة لكل جلسة، وتوقيع المشرف.'),
                          ('ما الحد الأدنى للحضور؟', f'تحدده جهتك أو جهة الاعتماد. أعلنه قبل الدورة، واكتبه في شروط التسجيل. وتجد في المدونة <a href="{POST}%D8%B4%D8%B1%D9%88%D8%B7-%D8%A5%D9%82%D8%A7%D9%85%D8%A9-%D8%AF%D9%88%D8%B1%D8%A9-%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%D9%8A%D8%A9">أبرز شروط إقامة دورة تدريبية ناجحة</a>.'),
                          ('كم متدربًا يتسع له الكشف؟', 'حتى 200 اسم، ويتكرر عنوان الجدول أعلى كل صفحة.'),
                          ('توقيع أم علامة؟', 'التوقيع أوضح في إثبات الحضور، والعلامة أسرع حين تكثر الجلسات.'),
                          ('هل تُحفظ الأسماء؟', 'لا. تختفي عند إغلاق الصفحة، فاطبع الكشف أو احفظه PDF أولًا.')]),
    final('ابدأ دورتك القادمة منظّمة.', END))
