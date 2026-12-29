# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,stem,options,answer from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%')
        and (options like '%x²＝%' or options like '%x²=%')""").fetchall()
    print('共',len(rows))
    for i,r in enumerate(rows):
        print('%d. %d'%(i+1,r[0]))
        print('   Q:',(r[1] or '')[:90].replace('\n','/'))
        print('   O:',(r[2] or '')[:200])
