# -*- coding: utf-8 -*-
u"""FX 全量批跑收口统计"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
since = '2026-12-12T11:00'
n = c.execute('SELECT COUNT(DISTINCT rid) FROM _fx_bak_20261212 WHERE at >= ?', (since,)).fetchone()[0]
q = c.execute('SELECT COUNT(*) FROM _fx_bak_20261212 WHERE at >= ?', (since,)).fetchone()[0]
print(u'本次批跑：卷 %d，题快照 %d 条' % (n, q))
print(u'时间 %s ~ %s' % (c.execute('SELECT MIN(at) FROM _fx_bak_20261212 WHERE at>=?', (since,)).fetchone()[0],
                         c.execute('SELECT MAX(at) FROM _fx_bak_20261212 WHERE at>=?', (since,)).fetchone()[0]))
# 题数一致性
bad = 0
for rid, in c.execute('SELECT DISTINCT rid FROM _fx_bak_20261212 WHERE at >= ?', (since,)):
    cur = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    bak = c.execute('SELECT COUNT(*) FROM _fx_bak_20261212 WHERE rid=? AND at>=?', (rid, since)).fetchone()[0]
    if cur != bak:
        bad += 1
print(u'题数与快照不一致：%d 卷' % bad)
# 现状：初中数学「末行符号扎堆」占比
CJK = re.compile(u'[一-龥]')
tot = bad2 = 0
for rid, s in c.execute("""SELECT resource_id, stem FROM questions q
        WHERE q.pickable=1 AND resource_id IN (SELECT id FROM resources WHERE subject='数学'
        AND grade IN ('七年级','八年级','九年级'))"""):
    s = s or u''
    tot += 1
    if '\n' in s:
        last = s.rstrip().split('\n')[-1]
        flat = re.sub(u'\\s+', '', last)
        if len(flat) < 34 and len(CJK.findall(last)) / max(1, len(flat)) < 0.35:
            bad2 += 1
print(u'初中数学在池题 %d，其中末行符号/图碎片 %d（%.1f%%）' % (tot, bad2, 100.0 * bad2 / max(1, tot)))
