import csv, re
p=r'E:\jin\netclass\data\export\题干污染清洗_明细_20261205.csv'
rows=list(csv.reader(open(p,encoding='utf-8-sig')))[1:]
Q=re.compile(r'[？?]|（\s*）|\(\s*\)|_{3,}|…{2,}|求|计算|化简|解方程|证明|判断|则|下列|选择|填空')
bad=[r for r in rows if not Q.search(r[6])]
print('截断后不像题目的', len(bad), '/', len(rows))
for r in bad[:8]: print(r[0], '|', r[6][:60].replace('\n',' '))
tgt=[r for r in rows if re.match(r'^\s*(能用|了解|理解|掌握|经历|体会|探索|知道)', r[6])]
print('以课标动词开头的', len(tgt))
