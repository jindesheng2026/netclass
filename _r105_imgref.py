# -*- coding: utf-8 -*-
import sqlite3, re, json, os
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2205610','2205615','2205616']:
    d=con.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    print(f"\n#{q}")
    print(' images=',d['images'])
    print(' stem IMG=',re.findall(r'【IMG:([^】]*)】',d['stem'] or ''))
    print(' ans IMG=',re.findall(r'【IMG:([^】]*)】',d['answer'] or ''))
con.close()
m=r'E:\jin\netclass\data\media\739533'
import collections
files=os.listdir(m)
print('\n媒体文件样例',files[:6])
