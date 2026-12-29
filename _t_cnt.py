# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
q1 = "select count(*) from resources where subject='数学' and parse_status='parsed' and question_count>0"
print('数学卷', c.execute(q1).fetchone()[0])
print('在池', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('formula_lost', c.execute("select count(*) from quality_flags where flag='formula_lost' and active=1").fetchone()[0])
