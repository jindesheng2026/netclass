import csv
p=r'data\export\公式空位_待出池清单_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('行',len(rows),'列',list(rows[0].keys()))
print(rows[0])
