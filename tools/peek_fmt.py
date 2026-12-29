# -*- coding: utf-8 -*-
import sqlite3, json
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
print('== 738216（quality98 样板）==')
for q in c.execute("select seq,qtype,stem,options,answer,analysis,points,images from questions where resource_id=738216 and seq<=3 order by seq"):
    print('seq', q[0], '|', q[1])
    print('  stem   :', q[2][:120].replace('\n', '⏎'))
    print('  options:', q[3][:160])
    print('  answer :', q[4])
    print('  points :', q[6], '| images:', q[7])
print('\n== 选项纯图样例 26704 第5题 ==')
for q in c.execute("select seq,options,images,answer from questions where resource_id=26704 and seq=5"):
    print(q[0], q[1][:200], q[2], q[3])
c.close()
