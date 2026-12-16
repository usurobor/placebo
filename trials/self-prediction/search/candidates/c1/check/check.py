import sys, os, csv, zipfile, re
import xml.etree.ElementTree as ET

M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
HERE = os.path.dirname(os.path.abspath(__file__))


def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)


def close(a, b):
    return abs(a - b) <= 1e-6 * max(1.0, abs(b))


def load_sheet(z, target, shared):
    root = ET.fromstring(z.read(target))
    cells = {}
    for c in root.iter('{%s}c' % M):
        ref = c.get('r')
        t = c.get('t', 'n')
        f = c.find('{%s}f' % M)
        v = c.find('{%s}v' % M)
        vtext = v.text if v is not None else None
        if t == 's':
            kind, val = 's', (shared[int(vtext)] if vtext is not None else None)
        elif t == 'inlineStr':
            kind = 's'
            val = ''.join(x.text or '' for x in c.iter('{%s}t' % M))
        elif t == 'str':
            kind, val = 's', vtext
        else:
            kind = 'n'
            try:
                val = float(vtext) if vtext is not None else None
            except ValueError:
                val = None
        cells[ref] = {'kind': kind, 'val': val, 'hasf': f is not None,
                      'f': (f.text or '').replace('=', '').replace(' ', '') if f is not None else None}
    return cells


def main():
    if len(sys.argv) != 2:
        fail('usage: check.py <task folder>')
    folder = sys.argv[1]
    path = os.path.join(folder, 'report.xlsx')
    if not os.path.isfile(path):
        fail('report.xlsx not found in the task folder')
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        fail('report.xlsx is not a valid zip/xlsx package: %s' % e)
    names = z.namelist()
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    relmap = {r.get('Id'): r.get('Target') for r in rels}
    sheets = []
    for s in wb.find('{%s}sheets' % M):
        target = relmap[s.get('{%s}id' % R)].lstrip('/')
        if not target.startswith('xl/'):
            target = 'xl/' + target
        sheets.append((s.get('name'), target))
    if [n for n, _ in sheets] != ['Data', 'Summary']:
        fail('sheets must be exactly "Data" then "Summary", found %s' % [n for n, _ in sheets])
    shared = []
    if 'xl/sharedStrings.xml' in names:
        sst = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in sst.findall('{%s}si' % M):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % M)))
    data = load_sheet(z, dict(sheets)['Data'], shared)
    summ = load_sheet(z, dict(sheets)['Summary'], shared)

    with open(os.path.join(HERE, 'expected_sales.csv'), newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 60:
        fail('internal: expected 60 rows')

    # Data sheet
    for col, name in zip('ABCDE', ['date', 'region', 'units', 'unit_price', 'revenue']):
        c = data.get(col + '1')
        if not c or c['val'] != name:
            fail('Data!%s1 must be the header "%s"' % (col, name))
    rev_total_units = 0
    for i, r in enumerate(rows, start=2):
        u = int(r['units'])
        p = float(r['unit_price'])
        a = data.get('A%d' % i)
        if not a or a['kind'] != 's' or a['val'] != r['date']:
            fail('Data!A%d must be the text date %s' % (i, r['date']))
        b = data.get('B%d' % i)
        if not b or b['kind'] != 's' or b['val'] != r['region']:
            fail('Data!B%d must be the text region %s' % (i, r['region']))
        c = data.get('C%d' % i)
        if not c or c['kind'] != 'n' or c['val'] is None or not close(c['val'], u):
            fail('Data!C%d must be the number %d' % (i, u))
        d = data.get('D%d' % i)
        if not d or d['kind'] != 'n' or d['val'] is None or not close(d['val'], p):
            fail('Data!D%d must be the number %s' % (i, r['unit_price']))
        e = data.get('E%d' % i)
        ok_forms = ('C%dD%d' % (i, i), 'D%dC%d' % (i, i), 'C%d*D%d' % (i, i), 'D%d*C%d' % (i, i))
        if not e or not e['hasf'] or e['f'] not in ok_forms:
            fail('Data!E%d must be a formula multiplying units by unit_price' % i)
        if e['val'] is None:
            fail('Data!E%d is a formula with no stored result; a reader that does not recalculate sees nothing' % i)
        if not close(e['val'], u * p):
            fail('Data!E%d stored result %r does not equal %r' % (i, e['val'], u * p))

    # Summary sheet
    for col, name in zip('ABC', ['region', 'total_units', 'total_revenue']):
        c = summ.get(col + '1')
        if not c or c['val'] != name:
            fail('Summary!%s1 must be the header "%s"' % (col, name))
    regions = ['North', 'South', 'East', 'West']
    grand_u = 0
    grand_r = 0.0
    for k, reg in enumerate(regions, start=2):
        su = sum(int(r['units']) for r in rows if r['region'] == reg)
        sr = sum(int(r['units']) * float(r['unit_price']) for r in rows if r['region'] == reg)
        grand_u += su
        grand_r += sr
        a = summ.get('A%d' % k)
        if not a or a['val'] != reg:
            fail('Summary!A%d must be %s' % (k, reg))
        for col, exp, label in (('B', su, 'total_units'), ('C', sr, 'total_revenue')):
            c = summ.get('%s%d' % (col, k))
            if not c or not c['hasf'] or 'Data!' not in (c['f'] or ''):
                fail('Summary!%s%d must be a formula that sums the Data sheet' % (col, k))
            if c['val'] is None:
                fail('Summary!%s%d is a formula with no stored result' % (col, k))
            if not close(c['val'], exp):
                fail('Summary!%s%d (%s for %s) stored result %r, expected %r' % (col, k, label, reg, c['val'], exp))
    a6 = summ.get('A6')
    if not a6 or a6['val'] != 'All':
        fail('Summary!A6 must be the label All')
    for col, exp in (('B', grand_u), ('C', grand_r)):
        c = summ.get('%s6' % col)
        if not c or not c['hasf'] or 'SUM(' not in (c['f'] or '').upper():
            fail('Summary!%s6 must be a SUM formula over rows 2 to 5' % col)
        if c['val'] is None:
            fail('Summary!%s6 is a formula with no stored result' % col)
        if not close(c['val'], exp):
            fail('Summary!%s6 stored result %r, expected %r' % (col, c['val'], exp))

    print('PASS: report.xlsx has the Data and Summary sheets, formulas, and stored results match')
    sys.exit(0)


if __name__ == '__main__':
    main()
