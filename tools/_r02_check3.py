# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for kw in (u'【知识点】', u'（解析版）', u'【考点】'):
    tot = c.execute("SELECT COUNT(*) FROM questions WHERE answer LIKE ?", ('%'+kw+'%',)).fetchone()[0]
    ha = c.execute("SELECT COUNT(*) FROM questions WHERE answer LIKE ? AND has_answer=1", ('%'+kw+'%',)).fetchone()[0]
    ip = c.execute("SELECT COUNT(*) FROM questions WHERE answer LIKE ? AND pickable=1", ('%'+kw+'%',)).fetchone()[0]
    print('%s 全库 %d｜has_answer=1 %d｜在池 %d' % (kw, tot, ha, ip))
print('-' * 50)
print('还在池里的样例（可组卷时会被看到）：')
for qid, qt, ans in c.execute("SELECT id,qtype,answer FROM questions WHERE answer LIKE '%【知识点】%' AND pickable=1 AND has_answer=1 LIMIT 5"):
    print('  #%d %s %s' % (qid, qt, (ans or '').replace('\n', ' ⏎ ')[:70]))
c.close()
