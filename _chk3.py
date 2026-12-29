# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
tabs=['_foot_out_bak','_imgmiss_bak2','_fgap_out_bak','_flag_out_bak','_teach_out_bak','_teach2_out_bak','_imgsmall_out_bak','_sqrt_lost_out_bak','_q7_bak','_page_bak3','_mix2_bak2','_replay_out_bak']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    have=set(x[0] for x in c.execute("select name from sqlite_master where type='table'").fetchall())
    for t in tabs:
        if t not in have: print(t,'无此表'); continue
        n=c.execute('select count(*) from %s'%t).fetchone()[0]
        nq=c.execute("select count(*) from %s b join questions q on q.id=b.id where q.pickable=1"%t).fetchone()[0]
        print(t,'备份',n,'现库pickable=1',nq)
