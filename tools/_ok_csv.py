import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_语文英语_文档批.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
data=db.qall("select id,name,path,subject,question_count qn,answer_count an,parse_status from resources where id in (%s)"%ph, ids)
ok=[r for r in data if r['parse_status']=='parsed' and (r['an'] or 0)>=3]
ok.sort(key=lambda r:(-(r['an'] or 0)/max(r['qn'] or 1,1), r['name'] or ''))
os.makedirs('data/export', exist_ok=True)
with open('data/export/语文英语_待解析批_合格卷清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','科目','卷名','题数','答案数','答案率','路径'])
    for r in ok:
        w.writerow([r['id'],r['subject'],r['name'],r['qn'],r['an'],'%.0f%%'%((r['an'] or 0)/max(r['qn'] or 1,1)*100),r['path']])
print('合格卷清单', len(ok), '行')
import statistics
rates=[(r['an'] or 0)/max(r['qn'] or 1,1) for r in ok]
print('合格卷答案率中位数 %.1f%%' % (statistics.median(rates)*100))
print('源路径分布:')
from collections import Counter
c=Counter()
for r in ok:
    parts=(r['path'] or '').split('\\')
    c['\\'.join(parts[3:5]) if len(parts)>5 else (r['path'] or '')[:40]] += 1
for k,v in c.most_common(6): print('  %3d %s' % (v,k))
