# -*- coding: utf-8 -*-
"""D440 报题全字段勘察"""
import sqlite3
import json

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
for qid in (1700868, 1752126):
    r = cur.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
                              q.has_answer,q.pickable,q.txt_bad,q.txt_reason,q.score,q.points,q.images,q.kp
                       from questions q where q.id=?""", (qid,)).fetchone()
    if not r:
        print(qid, '不存在')
        continue
    res = cur.execute('select id,name,path,subject,grade,stage from resources where id=?', (r['resource_id'],)).fetchone()
    print('=' * 100)
    print('#%s rid=%s seq=%s qtype=%s has_answer=%s pickable=%s txt_bad=%s' % (
        r['id'], r['resource_id'], r['seq'], r['qtype'], r['has_answer'], r['pickable'], r['txt_bad']))
    print('卷: %s | %s | %s %s %s' % (res['name'] if res else '?', res['path'] if res else '?',
                                      res['subject'] if res else '', res['grade'] if res else '', res['stage'] if res else ''))
    print('--- STEM ---')
    print(r['stem'])
    print('--- OPTIONS ---')
    print(r['options'])
    print('--- ANSWER ---')
    print(r['answer'])
    print('--- ANALYSIS ---')
    print((r['analysis'] or '')[:1500])
    print('images:', r['images'], 'kp:', r['kp'], 'txt_reason:', r['txt_reason'])
con.close()
