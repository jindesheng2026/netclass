# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,seq,stem,answer FROM questions WHERE resource_id=731678 ORDER BY seq").fetchall()
print('卷内题数',len(rows))
for r in rows:
    if 20<=r['seq']<=28:
        print(r['id'],'seq',r['seq'],'|',(r['stem'] or '')[:60].replace('\n',' '),'| ans:',(r['answer'] or '')[:30])
res=con.execute("SELECT * FROM resources WHERE id=731678").fetchone()
print('=== res ===',dict(res))
con.close()
