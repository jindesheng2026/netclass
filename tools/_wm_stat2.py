import csv, collections
p = r'E:\jin\netclass\data\export\题干水印图_20261208_144610.csv'
rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
print('候选', len(rows))
c = collections.Counter()
for r in rows:
    h = int(r['高'])
    c['h<=40' if h <= 40 else 'h<=60' if h <= 60 else 'h<=70' if h <= 70 else 'h>70'] += 1
print(c)
wm = [r for r in rows if r['判定'] == '水印']
print('判水印', len(wm))
for r in wm:
    print('  %s %sx%s %r' % (r['图'], r['宽'], r['高'], r['OCR文本'][:60]))
