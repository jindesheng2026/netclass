import csv, collections
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\_标坏_选项串行_留档.csv',encoding='utf-8-sig')))
print('留档条数',len(rows))
c=collections.Counter(r['原因'].split('(')[0] for r in rows)
for k,v in c.most_common(): print(' ',k,v)
print()
print('=== 单选项含多个小问 抽样 ===')
i=0
for r in rows:
    if r['原因'].startswith('单选项') :
        print(r['id'],'|',r['末项预览'][:90]); i+=1
        if i>=8: break
