# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
r=db.execute('SELECT id,path,ext,question_count,answer_count,parse_msg FROM resources WHERE id=735246').fetchone()
print(dict(r) if r else 'NO RESOURCE')
rows=db.execute('SELECT id,seq,qtype,pickable,has_answer,length(stem) sl,length(answer) al,length(analysis) anl,images FROM questions WHERE resource_id=735246 ORDER BY seq').fetchall()
print('在池',sum(1 for x in rows if x['pickable']==1),'总',len(rows))
for x in rows:
    print('#%d seq%s [%s] pick=%d ha=%d 题长%d 答长%d 析长%d 图%d'%(x['id'],x['seq'],x['qtype'],x['pickable'],x['has_answer'],x['sl'],x['al'],x['anl'],len(json.loads(x['images'] or '[]'))))
db.close()
