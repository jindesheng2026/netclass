# -*- coding: utf-8 -*-
"""验证：ingest 里新接的题级闸门能 import、能判、能改 pickable，且开关可控。
不碰真实卷：先 dry 判一卷看命中，再把命中数量与 pickable 变化对一遍（只读不写）。"""
import sqlite3
import sys

sys.path.insert(0, r'E:\jin\netclass')
import db
import quality_gate as qg

print('qgate_on =', db.get_setting('qgate_on', '1'))
print('RULES =', len(qg.RULES))

c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=120)
c.row_factory = sqlite3.Row

# 找一卷 block 命中最多、且题还在池里的卷，看单卷效果
row = c.execute("""SELECT rid, COUNT(*) n FROM quality_flags WHERE sev=1
                   GROUP BY rid ORDER BY n DESC LIMIT 1""").fetchone()
rid = row['rid']
print('最大命中卷 rid=%d，block 命中 %d 条' % (rid, row['n']))

hits = qg.scan_rid(c, rid, source='dry', write=False)
blk = [h for h in hits if h[3] == 1]
print('dry 复判：%d 条（block %d）' % (len(hits), len(blk)))

for r in c.execute("SELECT id, seq, pickable, substr(stem,1,50) s FROM questions WHERE resource_id=? ORDER BY seq", (rid,)):
    tag = 'B' if r['id'] in {h[0] for h in blk} else ' '
    print(' %s #%d seq=%s pickable=%s %s' % (tag, r['id'], r['seq'], r['pickable'], (r['s'] or '').replace('\n', ' ')))

# 验证 ingest 能正常 import（BOM 文件也能读）
import ingest
print('ingest import OK, save_questions =', callable(ingest.save_questions))
c.close()
