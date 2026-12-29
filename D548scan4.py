# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,stem,analysis,answer FROM questions
    WHERE pickable=1""").fetchall()
multi=[]
for r in rows:
    n=(r['stem'] or '').count('【答案】')
    if n>=2: multi.append((r,n))
print('在池总题:',len(rows),' 题干≥2个【答案】:',len(multi))
print('题型:',Counter(r['qtype'] for r,_ in multi))
print('rid top:',Counter(r['resource_id'] for r,_ in multi).most_common(12))
lens=sorted(len(r['stem'] or '') for r,_ in multi)
print('题长 min/中位/max:',lens[0],lens[len(lens)//2],lens[-1])
print('题长>1500:',sum(1 for r,_ in multi if len(r['stem'] or '')>1500),' ≤1500:',sum(1 for r,_ in multi if len(r['stem'] or '')<=1500))
for r,n in multi[:15]:
    print('  #%d rid%s [%s] 答案标签%d 题长%d ans=%r'%(r['id'],r['resource_id'],r['qtype'],n,len(r['stem'] or ''),r['answer']))
db.close()
