import csv,re,random
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\指数未上标_20261205.csv",encoding='utf-8-sig')))
print(len(rows))
random.seed(7)
for r in random.sample(rows,14):
    print("#%s 卷%s [%s]"%(r['题id'],r['卷id'],r['题型']))
    print("  T:",r['题干'][:120].replace(chr(10),' '))
    if r['选项'] and r['选项']!='[]': print("  O:",r['选项'][:100])
