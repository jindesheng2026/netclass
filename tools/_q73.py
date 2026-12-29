import csv
p=r'E:\jin\netclass\data\export\初中数学知识点清单_人教版骨架_v1.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
low=[r for r in rows if int(r['命中题数(干跑)'])<200]
print('总数',len(rows),'低命中',len(low))
for r in low: print(r['序号'],r['知识点'],r['关键词'],r['命中题数(干跑)'])
print('--- 高命中 top12 ---')
for r in sorted(rows,key=lambda x:-int(x['命中题数(干跑)']))[:12]:
    print(r['知识点'],r['命中题数(干跑)'])
