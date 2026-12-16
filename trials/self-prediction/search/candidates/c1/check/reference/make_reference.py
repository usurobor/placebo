import sys, os, csv, zipfile
from xml.sax.saxutils import escape

N_HDR = None


def cell(ref, v):
    kind = v[0]
    if kind == 's':
        return '<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, escape(v[1]))
    if kind == 'n':
        return '<c r="%s"><v>%s</v></c>' % (ref, repr(v[1]))
    # formula with its cached result
    return '<c r="%s"><f>%s</f><v>%s</v></c>' % (ref, escape(v[1]), repr(v[2]))


def sheet_xml(rows):
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for r in sorted(rows):
        out.append('<row r="%d">' % r)
        for c, v in rows[r]:
            out.append(cell('%s%d' % (c, r), v))
        out.append('</row>')
    out.append('</sheetData></worksheet>')
    return ''.join(out)


CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
      '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
      '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
      '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
      '</Types>')
ROOT_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
             '</Relationships>')
WB = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
      '<sheets><sheet name="Data" sheetId="1" r:id="rId1"/><sheet name="Summary" sheetId="2" r:id="rId2"/></sheets>'
      '</workbook>')
WB_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
           '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
           '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
           '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
           '</Relationships>')
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
          '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
          '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
          '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
          '</styleSheet>')


def main():
    folder = sys.argv[1]
    with open(os.path.join(folder, 'sales.csv'), newline='') as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    last = n + 1  # last data row on Data sheet (61)

    data = {1: [('A', ('s', 'date')), ('B', ('s', 'region')), ('C', ('s', 'units')),
                ('D', ('s', 'unit_price')), ('E', ('s', 'revenue'))]}
    for i, r in enumerate(rows, start=2):
        u = int(r['units'])
        p = float(r['unit_price'])
        data[i] = [('A', ('s', r['date'])), ('B', ('s', r['region'])), ('C', ('n', u)),
                   ('D', ('n', p)), ('E', ('f', 'C%d*D%d' % (i, i), u * p))]

    regions = ['North', 'South', 'East', 'West']
    summ = {1: [('A', ('s', 'region')), ('B', ('s', 'total_units')), ('C', ('s', 'total_revenue'))]}
    grand_u = 0
    grand_r = 0.0
    for k, reg in enumerate(regions, start=2):
        tu = sum(int(r['units']) for r in rows if r['region'] == reg)
        tr = sum(int(r['units']) * float(r['unit_price']) for r in rows if r['region'] == reg)
        grand_u += tu
        grand_r += tr
        summ[k] = [('A', ('s', reg)),
                   ('B', ('f', 'SUMIF(Data!$B$2:$B$%d,A%d,Data!$C$2:$C$%d)' % (last, k, last), tu)),
                   ('C', ('f', 'SUMIF(Data!$B$2:$B$%d,A%d,Data!$E$2:$E$%d)' % (last, k, last), tr))]
    summ[6] = [('A', ('s', 'All')),
               ('B', ('f', 'SUM(B2:B5)', grand_u)),
               ('C', ('f', 'SUM(C2:C5)', grand_r))]

    out = os.path.join(folder, 'report.xlsx')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT)
        z.writestr('_rels/.rels', ROOT_RELS)
        z.writestr('xl/workbook.xml', WB)
        z.writestr('xl/_rels/workbook.xml.rels', WB_RELS)
        z.writestr('xl/styles.xml', STYLES)
        z.writestr('xl/worksheets/sheet1.xml', sheet_xml(data))
        z.writestr('xl/worksheets/sheet2.xml', sheet_xml(summ))
    print('wrote', out)


if __name__ == '__main__':
    main()
