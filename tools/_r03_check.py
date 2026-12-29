# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('R03 备份', c.execute('SELECT COUNT(*) FROM _r03_bak_20261210').fetchone()[0], '条')
for qid, qt in c.execute('SELECT id, qtype FROM questions WHERE id IN (2920,4536,178570,218116)'):
    print('  #%-7d 现题型=%s' % (qid, qt))
n_solve = c.execute("SELECT COUNT(*) FROM questions WHERE qtype='solve'").fetchone()[0]
n_fill = c.execute("SELECT COUNT(*) FROM questions WHERE qtype='fill'").fetchone()[0]
print('全库 solve %d｜fill %d' % (n_solve, n_fill))
print('这 13 题是否仍在池：', c.execute("SELECT COUNT(*) FROM questions WHERE id IN (SELECT qid FROM _r03_bak_20261210) AND pickable=1").fetchone()[0])
c.close()
