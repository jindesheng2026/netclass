# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1 AND qtype='choice'").fetchall()
mism=[]
for r in rows:
    ans=(r['answer'] or '').strip()
    ana=r['analysis'] or ''
    m=re.findall(r'故选[：:]\s*([A-D])',ana)
    if ans in 'ABCD' and m and m[-1]!=ans:
        mism.append((r['id'],r['resource_id'],ans,m[-1]))
print('答案字母与故选矛盾 choice:',len(mism))
for x in mism[:20]: print('  #%d rid%s ans=%s 故选=%s'%x)
db.close()
