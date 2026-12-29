# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 733773 全卷 seq/stem摘要/ans ===')
    for r in c.execute("select seq,qtype,substr(stem,1,90),answer,pickable,length(stem) from questions where resource_id=733773 order by seq").fetchall():
        print(' s%-3d %-6s pk%d len%-4d %-60s | ans=%s'%(r[0],r[1],r[4],r[5],(r[2] or '').replace('\n','⏎')[:60],(r[3] or '')[:24]))
    print()
    print('=== 734535 seq 95-108 ===')
    for r in c.execute("select seq,qtype,substr(stem,1,80),answer,pickable,length(analysis) from questions where resource_id=734535 and seq between 95 and 108 order by seq").fetchall():
        print(' s%-3d %-6s pk%d len(anl)%-5d %s | ans=%s'%(r[0],r[1],r[4],r[5] or 0,(r[2] or '').replace('\n','⏎')[:70],(r[3] or '')[:20]))
