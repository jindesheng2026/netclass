import csv
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\指数修复_20261205.csv",encoding='utf-8-sig')))
for tid in ('1221849','994368','1647002'):
    r=[x for x in rows if x['题id']==tid]
    if not r: print(tid,'不在清单'); continue
    r=r[0]
    print("#%s"%tid)
    print("  原:",repr(r['原题干'][:90]))
    print("  新:",repr(r['新题干'][:90]))
