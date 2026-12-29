# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 同卷在池题
print('=== rid735756 在池 fill/solve ===')
for q in db.execute("SELECT id,seq,qtype,stem,answer FROM questions WHERE resource_id=735756 AND pickable=1 ORDER BY seq"):
    s=q['stem'] or ''
    if q['qtype'] in ('fill','solve'):
        flag='★' if re.search(r'kb\s*[＞＜＝=]\s*0|取值范围是\s*[0-9]|[a-z]',s) else ' '
        print(flag,'#%d seq%s ans=[%s]'%(q['id'],q['seq'],q['answer']),'|',s[:95].replace(chr(10),' '))
db.close()
