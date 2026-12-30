"""The three pages for individuals: trainers, creators, consultants. Read by pages_compare.py, which adds the tools, the plan and the questions.

Each page opens with its own scene: the way from a link to the first lesson, a post that becomes a sale, a consultant's day.
Pictures named v3-* are the real platform with sample data, taken on 2026-12-30.
"""
from kit import *  # noqa: F401,F403

NOTE = 'لقطة من زامن ببيانات توضيحية.'


def shot(name, w, h, alt, note=NOTE, phone=None):
    """phone: size of name-phone.webp, a close crop that stays readable on a small screen."""
    img = f'<img src="assets/img/{name}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}">'
    if phone:
        img = f'<picture><source media="(max-width: 560px)" srcset="assets/img/{name}-phone.webp" width="{phone[0]}" height="{phone[1]}">{img}</picture>'
    return f'<figure class="shot-panel">{img}<figcaption>{note}</figcaption></figure>'



def close(name, w, h, alt):
    """The close crop at every width, for lists whose full picture would be too small to read beside text."""
    return shot(name + '-phone', w, h, alt)


# ---------------------------------------------------------------- trainers: from the link to the first lesson
def screen(name, alt):
    return f'<img src="assets/img/v3-path-{name}.webp" width="480" height="772" decoding="async" alt="{alt}">'


BIO = ('<div class="bio"><img class="avatar" src="assets/img/avatar-m.svg" width="72" height="72" alt=""><b>فهد الحربي</b><span>مدرّب تسويق رقمي</span>'
       '<p>أساعدك على إطلاق حملتك الأولى.</p><span class="bio-link" dir="ltr">example.sa</span><i></i><i></i><i></i><i></i><i></i><i></i></div>')
WALK = ('<ol class="walk" tabindex="0" aria-label="رحلة المتدرب من الرابط إلى أول درس">' + ''.join(f'<li><div class="walk-s">{s}</div><b>{t}</b><p>{p}</p></li>' for s, t, p in [
    (BIO, 'رابطك', 'يفتحه المتابع من حسابك.'),
    (screen('course', 'صفحة دورة أساسيات التسويق الرقمي على الجوال: صورة الدورة ووصفها ومحاورها'), 'صفحة دورتك', 'يعرف ما سيتعلّمه.'),
    (screen('pay', 'صفحة إتمام الطلب: المجموع 299 ريالًا، والدفع بمدى أو البطاقة أو التحويل البنكي'), 'الدفع', 'بالوسيلة التي تناسبه.'),
    (screen('lesson', 'أول درس في الدورة على الجوال بعنوان: حدّد عميلك المثالي'), 'أول درس', 'يُفتح له بعد الدفع.')]) + '</ol>')
GUARD = ('<div class="guard" role="img" aria-label="مثال لفيديو درس يتحرك فوقه اسم الطالب ورقمه"><span class="guard-play"></span><span class="guard-id">ريم عبدالله · 1042</span><span class="guard-id b">ريم عبدالله · 1042</span><span class="guard-bar"><i></i></span></div>')
TEACH = ('<div class="halves"><div class="is-you"><h3>أنت</h3>' + ticks(['تشرح ما تتقنه', 'تجيب عن أسئلة متدربيك', 'تراجع واجباتهم وتكتب ملاحظتك']) + '</div>'
         '<div class="is-us is-inverted"><h3>زامن</h3>' + ticks(['موقعك ونطاقك والاستضافة', 'الدفع والفواتير والكوبونات', 'حسابات المتدربين ودخولهم', 'الشهادات والتذكيرات', 'التحديث والحماية ومتابعة الأعطال']) + '</div></div>')

TRAINERS = (
    hero('دورتك جاهزة. وهذا مكان بيعها.', 'ضع رابطًا واحدًا في حسابك. يفتح المتابع صفحة دورتك، ويدفع، ويبدأ التعلّم.', WALK),
    sec('أنت تُعلّم. ونحن نتولى التقنية.', '', TEACH, band=True)
    + rows(
        row2('فيديوهاتك تحمل اسم من يشاهدها.', 'يتحرك اسم الطالب ورقمه فوق الفيديو أثناء المشاهدة. ومعه أدوات تصعّب التحميل والنسخ وتصوير الشاشة.', GUARD, ['جلسة واحدة لكل حساب', 'دون رسوم إضافية']),
        row2('متدربك يعرف كيف يتحسّن.', 'يسلّم واجبه من الجوال، فتقيّمه بمعايير تحددها وتكتب له ملاحظة. وتصله الدرجة والملاحظة في الدرس نفسه.',
             '<figure class="shot-panel is-tall"><img src="assets/img/v2-st-feedback-746.webp" srcset="assets/img/v2-st-feedback-480.webp 480w, assets/img/v2-st-feedback-746.webp 746w" sizes="(min-width: 860px) 400px, 80vw" width="746" height="1240" loading="lazy" decoding="async" alt="واجب متدرب بعد تقييمه: مكتمل، ودرجة 5 من 5 لوضوح الفكرة، وملاحظة من المدرّب"><figcaption>' + NOTE + '</figcaption></figure>', flip=True),
        row2('ماذا بِعت؟ ومن اشترى؟', 'كل عملية باسم المشتري والمنتج والمبلغ. وفوقها رصيدك: المعلّق، والقابل للإيداع، وما وصل إلى حسابك البنكي.',
             shot('v3-sales', 1000, 866, 'صفحة المبيعات في زامن: عدد العمليات والأرصدة، ثم قائمة المشترين ومنتجاتهم ومبالغهم', phone=(505, 866)))))

# ---------------------------------------------------------------- creators: a post becomes a sale
POST = ('<div class="sale"><div class="sale-post"><p><img class="avatar" src="assets/img/avatar-f.svg" width="40" height="40" alt=""><b>سارة محمد</b></p><p>جمعت لكم قالبي الشهري. <span class="sale-cta">الرابط في حسابي</span></p><div class="sale-pic"><span>خطة محتوى لشهر كامل في صفحة واحدة</span></div></div>'
        '<div class="sale-page"><small dir="ltr">example.sa/plan</small><b>قالب خطة المحتوى</b><p>30 فكرة موزّعة على أسابيع الشهر، جاهزة للتعديل.</p><p class="sale-price"><b>45 ر.س</b><span class="paybtn">اشترِ الآن</span></p></div>'
        '<div class="sale-paid"><span class="okline">تم الدفع</span><span>وصل القالب إلى المشتري</span></div></div>')
STAIRS = ('<ol class="stairs">' + ''.join(f'<li style="--s:{k}"{" class=is-inverted" if k == 4 else ""}><span class="big">{p}</span><small>{u}</small><h3>{t}</h3><p>{x}</p></li>' for k, (p, u, t, x) in enumerate([
    ('45', 'ريالًا', 'كتاب أو قالب', 'بداية سهلة لمن يعرفك لأول مرة.'),
    ('299', 'ريالًا', 'دورة قصيرة', 'لمن جرّب منتجك وأراد أن يتعلّم.'),
    ('59', 'ريالًا كل شهر', 'اشتراك شهري', 'محتوى جديد، ودخل يتجدد.'),
    ('معًا', 'داخل منصتك', 'مجتمع', 'نقاش يبقى لك، لا لشبكة أخرى.')], 1)) + '</ol><p class="fineprint" style="margin-block-start:18px">الأسعار مثال. أنت تحدد أسعارك.</p>').replace('class=is-inverted', 'class="is-inverted"')

CREATORS = (
    hero('جمهورك على المنصات. ومتجرك باسمك.', 'تنشر في حسابك كما اعتدت. ويشتري المتابع من صفحة تحمل اسمك، ويصله المنتج بعد الدفع.', POST, split=True),
    sec('منتج صغير، ثم ما بعده.', 'لا تحتاج إلى دورة كاملة لتبدأ. ابدأ بما عندك، وأضف الخطوة التالية حين يطلبها جمهورك.', STAIRS, band=True)
    + rows(
        row2('لكل منتج رابط دفع.', 'انسخ الرابط وضعه في منشورك أو رسالتك. واجمع أكثر من منتج في باقة بسعر واحد.',
             shot('v3-products', 1000, 688, 'قائمة منتجات في زامن: دورة ودليل وجلسة وباقة، وبجانب كل منها زر نسخ رابط الدفع', phone=(818, 540)), ['الشراء كزائر دون إنشاء حساب أولًا'], more=link('شاهد الباقات', 'digital-products.html#bundles')),
        row2('أي منصة جاءت بالمبيعات؟', 'خصّص كوبونًا لكل قناة، وتابع عدد مرات استخدامه. واربط بكسل الإعلانات لتقيس نتيجة حملاتك.',
             shot('v3-coupons', 1000, 538, 'كوبونات خصم في زامن: INSTA20 وTIKTOK15 وPODCAST10، وعدد استخدامات كل منها', phone=(510, 538)), flip=True, more=logos('meta', 'tiktok', 'snapchat', 'googleanalytics')),
        row2('مجتمعك في مكانه.', 'يسأل الأعضاء ويشاركون نتائجهم داخل منصتك. تتابع الردود والإعجابات والمشاهدات، دون خوارزمية تقرر من يرى ماذا.',
             shot('v3-community', 693, 934, 'مجتمع المسوّقين على زامن: ثلاثة مواضيع وعدد الإعجابات والردود والمشاهدات لكل موضوع', phone=(450, 430)), more=link('شاهد المجتمعات', 'communities.html')).replace('shot-panel', 'shot-panel is-tall')))

# ---------------------------------------------------------------- consultants: one day
DAY = ('<div class="dayline" role="img" aria-label="مثال ليوم مستشار: ثلاث جلسات محجوزة ومدفوعة، ووقتان متاحان للحجز"><p class="day-h"><b>الأحد</b><span>3 جلسات مدفوعة</span></p><ol>'
       + ''.join(f'<li class="{c}" style="--a:{a};--b:{b}"><time>{h}</time><div><b>{t}</b>{f"<span>{s}</span>" if s else ""}</div></li>' for h, a, b, t, s, c in [
           ('9:00', 1, 3, 'ريم عبدالله', 'استشارة أولى · 300 ر.س', 'on'), ('10:15', 3, 4, 'متاح للحجز', '', 'free'), ('11:30', 4, 6, 'خالد إبراهيم', 'جلسة متابعة · ضمن اشتراكه', 'on sub'),
           ('1:00', 6, 7, 'متاح للحجز', '', 'free'), ('2:15', 7, 9, 'نورة سالم', 'مراجعة خطة · 300 ر.س', 'on')]) + '</ol></div>')
AFTER = ('<div class="duo after"><article class="panel mini"><h3>اشتراك متابعة</h3><p>للعميل الذي يحتاجك كل شهر. يتجدد الاشتراك تلقائيًا، ولا تطلب الدفع من جديد.</p><p class="big">4</p><p class="muted">جلسات متابعة في الشهر، مثلًا</p></article>'
         '<article class="panel mini is-inverted"><h3>باقة بسعر واحد</h3><p>للعميل الذي يريد أن يعمل وحده بين الجلسات.</p><ul class="sum"><li>جلسة استشارية</li><li>دليل عملي</li><li>دورة مسجّلة</li></ul>' + cta(btn('شاهد الباقات', 'digital-products.html#bundles', 'tonal'), center=False) + '</article></div>')

CONSULTANTS = (
    hero('استشارتك تبدأ قبل الموعد.', 'يختار العميل الوقت، ويدفع، ويصله رابط اللقاء. وتدخل أنت جاهزًا.', DAY, split=True),
    rows(
        row2('يرى المتاح، ويختار.', 'لا رسائل للبحث عن وقت مناسب. تظهر للعميل أوقاتك المفتوحة بتوقيت منطقته، ولا يتأكد الموعد إلا بعد الدفع.',
             shot('v3-slots', 721, 647, 'اختيار موعد في زامن: المنطقة الزمنية، ثم ستة أوقات متاحة يوم الخميس')),
        row2('أسبوعك كما تريده.', 'حدّد ساعات كل يوم مرة واحدة، وأغلق ما لا يناسبك. وتستطيع فتح أكثر من فترة في اليوم نفسه.',
             shot('v3-availability', 746, 900, 'ضبط الساعات الأسبوعية للاستشارات: فترتان يوم الأحد، والجمعة والسبت غير متاحين', phone=(346, 900)).replace('shot-panel', 'shot-panel is-tall'), flip=True), band=True)
    + sec('بعد الجلسة.', 'أصعب عميل هو الأول. وهاتان طريقتان ليبقى معك.', AFTER)
    + rows(row2('مواعيده أمامه.', 'يجد العميل جلساته القادمة وتفاصيلها في حسابه، فلا يسألك عن الموعد أو الرابط.',
                shot('v3-bookings', 746, 645, 'حساب العميل: ثلاث جلسات قادمة مع التاريخ والوقت والمدة', phone=(496, 645))), band=True))

PEOPLE = {'use-trainers': TRAINERS, 'use-creators': CREATORS, 'use-consultants': CONSULTANTS}
