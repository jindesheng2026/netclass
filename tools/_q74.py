import csv
p=r'E:\jin\netclass\data\export\初中数学知识点清单_人教版骨架_v1.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
top=sorted(rows,key=lambda x:-int(x['命中题数(干跑)']))[:8]
print('TOP', [(r['知识点'],r['命中题数(干跑)']) for r in top])
low=[(r['知识点'],r['命中题数(干跑)']) for r in rows if int(r['命中题数(干跑)'])<150]
print('低命中', len(low), low)
import statistics
ns=[int(r['命中题数(干跑)']) for r in rows]
print('中位', statistics.median(ns), '总命中(不去重)', sum(ns), '>0 个数', sum(1 for n in ns if n>0))
