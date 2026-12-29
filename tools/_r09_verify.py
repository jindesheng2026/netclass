# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('R09 仍在池:', c.execute("select count(*) from quality_flags f join questions q on q.id=f.qid where f.flag='issue_r09_stem_onlyopt' and f.active=1 and q.pickable=1").fetchone()[0])
print('R09 标记总数:', c.execute("select count(*) from quality_flags where flag='issue_r09_stem_onlyopt'").fetchone()[0])
print('备份表:', c.execute('select count(*) from _r09_refix_bak_20261211').fetchone()[0])
for r in c.execute("select id,seq,substr(stem,1,46),options from questions where id in (2089538,880235,1198321,1660590)"):
    print(' ', r[0], 'seq', r[1], '|', r[2], '| opts', (r[3] or '')[:60])
