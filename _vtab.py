# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1777822,1778954,1262099):
        r=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        print('='*90); print('#%s'%qid)
        # 只看竖线附近
        for seg in re.split(r'(?<=\S)\s{2,}', out)[:60]:
            if '|' in seg:
                print('  >>', seg[:300])
        print('  [有无 <table>:', '<table' in out, ']')
print()
print('=== 全库竖线表格规模 ===')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    q=c.execute("""select count(*) from questions where pickable=1 and (
                     stem like '%| % |%' or stem like '%|%|%' )""").fetchone()[0]
    print('池内 stem 含至少两个竖线的题:', q)
    q2=c.execute("""select count(*) from questions where pickable=1 and analysis like '%|%|%'""").fetchone()[0]
    print('池内 analysis 含至少两个竖线的题:', q2)
