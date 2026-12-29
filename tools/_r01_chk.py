# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
q = lambda s: c.execute(s).fetchone()[0]
print(u'R01 粗判仍在池', q("SELECT count(*) FROM questions WHERE stem LIKE '%1 1 1%' AND pickable=1"))
print(u'issue_r01_frag 活跃标记', q("SELECT count(*) FROM quality_flags WHERE flag='issue_r01_frag' AND active=1"))
print(u'在池总数', q('SELECT count(*) FROM questions WHERE pickable=1'))
print(u'题库总数', q('SELECT count(*) FROM questions'))
print(u'A1 下标写法在池', q("SELECT count(*) FROM questions WHERE stem LIKE '%A\u2081%' AND pickable=1"))
