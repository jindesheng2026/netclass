import csv,statistics
p=r'E:\jin\netclass\data\export\初中数学知识点清单_人教版骨架_v1.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
top=sorted(rows,key=lambda x:-int(x['命中题数(干跑)']))[:8]
print('TOP',[(r['知识点'],r['命中题数(干跑)']) for r in top])
ns=[int(r['命中题数(干跑)']) for r in rows]
print('中位',statistics.median(ns),'合计(不去重)',sum(ns),'低命中',[(r['知识点'],r['命中题数(干跑)']) for r in rows if int(r['命中题数(干跑)'])<150])
