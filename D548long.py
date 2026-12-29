# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,qtype,stem FROM questions WHERE pickable=1").fetchall()
long=[(r['id'],r['resource_id'],r['qtype'],len(r['stem'] or '')) for r in rows if len(r['stem'] or '')>=700]
print('题干≥700字 在池:',len(long))
byrid=collections.Counter(x[1] for x in long)
print('rid数:',len(byrid),'  top rid:',byrid.most_common(8))
for x in sorted(long,key=lambda t:-t[3])[:15]: print('  #%d rid%s [%s] 长%d'%x)
db.close()
