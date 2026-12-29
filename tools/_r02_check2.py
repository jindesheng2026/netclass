# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('=' * 60)
print('备份分类', c.execute('SELECT kind, COUNT(*) FROM _r02_bak_20261210 GROUP BY kind').fetchall())
print('剩余含「（解析版）」的答案', c.execute(u"SELECT COUNT(*) FROM questions WHERE answer LIKE '%（解析版）%'").fetchone()[0])
print('剩余含【考点】的答案', c.execute(u"SELECT COUNT(*) FROM questions WHERE answer LIKE '%【考点】%'").fetchone()[0])
print('剩余含【知识点】的答案', c.execute(u"SELECT COUNT(*) FROM questions WHERE answer LIKE '%【知识点】%'").fetchone()[0])
print('—' * 60)
print('A 类改动抽样（前 5，核对已生效）：')
for qid, old, new, kind in c.execute("SELECT qid, old_answer, new_answer, kind FROM _r02_bak_20261210 WHERE kind LIKE 'A%' ORDER BY id DESC LIMIT 5"):
    cur = c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()[0]
    ok = (cur == new)
    print('  #%-8d %d→%d 生效=%s\n     旧尾: %s\n     现尾: %s' % (qid, len(old or ''), len(cur or ''),
                                                     ok, (old or '').replace('\n', ' ⏎ ')[-46:], (cur or '').replace('\n', ' ⏎ ')[-46:]))
print('—' * 60)
ip = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
print('当前在池题', ip)
c.close()
