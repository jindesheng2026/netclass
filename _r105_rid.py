# -*- coding: utf-8 -*-
import sqlite3, os, csv
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rid=739533
r=con.execute("SELECT id,path,name,ext,parse_status,quality FROM resources WHERE id=?",(rid,)).fetchone()
print('资源:', dict(r))
qs=con.execute("SELECT id,seq,qtype,substr(stem,1,120) stem,substr(answer,1,60) ans,substr(analysis,1,80) ana FROM questions WHERE resource_id=? ORDER BY seq LIMIT 12",(rid,)).fetchall()
for q in qs:
    print('---',q['id'],'seq',q['seq'],q['qtype'])
    print('  stem:',(q['stem'] or '').replace('\n',' ⏎ '))
    print('  ans :',(q['ans'] or '').replace('\n',' ⏎ '))
con.close()
# 源卷文件是否存在
p=r['path']; full=os.path.join(ROOT,p) if not os.path.isabs(p) else p
print('源卷存在', os.path.exists(full), full)
