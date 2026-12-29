# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for rid in (732027,734382,734392):
        r=c.execute("select id,seq,substr(replace(stem,char(10),' '),1,120) from questions where resource_id=? and pickable=1 and (stem like '%鈭%' or stem like '%鈻%' or analysis like '%鈭%') order by seq limit 2",[rid]).fetchall()
        print('='*60,'rid',rid)
        for x in r: print(' ',x[0],x[1],repr(x[2]))
        # 该卷含 掳 或 伪 的池内题数
        k=c.execute("select count(*) from questions where resource_id=? and pickable=1 and (stem like '%掳%' or analysis like '%掳%' or stem like '%伪%' or analysis like '%伪%')",[rid]).fetchone()[0]
        print('  该卷含 掳/伪 池内题',k)
