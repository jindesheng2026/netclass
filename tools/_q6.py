import csv
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案等于题干_20261205.csv",encoding='utf-8-sig')))
print(len(rows))
for r in [x for x in rows if x['科目']=='物理'][:5]:
    print("#%s 卷%s [%s] 题:%r"%(r['题id'],r['卷id'],r['题型'],r['题干'][:90]))
    print("     答:%r"%(r['答案'][:70]))
print("含 1295954:", any(r['题id']=='1295954' for r in rows))
