import csv, re
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\待解析_语文英语_严格.csv', encoding='utf-8-sig')))
keep=[r for r in rows if not re.search(r'训练|复习|专项|专题|精选|汇编', r['name'])]
out = r'E:\jin\netclass\data\待解析_语文英语_文档批.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in keep: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
print('最终待解析', len(keep))
from collections import Counter
print(dict(Counter(r['subject'] for r in keep)), dict(Counter((r['ext'] or '').lower() for r in keep)))
