# -*- coding: utf-8 -*-
import sqlite3, collections
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
# 已出池题的 txt_bad 分布
rows=con.execute("SELECT txt_bad, count(*) c FROM questions WHERE pickable=0 GROUP BY txt_bad ORDER BY c DESC LIMIT 15").fetchall()
print('已出池 txt_bad 分布:')
for r in rows: print(' ',r['txt_bad'],r['c'])
# txt_reason 样例
rows2=con.execute("SELECT txt_reason,count(*) c FROM questions WHERE pickable=0 AND txt_reason IS NOT NULL AND txt_reason<>'' GROUP BY txt_reason ORDER BY c DESC LIMIT 12").fetchall()
print('\ntxt_reason 样例:')
for r in rows2: print(' ',r['c'],r['txt_reason'][:40])
con.close()
