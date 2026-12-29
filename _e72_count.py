# -*- coding: utf-8 -*-
"""D437 step3: 候选规模统计（如图 + 图数<=3）"""
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
for k in (u'如图', u'如图所示', u'图中'):
    n = cur.execute("select count(*) from questions where stem like ?", ('%' + k + '%',)).fetchone()[0]
    print(k, n)
print('如图 且在池', cur.execute("select count(*) from questions where pickable=1 and stem like '%如图%'").fetchone()[0])
print('如图 + images<=3张(JSON长度粗筛)',
      cur.execute("select count(*) from questions where pickable=1 and stem like '%如图%' "
                  "and images<>'[]' and images<>'' and (length(images)-length(replace(images,',','')))<=2").fetchone()[0])
print('全库有图题', cur.execute("select count(*) from questions where images<>'[]' and images<>''").fetchone()[0])
con.close()
