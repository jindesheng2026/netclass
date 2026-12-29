import csv,collections
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\FFFD_新fitz复检_20261205.csv',encoding='utf-8-sig')))[1:]
g=collections.Counter()
for r in rows:
    g[r[3]]+=int(r[1]) if r[1] else 0
print('按判定汇总库内FFFD字符：')
for k,v in g.most_common(): print('  %s: %d 字符' % (k,v))
ok=[r for r in rows if r[3]=='可重抽修']
ok.sort(key=lambda x:-int(x[1]))
print('--- 可重抽修 top8')
for r in ok[:8]: print('  卷%s %d字符'%(r[0],int(r[1])))
