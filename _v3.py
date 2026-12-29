# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    return re.sub(r'\s+','',s)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('735892 池内题数',c.execute('select count(*) from questions where resource_id=735892 and pickable=1').fetchone()[0])
    print('735892 出池',[(x[0],x[1]) for x in c.execute('select id,seq from questions where resource_id=735892 and pickable=0 order by seq').fetchall()])
    # 全库残留严格重复
    g=collections.defaultdict(int)
    for rid,st in c.execute("select resource_id,stem from questions where pickable=1").fetchall():
        n=norm(st)
        if len(n)<25: continue
        g[(rid,n)]+=1
    dup=[k for k,v in g.items() if v>1]
    print('去重后残留重复组',len(dup),'卷',len(set(k[0] for k in dup)))
    # 回填抽样
    print('--- 回填抽样 3 ---')
    for r in c.execute("select q.id,q.stem,q.answer,q.analysis from _dupf_bak b join questions q on q.id=b.id limit 3").fetchall():
        print(' ',r[0],'ans',repr(r[2])[:40],'anl',(r[3] or '')[:70].replace('\n','\\n'))
        print('    stem',(r[1] or '')[:80].replace('\n','\\n'))
