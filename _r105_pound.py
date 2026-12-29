# -*- coding: utf-8 -*-
import sqlite3, os, re, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,stem,analysis FROM questions WHERE stem LIKE '%£%' OR analysis LIKE '%£%'").fetchall()
other=[]
for r in rows:
    t=(r['stem'] or '')+(r['analysis'] or '')
    for m in re.finditer(r'.{0,8}£.{0,8}',t):
        c=m.group()
        if not re.search(r'[0-9a-zA-Z]\s*£\s*[0-9a-zA-Z]',c):
            other.append((r['id'],re.sub(r'\s+',' ',c)))
print('其他语境样本',len(other))
for q,c in other[:30]: print(q,'|',c)
con.close()
