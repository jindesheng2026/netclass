# -*- coding: utf-8 -*-
import os,sys,sqlite3,os.path
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,stem FROM questions WHERE pickable=1""").fetchall()
multi=[r for r in rows if (r['stem'] or '').count('【答案】')>=2]
rids=sorted({r['resource_id'] for r in multi})
miss=[]; ok=0
for rid in rids:
    r=db.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    p=r['path'] if r else None
    if not p or not os.path.exists(p): miss.append((rid,p))
    else: ok+=1
print('多题揉 rid 数:',len(rids),' 源卷可读:',ok,' 缺失:',len(miss))
for m in miss: print('  MISS',m)
db.close()
