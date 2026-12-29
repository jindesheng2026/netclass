# -*- coding: utf-8 -*-
u"""导出 R01 实际处置清单（551 条）"""
import sqlite3, csv, os, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.pickable,q.stem,q.answer,f.detail
                    FROM quality_flags f JOIN questions q ON q.id=f.qid
                    WHERE f.flag='issue_r01_frag' AND f.active=1 ORDER BY q.resource_id,q.seq""").fetchall()
out = r'E:\jin\netclass\data\export\R01_公式碎片出池清单_20261211.csv'
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'题id', u'卷id', u'seq', u'当前在池', u'题干', u'答案'])
    for r in rows:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['pickable'],
                    (r['stem'] or u'').replace(u'\n', u' / '), (r['answer'] or u'')[:40]])
print(u'导出 %d 条 → %s' % (len(rows), out))
print(u'涉及卷数 %d' % len(set(r['resource_id'] for r in rows)))
