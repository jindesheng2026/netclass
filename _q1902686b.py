# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select seq,qtype,has_answer,pickable,length(stem),substr(stem,1,60),substr(answer,1,30) from questions where resource_id=734805 order by seq").fetchall()
    for r in rows: print(r[0],'|',r[1],'|h',r[2],'p',r[3],'len',r[4],'|',(r[5] or '').replace('\n','⏎'),'|A:',(r[6] or '').replace('\n','⏎'))
