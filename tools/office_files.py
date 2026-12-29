"""Empty Word and Excel papers for the free tools, written into site/assets/files/ by build_pages.py.
Plain zip files with a fixed date, so the same questions always give the same bytes. No library needed."""
import zipfile
from html import escape

import pages_free_prep as N
import pages_free_tools as T

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
TYPES = 'http://schemas.openxmlformats.org/package/2006/content-types'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
DOC = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
BLUE, GREY = '0068D6', '55555A'


def run(text, size=22, bold=False, color=''):
    return (f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>{"<w:b/><w:bCs/>" if bold else ""}{f"""<w:color w:val="{color}"/>""" if color else ""}<w:sz w:val="{size}"/><w:szCs w:val="{size}"/><w:rtl/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')


def par(runs='', before=0, after=60, center=False, line=''):
    b = f'<w:pBdr><w:bottom w:val="{line}" w:sz="6" w:space="1" w:color="8E8E93"/><w:between w:val="{line}" w:sz="6" w:space="1" w:color="8E8E93"/></w:pBdr>' if line else ''
    return f'<w:p><w:pPr>{b}<w:bidi/><w:spacing w:before="{before}" w:after="{after}"/>{"""<w:jc w:val="center"/>""" if center else ""}</w:pPr>{runs}</w:p>'


def table(widths, body, border='single', head=1, height=0):
    """body: rows of cells, each cell a paragraph"""
    sides = ''.join(f'<w:{s} w:val="{border}" w:sz="4" w:space="0" w:color="8E8E93"/>' for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    out = ''
    for i, cells in enumerate(body):
        pr = ('<w:cantSplit/>' + (f'<w:trHeight w:val="{height}" w:hRule="atLeast"/>' if height and i >= head else '') + ('<w:tblHeader/>' if i < head else ''))
        out += f'<w:tr><w:trPr>{pr}</w:trPr>' + ''.join(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{"""<w:shd w:val="clear" w:color="auto" w:fill="E8F2FC"/>""" if i < head else ""}<w:vAlign w:val="center"/></w:tcPr>{c}</w:tc>' for w, c in zip(widths, cells)) + '</w:tr>'
    return (f'<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:tblBorders>{sides}</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>'
            + ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths) + f'</w:tblGrid>{out}</w:tbl>')


def top(title, wide):
    pair = lambda a, b: [par(run(a + ': ', color=GREY), 60, 60), par(run(b + ': ', color=GREY), 60, 60)]
    return (par(run('[اسم الجهة]', 28, True), after=20) + par(run(title, 34, True, BLUE), after=160, line='single')
            + table([wide // 2] * 2, [pair('الدورة', 'المدرّب'), pair('التاريخ', 'عدد الساعات')], 'nil', head=0) + par(after=60))


def document(body, land=False):
    size = '<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>' if land else '<w:pgSz w:w="11906" w:h="16838"/>'
    return f'{XML}<w:document {W}><w:body>{body}<w:sectPr>{size}<w:pgMar w:top="800" w:right="1000" w:bottom="700" w:left="1000" w:header="400" w:footer="400" w:gutter="0"/><w:bidi/></w:sectPr></w:body></w:document>'


def pack(path, files):
    with zipfile.ZipFile(path, 'w') as z:
        for name, text in files.items():
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), text.encode('utf8'), zipfile.ZIP_DEFLATED)


def package(kind, main, parts):
    over = ''.join(f'<Override PartName="/{n}" ContentType="application/vnd.openxmlformats-officedocument.{t}+xml"/>' for n, t in kind)
    return {'[Content_Types].xml': f'{XML}<Types xmlns="{TYPES}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>{over}</Types>',
            '_rels/.rels': f'{XML}<Relationships xmlns="{REL}"><Relationship Id="rId1" Type="{DOC}/officeDocument" Target="{main}"/></Relationships>', **parts}


def docx(path, xml):
    pack(path, package([('word/document.xml', 'wordprocessingml.document.main')], 'word/document.xml', {'word/document.xml': xml}))


def evaluation(mode):
    small = lambda t: par(run(t, 16, True), 40, 40, center=True)
    rows = [[par(run('ما رأيك في العبارات التالية؟', bold=True), 60, 60)] + [small(s) for s in T.SCALE]]
    rows += [[par(run(q), 60, 60)] + [par(run('○', 28), 0, 0, center=True)] * 5 for _, q in T.statements(mode)]
    ends = ''.join(par(run(q, bold=True), 200, 60) + par(run(' ', 26), 60, 60, line='dotted') * 3 for _, q in T.OPEN)
    return document(top('نموذج تقييم دورة تدريبية', 9900) + table([4650] + [1050] * 5, rows, height=560) + ends)


def attendance(days=5, names=15):
    th = lambda t: par(run(t, 20, True), 60, 60, center=True)
    rows = [[th('م'), th('اسم المتدرب')] + [th(f'اليوم {i + 1}') for i in range(days)] + [th('نسبة الحضور')]]
    rows += [[par(run(str(i + 1), 20), 0, 0, center=True)] + [par(after=0)] * (days + 2) for i in range(names)]
    sign = table([5000, 5000, 4800], [[par(run(t + ': ' + '.' * 40), 160, 0) for t in ('اسم المشرف', 'التوقيع', 'ملاحظات')]], 'nil', head=0)
    return document(top('كشف حضور المتدربين', 14800) + table([600, 4000] + [1760] * days + [1400], rows, height=400) + par(after=0) + sign, land=True)


def plan(rows=9, days=2):
    th = lambda t: par(run(t, 20, True), 60, 60)
    goals = par(run('في نهاية الدورة يستطيع المتدرب أن:', bold=True), 100, 60) + ''.join(par(run(f'{i}. '), 60, 60) for i in (1, 2, 3))
    more = table([4950] * 2, [[par(run(t + ': ', color=GREY), 60, 60) for t in ('الفئة المستهدفة', 'متطلبات الحضور')]], 'nil', head=0)
    grid = ''.join(par(run(f'اليوم {d + 1}', 26, True), 240, 80) + table([1500, 5100, 1600, 1700], [[th(t) for t in ('الوقت', 'النشاط', 'النوع', 'المدة بالدقائق')]] + [[par(after=0)] * 4 for _ in range(rows)], height=440) for d in range(days))
    return document(top('خطة دورة تدريبية', 9900) + more + goals + grid)


def needs(team):
    small = lambda t: par(run(t, 18, True), 40, 40, center=True)
    pair = lambda a, b: [par(run(a + ': ', color=GREY), 60, 60), par(run(b + ': ', color=GREY), 60, 60)]
    first = par(run('[اسم الجهة]', 28, True), after=20) + par(run('نموذج الاحتياجات التدريبية', 34, True, BLUE), after=160, line='single') + table([4950] * 2, [pair('القسم', 'المسمى الوظيفي'), pair('الاسم (اختياري)', 'التاريخ')], 'nil', head=0) + par(after=60)
    five = par(run('1    2    3    4    5', 22), 0, 0, center=True)
    rows = [[par(run('المهارة', bold=True), 60, 60), small('أهميتها لعملي'), small('مستواي الحالي')]] + [[par(run(s), 60, 60), five, five] for s in N.SKILLS[team]]
    ends = ''.join(par(run(q, bold=True), 200, 60) + par(run(' ', 26), 60, 60, line='dotted') * 3 for _, q in N.ENDS)
    return document(first + table([4500, 2700, 2700], rows, height=520) + par(run('ضع دائرة حول رقم في كل خانة: 1 منخفض، و5 مرتفع.', 18, color=GREY), 80, 60) + ends)


def results(size=20):
    """Averages go in C and D. E is the gap, F its rank (ties keep the order of the list), and H to J repeat the skills from the largest gap down."""
    cell = lambda ref, t='', s=0: f'<c r="{ref}" s="{s}" t="inlineStr"><is><t>{escape(t)}</t></is></c>' if t else f'<c r="{ref}" s="{s}"/>'
    a, z = 5, 4 + size
    rows = [f'<row r="1" ht="28" customHeight="1">{cell("B1", "نتائج الاحتياجات التدريبية", 1)}</row>',
            f'<row r="2" ht="20" customHeight="1">{cell("B2", "اكتب متوسط الإجابات من 1 إلى 5 في عمودي الأهمية والمستوى. وعدّل المهارات كما تريد.", 7)}</row>',
            '<row r="4" ht="24" customHeight="1">' + ''.join(cell(f'{c}4', t, 2) for c, t in zip('ABCDEFHIJ', ('م', 'المهارة', 'متوسط الأهمية', 'متوسط المستوى', 'الفجوة', 'الأولوية', 'الأولوية', 'ابدأ بهذه المهارة', 'الفجوة'))) + '</row>']
    for k in range(size):
        r = a + k
        name = N.SKILLS['any'][k] if k < len(N.SKILLS['any']) else ''
        rows.append(f'<row r="{r}" ht="20" customHeight="1"><c r="A{r}" s="3"><v>{k + 1}</v></c>{cell(f"B{r}", name, 8)}<c r="C{r}" s="9"/><c r="D{r}" s="9"/>'
                    f'<c r="E{r}" s="9"><f>IF(OR(B{r}="",C{r}="",D{r}=""),"",C{r}-D{r})</f></c><c r="F{r}" s="3"><f>IF(E{r}="","",RANK(E{r},$E${a}:$E${z})+COUNTIF($E${a}:E{r},E{r})-1)</f></c>'
                    f'<c r="H{r}" s="3"><v>{k + 1}</v></c><c r="I{r}" s="8"><f>IFERROR(INDEX($B${a}:$B${z},MATCH(H{r},$F${a}:$F${z},0)),"")</f></c><c r="J{r}" s="9"><f>IFERROR(INDEX($E${a}:$E${z},MATCH(H{r},$F${a}:$F${z},0)),"")</f></c></row>')
    check = (f'<dataValidations count="1"><dataValidation type="decimal" allowBlank="1" showErrorMessage="1" errorTitle="المتوسط" error="اكتب رقمًا من 1 إلى 5." sqref="C{a}:D{z}"><formula1>1</formula1><formula2>5</formula2></dataValidation></dataValidations>')
    return workbook('نتائج الاحتياجات', rows, [5, 34, 15, 15, 11, 11, 4, 11, 34, 11], 'xSplit="2" ySplit="4" topLeftCell="C5"', '', check, 4)


def sheet(names=50, sessions=10):
    """ح is present, غ is absent. The rate divides by the number of sessions in one cell, as the page explains."""
    col = lambda i: chr(65 + i)
    cell = lambda ref, t='', s=0: f'<c r="{ref}" s="{s}" t="inlineStr"><is><t>{escape(t)}</t></is></c>' if t else f'<c r="{ref}" s="{s}"/>'
    first, last, end = 7, 6 + names, col(1 + sessions)
    rate = col(2 + sessions)
    rows = [f'<row r="1" ht="28" customHeight="1">{cell("B1", "كشف حضور المتدربين", 1)}</row>']
    rows += [f'<row r="{r}" ht="20" customHeight="1">{cell(f"B{r}", a, 5)}{"".join(cell(f"{c}{r}", "", 6) for c in "CDEFG")}{cell(f"H{r}", b, 5)}{n}</row>' for r, a, b, n in
             ((2, 'اسم الجهة', 'المدرّب', ''.join(cell(f'{c}2', '', 6) for c in 'JKL')), (3, 'اسم الدورة', 'عدد الجلسات', f'<c r="J3" s="6"><v>{sessions}</v></c>'))]
    rows.append(f'<row r="4" ht="20" customHeight="1">{cell("B4", "اكتب ح للحاضر، وغ للغائب. وعدّل عدد الجلسات في الخانة المجاورة لها.", 7)}</row>')
    rows.append(f'<row r="6" ht="24" customHeight="1">{cell("A6", "م", 2)}{cell("B6", "اسم المتدرب", 2)}' + ''.join(cell(f'{col(2 + i)}6', f'الجلسة {i + 1}', 2) for i in range(sessions)) + cell(f'{rate}6', 'نسبة الحضور', 2) + '</row>')
    for k in range(names):
        r = first + k
        rows.append(f'<row r="{r}" ht="20" customHeight="1"><c r="A{r}" s="3"><v>{k + 1}</v></c>{cell(f"B{r}", "", 8)}' + ''.join(cell(f'{col(2 + i)}{r}', '', 3) for i in range(sessions))
                    + f'<c r="{rate}{r}" s="4"><f>IF(OR(B{r}="",$J$3=0),"",COUNTIF(C{r}:{end}{r},"ح")/$J$3)</f></c></row>')
    merge = '<mergeCells count="5"><mergeCell ref="C2:G2"/><mergeCell ref="C3:G3"/><mergeCell ref="H2:I2"/><mergeCell ref="H3:I3"/><mergeCell ref="J2:L2"/></mergeCells>'
    check = (f'<dataValidations count="1"><dataValidation type="list" allowBlank="1" showErrorMessage="1" errorTitle="كشف الحضور" error="اكتب ح للحاضر، أو غ للغائب." sqref="C{first}:{end}{last}"><formula1>"ح,غ"</formula1></dataValidation></dataValidations>')
    return workbook('كشف الحضور', rows, [5, 30] + [10] * sessions + [14], 'xSplit="2" ySplit="6" topLeftCell="C7"', merge, check, 6)


def workbook(title, rows, widths, freeze, merge, check, head):
    """One right-to-left sheet. freeze: the pane that stays, head: the row repeated on every printed page. Cell styles are numbered in xfs."""
    ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    ws = (f'{XML}<worksheet xmlns="{ns}"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews><sheetView rightToLeft="1" showGridLines="0" workbookViewId="0"><pane {freeze} activePane="bottomRight" state="frozen"/></sheetView></sheetViews>'
          '<cols>' + ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1)) + f'</cols><sheetData>{"".join(rows)}</sheetData>'
          f'{merge}{check}'
          '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/></worksheet>')
    font = lambda size, more='': f'<font>{more}<sz val="{size}"/>{{}}<name val="Arial"/></font>'
    colour = lambda c: f'<color rgb="FF{c}"/>'
    fonts = [font(11).format(''), font(18, '<b/>').format(colour(BLUE)), font(11, '<b/>').format(''), font(11).format(colour(GREY))]
    side = ''.join(f'<{s} style="thin"><color rgb="FF8E8E93"/></{s}>' for s in ('left', 'right', 'top', 'bottom'))
    xf = lambda f=0, fill=0, b=0, num=0, h='center': f'<xf numFmtId="{num}" fontId="{f}" fillId="{fill}" borderId="{b}" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyNumberFormat="1" applyAlignment="1"><alignment horizontal="{h}" vertical="center" readingOrder="2"/></xf>'
    xfs = [xf(h='general'), xf(1, h='right'), xf(2, 2, 1), xf(0, 0, 1), xf(0, 0, 1, 9), xf(3, h='right'), xf(2, 0, 1, h='right'), xf(3, h='right'), xf(0, 0, 1, h='right'), xf(0, 0, 1, 2)]
    styles = (f'{XML}<styleSheet xmlns="{ns}"><fonts count="{len(fonts)}">{"".join(fonts)}</fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFE8F2FC"/></patternFill></fill></fills>'
              f'<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border>{side}<diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="{len(xfs)}">{"".join(xfs)}</cellXfs></styleSheet>')
    book = (f'{XML}<workbook xmlns="{ns}" xmlns:r="{DOC}"><sheets><sheet name="{title}" sheetId="1" r:id="rId1"/></sheets><definedNames><definedName name="_xlnm.Print_Titles" localSheetId="0">\'{title}\'!${head}:${head}</definedName></definedNames><calcPr fullCalcOnLoad="1"/></workbook>')
    rels = f'{XML}<Relationships xmlns="{REL}"><Relationship Id="rId1" Type="{DOC}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="{DOC}/styles" Target="styles.xml"/></Relationships>'
    return package([('xl/workbook.xml', 'spreadsheetml.sheet.main'), ('xl/worksheets/sheet1.xml', 'spreadsheetml.worksheet'), ('xl/styles.xml', 'spreadsheetml.styles')], 'xl/workbook.xml',
                   {'xl/workbook.xml': book, 'xl/_rels/workbook.xml.rels': rels, 'xl/worksheets/sheet1.xml': ws, 'xl/styles.xml': styles})


def write_all(site):
    out = site / 'assets' / 'files'
    out.mkdir(exist_ok=True)
    for mode, _ in T.MODES:
        docx(out / f'course-evaluation-{mode}.docx', evaluation(mode))
    docx(out / 'attendance-sheet.docx', attendance())
    pack(out / 'attendance-sheet.xlsx', sheet())
    docx(out / 'course-plan.docx', plan())
    for team, _ in N.TEAMS:
        docx(out / f'training-needs-{team}.docx', needs(team))
    pack(out / 'training-needs-results.xlsx', results())
