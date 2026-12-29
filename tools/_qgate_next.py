# -*- coding: utf-8 -*-
"""看 stem_next_q 命中到底长什么样：是「题干吞下一题」还是「整卷题号错位」"""
import sqlite3

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row

rows = c.execute("""SELECT f.qid, f.detail, q.seq, q.src_seq, q.resource_id, substr(q.stem,1,600) stem
                    FROM quality_flags f JOIN questions q ON q.id=f.qid
                    WHERE f.flag='stem_next_q' AND q.pickable=1
                    ORDER BY q.id LIMIT 8""").fetchall()
for r in rows:
    print('=' * 72)
    print('#%d 卷%d seq=%s src_seq=%s' % (r['qid'], r['resource_id'], r['seq'], r['src_seq']))
    print(r['detail'])
    print(r['stem'].replace('\n', ' ⏎ ')[:600])

print('\n--- 同卷相邻题号 ---')
rid = rows[0]['resource_id']
for r in c.execute('SELECT id, seq, src_seq, substr(stem,1,60) s FROM questions WHERE resource_id=? ORDER BY seq LIMIT 12', (rid,)):
    print('  #%d seq=%s src=%s %s' % (r['id'], r['seq'], r['src_seq'], (r['s'] or '').replace('\n', ' ')))
c.close()
