import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for f in ('fig_orphan','stem_long','shared_fig','formula_lost_hint'):
        n=c.execute("select count(*) from quality_flags qf join questions q on q.id=qf.qid where qf.flag=? and qf.active=1 and q.pickable=1",[f]).fetchone()[0]
        print(f,'现在池内',n)
    print('全库 题',c.execute('select count(*) from questions').fetchone()[0],'池内',c.execute('select sum(pickable) from questions').fetchone()[0],'有答案',c.execute('select sum(has_answer) from questions').fetchone()[0])
