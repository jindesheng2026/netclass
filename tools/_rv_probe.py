# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('— resources —')
for r in c.execute("SELECT id,path,name,ext,parse_status,question_count FROM resources WHERE id IN (31753,728578,27836,19027)"):
    print(r)
print('\n— questions —')
for r in c.execute("SELECT id,resource_id,seq,images FROM questions WHERE id IN (1143131,1667613,1137878,438399)"):
    print(r)
print('\n— media dir —')
import os
for rid in (31753, 728578):
    d = r'E:\jin\netclass\data\media\%d' % rid
    print(rid, os.path.isdir(d), sorted(os.listdir(d))[:6] if os.path.isdir(d) else '')
c.close()
