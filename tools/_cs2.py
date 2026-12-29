import csv
p=r'E:\jin\netclass\data\export\题干污染清洗_明细_20261205.csv'
rows=list(csv.reader(open(p,encoding='utf-8-sig')))[1:]
ag=[r for r in rows if int(r[4])<50]
print('截断后不足50字的', len(ag), '/', len(rows))
for r in ag[:6]:
    print('---', r[0], '标记', r[2], '原长', r[3], '新长', r[4])
    print('  新:', r[6][:70].replace('\n',' '))
    print('  丢:', r[5][int(r[4]):int(r[4])+70].replace('\n',' '))
