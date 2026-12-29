import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = list(csv.DictReader(open(r'data/待解析_语文英语_文档批.csv', encoding='utf-8-sig')))
ids = [int(r['id']) for r in rows]
sj = {int(r['id']): r.get('subject','') for r in rows}
q = 'select id,subject,name,question_count qn,answer_count an,parse_status from resources where id in (%s)' % ','.join('?'*len(ids))
data = db.qall(q, ids)
from collections import defaultdict
agg = defaultdict(lambda: [0,0,0,0])  # 卷, 题, 答, 有答案卷
for r in data:
    a = agg[r['subject']]
    a[0]+=1; a[1]+=r['qn'] or 0; a[2]+=r['an'] or 0
    if (r['an'] or 0) >= 3: a[3]+=1
print('%-4s %4s %6s %6s %7s %8s' % ('科目','卷','题','答','答案率','有答案卷'))
tv=tt=ta=0
for k,v in agg.items():
    rate = v[2]/v[1]*100 if v[1] else 0
    print('%-4s %4d %6d %6d %6.1f%% %5d' % (k, v[0], v[1], v[2], rate, v[3]))
    tt+=v[1]; ta+=v[2]
print('合计 题 %d 答 %d 答案率 %.1f%%' % (tt, ta, ta/tt*100 if tt else 0))
# 状态分布
from collections import Counter
print(dict(Counter(r['parse_status'] for r in data)))
