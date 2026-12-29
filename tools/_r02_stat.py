# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('备份表行数', c.execute('SELECT COUNT(*) FROM _r02_bak_20261210').fetchone()[0])
for kind, n, uq in c.execute('SELECT kind, COUNT(*), COUNT(DISTINCT qid) FROM _r02_bak_20261210 GROUP BY kind'):
    print('  %-3s 行 %d｜涉及 %d 题' % (kind, n, uq))
print('—' * 50)
print('全库题', c.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
print('有答案', c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0])
print('在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
print('被 R02 清掉答案的题现在 has_answer=0 的数量',
      c.execute("SELECT COUNT(*) FROM _r02_bak_20261210 b WHERE b.kind='E'").fetchone()[0])
c.close()
