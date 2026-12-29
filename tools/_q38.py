import csv, os
p=r'E:\jin\netclass\data\export\题库质检_全量缺陷清单_20261205.csv'
rows=list(csv.reader(open(p, encoding='utf-8-sig')))
print('清单行数', len(rows)-1, '大小 %.1f MB' % (os.path.getsize(p)/1048576))
