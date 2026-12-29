# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
q = con.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
a = con.execute("SELECT COUNT(*) FROM questions WHERE (answer IS NULL OR TRIM(answer)='') AND pickable=1").fetchone()[0]
a2 = con.execute("""SELECT COUNT(*) FROM questions WHERE (answer IS NULL OR TRIM(answer)='')
                    AND pickable=1 AND TRIM(COALESCE(analysis,''))<>''""").fetchone()[0]
print('总题', q)
print('答案空 且 在池', a, '其中解析非空', a2)
print('答案空 且 出池', con.execute(
    "SELECT COUNT(*) FROM questions WHERE (answer IS NULL OR TRIM(answer)='') AND pickable=0").fetchone()[0])
print('\n按题型:')
for r in con.execute("""SELECT qtype, COUNT(*) c FROM questions
                        WHERE (answer IS NULL OR TRIM(answer)='') AND pickable=1
                        GROUP BY qtype ORDER BY c DESC LIMIT 8"""):
    print('  %-10s %d' % (r['qtype'], r['c']))
print('\n按学科:')
for r in con.execute("""SELECT r.subject, COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id
                        WHERE (q.answer IS NULL OR TRIM(q.answer)='') AND q.pickable=1
                        GROUP BY r.subject ORDER BY c DESC LIMIT 8"""):
    print('  %-8s %d' % (r['subject'], r['c']))
