import csv
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案等于题干_20261205.csv",encoding='utf-8-sig')))
phys=[r for r in rows if r['科目']=='物理']
print(len(phys))
for r in phys[:8]:
    print("#%s 卷%s [%s]"%(r['题id'],r['卷id'],r['题型']))
    print("  题:",r['题干'][:110].replace(chr(10),' '))
    print("  答:",r['答案'][:80].replace(chr(10),' '))
