# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
TARGETS=['fig_orphan','stem_long','formula_lost_hint','missing_script','analysis_mixed','formula_lost','stem_tail_open','shared_fig']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    tot=0
    for f in TARGETS:
        n=c.execute("select count(*) from quality_flags where flag=? and active=1",[f]).fetchone()[0]
        npk=c.execute("select count(*) from quality_flags qf join questions q on q.id=qf.qid where qf.flag=? and qf.active=1 and q.pickable=1",[f]).fetchone()[0]
        print('%-20s flag=%s 池内=%s'%(f,n,npk)); tot+=npk
    print('合计在池',tot)
    ids=set()
    for f in TARGETS:
        for r in c.execute("select qf.qid from quality_flags qf join questions q on q.id=qf.qid where qf.flag=? and qf.active=1 and q.pickable=1",[f]).fetchall(): ids.add(r[0])
    print('去重 qid',len(ids))
