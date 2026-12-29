# -*- coding: utf-8 -*-
u"""只保留 stem 改动：options/answer/has_answer/qtype 一律恢复旧值"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
APPLY = '--apply' in sys.argv
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
n = 0
for b in c.execute('SELECT qid,payload FROM _cmap_field_bak'):
    d = json.loads(b['payload'])
    n += 1
    if APPLY:
        c.execute('UPDATE questions SET options=?,answer=?,has_answer=?,qtype=? WHERE id=?',
                  (d['options'], d['answer'], d['has_answer'], d['qtype'], b['qid']))
if APPLY:
    c.commit()
print(u'恢复字段 %d 条（仅 stem 保留新值）%s' % (n, '已写库' if APPLY else 'dry'))
if APPLY:
    print(u'有答案在池', c.execute('SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])
    print(u'仍含乱码在池', c.execute("SELECT count(*) FROM questions WHERE pickable=1 AND stem LIKE '%'||char(65533)||'%'").fetchone()[0])
