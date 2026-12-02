"""Builds sample-template.docx: a neutral example Word template for Report Maker.

It shows the placeholder syntax (+++ ... +++) understood by docx-templates and is written
from scratch (no third-party or course material). Run:  python tools/build_sample_template.py
It also regenerates word-templates.js, which embeds the template so it works without uploading.
"""
import base64
import pathlib
import zipfile
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = (f'xmlns:w="{W}" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')

PAGE_W, MARGIN = 11906, 1134            # A4, 2 cm margins -> 9638 twips of text width
LABEL_W, VALUE_W = 2700, 6938           # finding table columns (sum = text width)
ACCENT, LABEL_FILL, HEAD_FILL = '1D7A4C', 'EEF2EE', '1F2937'


def run(text, bold=False, color=None, size=None, mono=False):
    props = ''.join([
        '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>' if mono else '',
        '<w:b/>' if bold else '',
        f'<w:color w:val="{color}"/>' if color else '',
        f'<w:sz w:val="{size}"/>' if size else '',
    ])
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(*runs, style=None, after=None, keep=False):
    ppr = ''.join([
        f'<w:pStyle w:val="{style}"/>' if style else '',
        '<w:keepNext/>' if keep else '',
        f'<w:spacing w:after="{after}"/>' if after is not None else '',
    ])
    return f'<w:p><w:pPr>{ppr}</w:pPr>{"".join(runs) or ""}</w:p>'


def cell(content, width, fill=None):
    shade = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ''
    return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shade}</w:tcPr>'
            f'{content}</w:tc>')


def table(widths, rows):
    borders = ''.join(f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="BFC5BF"/>'
                      for b in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:tblBorders>{borders}</w:tblBorders>'
            f'<w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:left w:w="108" w:type="dxa"/>'
            f'<w:bottom w:w="80" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{"".join(rows)}</w:tbl>')


def row(*cells):
    return f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr>'


def kv(label, *value_paras):
    return row(cell(para(run(label, bold=True), after=0), LABEL_W, LABEL_FILL),
               cell(''.join(value_paras) or para(after=0), VALUE_W))


def p(text, **kw):
    return para(run(text, mono=kw.pop('mono', False)), after=0, **kw)


SUMMARY_W = [1500, 4938, 1800, 1400]
summary = table(SUMMARY_W, [
    row(*(cell(para(run(h, bold=True, color='FFFFFF'), after=0), w, HEAD_FILL)
          for h, w in zip(('Bug ID', 'Vulnerability', 'Severity', 'CVSS'), SUMMARY_W))),
    # a FOR / END-FOR in rows of their own repeats the rows between them (one row per finding)
    row(cell(p('+++FOR f IN findings+++'), SUMMARY_W[0]), *(cell(p(''), w) for w in SUMMARY_W[1:])),
    row(cell(p('+++INS $f.bugId+++'), SUMMARY_W[0]), cell(p('+++INS $f.name+++'), SUMMARY_W[1]),
        cell(p('+++INS $f.severity+++'), SUMMARY_W[2]), cell(p('+++INS $f.score+++'), SUMMARY_W[3])),
    row(cell(p('+++END-FOR f+++'), SUMMARY_W[0]), *(cell(p(''), w) for w in SUMMARY_W[1:])),
])

finding = table([LABEL_W, VALUE_W], [
    kv('Severity', p('+++INS $f.severity+++ (CVSS +++INS $f.cvssVersion+++ score +++INS $f.score+++)')),
    kv('CVSS vector', p('+++INS $f.vector+++', mono=True)),
    kv('Affected target', p('+++INS $f.target+++', mono=True)),
    kv('OWASP Top 10', p('+++INS $f.owasp+++')),
    kv('Description', p('+++INS $f.desc+++')),
    kv('Impact', p('+++INS $f.impact+++')),
    # each PoC step, then the screenshots placed under that step (they shrink to fit this cell)
    kv('Proof of concept', p('+++FOR s IN $f.steps+++'), p('+++INS $s.text+++', mono=True),
       p('+++FOR img IN $s.images+++'), p('+++IMAGE poc($img)+++'), p('+++END-FOR img+++'), p('+++END-FOR s+++')),
    kv('Recommendation', p('+++INS $f.rec+++')),
    kv('References', p('+++INS $f.refs+++')),
])

body = ''.join([
    para(run('+++INS title+++'), style='Title'),
    para(run('+++INS client+++', size=28, color='404040')),
    para(run('Prepared by: ', bold=True), run('+++INS tester+++'), after=0),
    para(run('Date: ', bold=True), run('+++INS date+++')),
    para(run('Summary of findings'), style='Heading1'),
    summary,
    para(run('Findings'), style='Heading1'),
    p('+++FOR f IN findings+++'),
    para(run('+++INS $f.bugId+++ — +++INS $f.name+++'), style='Heading2', keep=True),
    finding,
    para(),
    p('+++END-FOR f+++'),
    f'<w:sectPr><w:pgSz w:w="{PAGE_W}" w:h="16838"/>'
    f'<w:pgMar w:top="{MARGIN}" w:right="{MARGIN}" w:bottom="{MARGIN}" w:left="{MARGIN}" w:header="709" w:footer="709" w:gutter="0"/></w:sectPr>',
])
document = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>{body}</w:body></w:document>'

styles = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{W}">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="2400" w:after="120"/><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="6" w:color="{ACCENT}"/></w:pBdr></w:pPr>
<w:rPr><w:b/><w:sz w:val="52"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:pPr><w:keepNext/><w:pageBreakBefore/><w:spacing w:before="240" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:color w:val="{ACCENT}"/><w:sz w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:pPr><w:keepNext/><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="26"/></w:rPr></w:style>
</w:styles>'''

content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Default Extension="jpg" ContentType="image/jpeg"/>
<Default Extension="jpeg" ContentType="image/jpeg"/>
<Default Extension="gif" ContentType="image/gif"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

out = ROOT / 'sample-template.docx'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/document.xml', document)
    z.writestr('word/_rels/document.xml.rels', doc_rels)
    z.writestr('word/styles.xml', styles)

b64 = base64.b64encode(out.read_bytes()).decode()
(ROOT / 'word-templates.js').write_text(
    '// Built-in Word report templates (base64 .docx). Generated by tools/build_sample_template.py.\n'
    '// Open sample-template.docx in Word to see the +++ placeholder syntax for making your own.\n'
    '// Private templates (company, course) go in word-templates.local.js, which git ignores.\n'
    f'const WORD_TEMPLATES = [\n  {{name: "Sample (table per finding)", b64: "{b64}"}},\n];\n', encoding='utf8')
print(f'wrote {out.name} ({out.stat().st_size} bytes) and word-templates.js')
