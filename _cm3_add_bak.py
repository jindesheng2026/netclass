# -*- coding: utf-8 -*-
u"""为 CM3 批量补入的题建快照备份（按 id 阈值近似圈定，跑前 max id = 当前序列值 - 补题数）"""
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
N = c.execute("SELECT seq FROM sqlite_sequence WHERE name='questions'").fetchone()[0]
ADD = 76072
lo = N - ADD
print(u'当前序列 %d，推定补题下限 id=%d' % (N, lo))
c.execute('DROP TABLE IF EXISTS _cm3_add_bak_20261212')
c.execute("""CREATE TABLE _cm3_add_bak_20261212 AS
    SELECT q.* FROM questions q WHERE q.id>=?""", (lo,))
n = c.execute('SELECT count(*) FROM _cm3_add_bak_20261212').fetchone()[0]
c.commit()
print(u'快照 %d 条' % n)
print(u'其中初中数学:', c.execute("""SELECT count(*) FROM _cm3_add_bak_20261212 b JOIN resources r ON r.id=b.resource_id
    WHERE r.subject='数学'""").fetchone()[0])
