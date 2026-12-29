import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')=''")
print('空科目 pending:', len(rows))
SUB = [('语文',['语文']),('英语',['英语']),('数学',['数学']),('物理',['物理']),('化学',['化学']),
       ('生物',['生物']),('历史',['历史']),('地理',['地理']),('道法',['道法','道德与法治','政治']),('科学',['科学'])]
from collections import Counter
by_path = Counter(); no_path = []
for r in rows:
    p = r['path'] or ''
    hit = None
    for sj, keys in SUB:
        if any(k in p for k in keys): hit = sj; break
    if hit: by_path[hit]+=1
    else: no_path.append(r)
print('路径可判科目:', sum(by_path.values()), dict(by_path))
print('路径判不出:', len(no_path))
from collections import Counter as C2
print('  按扩展:', dict(C2((r['ext'] or '').lower() for r in no_path)))
print('  样本路径:')
pc = C2(os.path.dirname(r['path'] or '')[:70] for r in no_path)
for k,v in pc.most_common(15): print('   %3d %s' % (v,k))
