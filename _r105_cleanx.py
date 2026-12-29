# -*- coding: utf-8 -*-
import sqlite3, re
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2208614','2208964','2144245']:
    d=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print(f"\n#{q} STEM: {re.sub(r'\s+',' ',d['stem'] or '')}")
    print(f"  ANA尾: {re.sub(r'\s+',' ',(d['analysis'] or '')[-60:])}")
con.close()
