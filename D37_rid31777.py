# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,images,stem FROM questions WHERE resource_id=31777 ORDER BY seq").fetchall()
print('rid31777 题数',len(rows))
for r in rows:
    imgs=json.loads(r['images'] or '[]')
    print(r['id'],imgs,'|',(r['stem'] or '')[:30].replace('\n',' '))
con.close()
