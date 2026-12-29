# -*- coding: utf-8 -*-
"""R09 题干只剩选项：出池 + 打标记 + 备份（先 dry）"""
import sqlite3, sys, os, csv, time, json
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
CSV = r'E:\jin\netclass\data\export\R09_题干只剩选项_20261211.csv'
GO = '--go' in sys.argv
rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
now = time.strftime('%Y-%m-%d %H:%M:%S')
print('名单', len(rows), ' 在池', sum(1 for r in rows if r['pickable'] == '1'))
if not GO:
    for r in rows[:5]:
        print('  dry', r['qid'], r['stem_head'][:40])
    print('加 --go 执行')
    sys.exit()
con.execute('DROP TABLE IF EXISTS _r09_bak_20261211')
con.execute('CREATE TABLE _r09_bak_20261211 AS SELECT * FROM questions WHERE 0')
n = 0
for r in rows:
    q = con.execute('SELECT * FROM questions WHERE id=?', (int(r['qid']),)).fetchone()
    if not q:
        continue
    ins = 'INSERT INTO _r09_bak_20261211 (%s) VALUES (%s)' % (
        ','.join(q.keys()), ','.join('?' * len(q.keys())))
    con.execute(ins, tuple(q[k] for k in q.keys()))
    con.execute('UPDATE questions SET pickable=0 WHERE id=?', (int(r['qid']),))
    con.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                "VALUES(?,?,?,?,?,?,?,1)",
                (int(r['qid']), q['resource_id'], 'issue_r09_stem_onlyopt', 3,
                 '题干整段只剩 A/B/C/D，原题干丢失', now, 'scan'))
    n += 1
con.commit()
print('已出池', n, '条；备份表 _r09_bak_20261211')
