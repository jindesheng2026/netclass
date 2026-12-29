# -*- coding: utf-8 -*-
"""导出 B06 在池回源清单（按 rid 分组，附源卷路径）。dry-run 不改库。"""
import csv, os, sqlite3, collections, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); DB=os.path.join(ROOT,'data','app.db')
TODAY='20261216'
rows=list(csv.DictReader(open(os.path.join(EXP,f'_r105_B06全库分级_{TODAY}.csv'),encoding='utf-8-sig')))
B=[r for r in rows if r['在池']=='是' and r['分级']=='B回源']
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
ridmap={str(r['id']):(r['path'],r['name']) for r in con.execute("SELECT id,path,name FROM resources")}
con.close()
def typ(r):
    t=[]
    if r['FFFD数']!='0': t.append('FFFD真缺字')
    if r['括号拼件']!='0': t.append('括号拼件')
    if r['乱码数']!='0': t.append('符号错位')
    return '+'.join(t)
B.sort(key=lambda r:(r['年级'],r['学科'],r['资源id'],r['seq'] or 0))
fp=os.path.join(EXP,f'_r105_B06在池回源清单_{TODAY}.csv')
byrid=collections.defaultdict(list)
for r in B: byrid[r['资源id']].append(r)
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['年级','学科','资源id','源卷路径','源卷名','卷内题数','题目id','seq','题型','分型','图数','题干长','答案','题干摘要'])
    for rid,rs in sorted(byrid.items(),key=lambda kv:-len(kv[1])):
        path,name=ridmap.get(rid,('',''))
        for r in rs:
            w.writerow([r['年级'],r['学科'],rid,path,name,len(rs),r['题目id'],r['seq'],r['题型'],
                        typ(r),r['图数'],r['题干长'],r['答案'],r['题干摘要']])
print('->',fp,' 题',len(B),' 卷',len(byrid))
for rid,rs in sorted(byrid.items(),key=lambda kv:-len(kv[1]))[:12]:
    path,name=ridmap.get(rid,('',''))
    print(f'  rid{rid} {len(rs):3d}题 {name[:30]}')
