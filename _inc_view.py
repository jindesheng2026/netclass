import csv, random
p=r'E:\jin\netclass\data\export\题干页脚行清理_增量_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
random.seed(5)
for r in random.sample(rows,10):
    print('\nrid=%s seq=%s' % (r['rid'],r['seq']))
    print('  DEL:',' || '.join(r['被删行'].split('\n')[:2])[:90])
    print('  新:', r['新题干'].replace('\n',' / ')[:90])
