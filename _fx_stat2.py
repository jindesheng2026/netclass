# -*- coding: utf-8 -*-
u"""统计本次 FX patch 批跑覆盖"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
since = sys.argv[1] if len(sys.argv) > 1 else '2026-12-12T10:55'
n = c.execute('SELECT COUNT(DISTINCT rid) FROM _fx_bak_20261212 WHERE at >= ?', (since,)).fetchone()[0]
q = c.execute('SELECT COUNT(*) FROM _fx_bak_20261212 WHERE at >= ?', (since,)).fetchone()[0]
print(u'本次批跑：卷 %d，备份快照 %d 条' % (n, q))
print(u'时间范围：%s ~ %s' % (c.execute('SELECT MIN(at) FROM _fx_bak_20261212 WHERE at>=?', (since,)).fetchone()[0],
                            c.execute('SELECT MAX(at) FROM _fx_bak_20261212 WHERE at>=?', (since,)).fetchone()[0]))
# 题数与覆盖前后是否一致（patch 不增删，题数应等于原数）
bad = 0
for rid, in c.execute('SELECT DISTINCT rid FROM _fx_bak_20261212 WHERE at >= ?', (since,)):
    cur = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    bak = c.execute('SELECT COUNT(*) FROM _fx_bak_20261212 WHERE rid=? AND at>=?', (rid, since)).fetchone()[0]
    if cur != bak:
        bad += 1
print(u'题数与备份不一致的卷：%d（patch 模式应为 0）' % bad)
