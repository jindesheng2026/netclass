# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('--- rid740720 全题 ---')
    for r in c.execute("select seq,qtype,substr(stem,1,70),substr(answer,1,40),pickable from questions where resource_id=740720 order by seq").fetchall():
        print('seq%-3s %-6s pk=%s | %s | %s' % (r[0], r[1], r[4], (r[2] or '').replace(chr(10), '~'), (r[3] or '').replace(chr(10), '~')))
