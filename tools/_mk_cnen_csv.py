import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size,subject from resources where parse_status='pending' and subject in ('语文','英语') order by subject,name")
out = r'E:\jin\netclass\data\待解析_语文英语_文档.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id','name','path','ext','size','subject'])
    for r in rows:
        w.writerow([r['id'], r['name'], r['path'], r['ext'], r['size'], r['subject']])
from collections import Counter
c = Counter((r['subject'], (r['ext'] or '').lower()) for r in rows)
print('写入', len(rows), '卷 ->', out)
for k, v in c.most_common(): print('  %-4s %-6s %d' % (k[0], k[1], v))
