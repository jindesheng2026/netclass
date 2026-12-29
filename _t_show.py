import csv, re
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\公式碎片化出池_保守档_20261212.csv', encoding='utf-8-sig')))
rows.sort(key=lambda r: -int(r['nimg']))
for r in rows[:6] + rows[600:604] + rows[-6:-2]:
    s = re.sub(u'【IMG:[^】]+】', '<图>', r['stem'])
    s = ' '.join(s.split())
    print('#%s 卷%s s%s 图%s 汉字%s 余%s' % (r['qid'], r['rid'], r['seq'], r['nimg'], r['han'], r['rest']))
    print('   ', s[:150])
