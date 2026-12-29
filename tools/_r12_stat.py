# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
tot = c.execute('SELECT count(*) FROM questions').fetchone()[0]
pool = c.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0]
ast = c.execute("SELECT count(*) FROM questions WHERE pickable=1 AND substr(replace(stem,' ',''),1,2) LIKE 'A.%'").fetchone()[0]
dup = c.execute('SELECT count(*) FROM questions WHERE pickable=0 AND id IN (SELECT id FROM _r12_bak_20261211)').fetchone()[0]
print(u'全库 %d 题；在池 %d；题干以 A. 开头的在池题 %d；R12 已出池 %d' % (tot, pool, ast, dup))
p9346 = c.execute('SELECT count(*) FROM questions WHERE resource_id=9346 AND pickable=1').fetchone()[0]
bad9346 = c.execute("SELECT count(*) FROM questions WHERE resource_id=9346 AND pickable=1 AND substr(replace(stem,' ',''),1,2) LIKE 'A.%'").fetchone()[0]
print(u'卷 9346：在池 %d，其中以 A. 开头 %d' % (p9346, bad9346))
print(u'备份表 _r12_bak_20261211 行数 %d' % c.execute('SELECT count(*) FROM _r12_bak_20261211').fetchone()[0])
