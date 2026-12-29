# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('备份', c.execute('SELECT kind, COUNT(*) FROM _r02_bak_20261210 GROUP BY kind').fetchall())
print('答案里还带解析版标记', c.execute(u"SELECT COUNT(*) FROM questions WHERE answer LIKE '%（解析版）%'").fetchone()[0])
print('答案里还带【知识点】', c.execute(u"SELECT COUNT(*) FROM questions WHERE answer LIKE '%【知识点】%' AND qtype IN ('fill','choice','judge')").fetchone()[0])
print('出池题数', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=0').fetchone()[0])
print('抽样核对 A 类：')
for qid, old, new in c.execute('SELECT qid, old_answer, new_answer FROM _r02_bak_20261210 WHERE kind="A" LIMIT 3'):
    cur = c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()[0]
    print('  #%d 现答案=%r 与备份一致=%s' % (qid, cur[:40], cur == new))
c.close()
