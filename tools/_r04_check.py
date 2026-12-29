# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
r = c.execute("SELECT id,analysis FROM questions WHERE id=1143131").fetchone()
print('#1143131 现状 %d 字，尾部：' % len(r['analysis']))
print('\n'.join(r['analysis'].split('\n')[-6:]))
print('\n备份表行数：', c.execute("SELECT COUNT(*) FROM _r04_bak_20261210").fetchone()[0])
print('R04 剩余命中：', c.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE '%【知识点】%' OR analysis LIKE '%【考点】%'").fetchone()[0], '（其中标签夹在中间、不可自动截）')
c.close()
