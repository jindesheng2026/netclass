# -*- coding: utf-8 -*-
import sqlite3, re
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2173914','2175178','2175183','2175185','2176124','2174949']:
    d=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print(f"\n#{q} 题干={re.sub(r'\s+',' ',d['stem'] or '')[:40]}")
    print('  解析尾:',re.sub(r'\s+',' ',(d['analysis'] or '')[-90:]))
con.close()
