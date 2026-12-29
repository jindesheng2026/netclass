# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
揉=[]
for r in rows:
    stem=r['stem'] or ''; ana=r['analysis'] or ''
    n_ans=len(re.findall(r'【答案】',stem+ana))
    n_q=len(re.findall(r'(?:^\s*)?（?[0-9]{1,2}[．、]',stem))
    if n_ans>=2 and len(stem)>=700:
        揉.append((r['id'],r['resource_id'],r['qtype'],len(stem),n_ans))
print('多题揉候选(≥2【答案】且题干≥700字):',len(揉))
byrid=collections.Counter(x[1] for x in 揉)
print('涉及rid:',len(byrid))
for x in sorted(揉,key=lambda t:-t[3])[:20]: print('  #%d rid%s [%s] 长%d 答案×%d'%x)
db.close()
