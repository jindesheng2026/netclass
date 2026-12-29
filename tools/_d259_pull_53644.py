# -*- coding: utf-8 -*-
"""53644 整卷出池（重号错位 + 题干压平），答案/题干保留不动"""
import sqlite3, sys, json, time, os
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
RID = 53644
APPLY = '--apply' in sys.argv

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cols = ['id', 'seq', 'stem', 'answer', 'analysis', 'pickable', 'txt_bad', 'txt_reason', 'has_answer']
rows = [dict(x) for x in con.execute(
    'SELECT %s FROM questions WHERE resource_id=?' % ','.join(cols), (RID,))]
n = len(rows)
print('卷 %d 题数 %d' % (RID, n))

dir_bak = r'E:\jin\netclass\data\backup'
os.makedirs(dir_bak, exist_ok=True)
ts = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(dir_bak, '卷%d_出池_%s.json' % (RID, ts))
with open(bak, 'w', encoding='utf-8') as f:
    json.dump(rows, f, ensure_ascii=False)
print('备份 ->', bak)

# 相邻重复计数（用于 detail）
adj = 0
prev = None
for r in rows:
    s = (r['stem'] or '').strip()
    if prev is not None and s == prev:
        adj += 1
    prev = s
print('相邻重复 %d 条（%.0f%%）' % (adj, adj * 100.0 / n))

if not APPLY:
    print('（dry run，加 --apply 执行）')
else:
    cur = con.execute(
        "UPDATE questions SET pickable=0, txt_bad=1, txt_reason='整卷重号·题干压平' "
        "WHERE resource_id=?", (RID,))
    con.execute(
        "INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
        "VALUES(0,?,'align_bad',3,?,?,'D259',1)",
        (RID, '相邻重复%d/%d，题号与原卷错位，题干分式压平' % (adj, n), time.strftime('%Y-%m-%d %H:%M:%S')))
    con.commit()
    print('已更新 %d 行；池内剩余 %d' % (
        cur.rowcount,
        con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1', (RID,)).fetchone()[0]))
