# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute('select path from resources where id=18312').fetchone()[0]
print('docx',pth)
try:
    import docx
    d=docx.Document(pth)
    ps=[p.text for p in d.paragraphs if p.text.strip()]
    for i,t in enumerate(ps):
        if '实数根' in t or '2022' in t:
            print('--- para',i)
            for j in range(max(0,i-1),min(len(ps),i+3)):
                print('   ',ps[j][:220])
except Exception as e:
    print('docx fail',e)
print()
print('=== 1678587 图文件 ===')
with db.db() as c:
    imgs=c.execute('select images from questions where id=1678587').fetchone()[0]
print('images字段',imgs[:300])
d='E:/jin/netclass/data/media/733102'
files=set(os.listdir(d)) if os.path.isdir(d) else set()
miss=[]
for fn in ('023','024','025','026','027','028','029','030','031','235','236','237','238','242','243','244','245'):
    n='p733102_%s.png'%fn
    miss.append((n, n in files))
print('存在性',miss)
print()
print('=== 1767694 ===')
with db.db() as c:
    r=c.execute('select pickable,txt_bad,cond_bad,length(stem),length(answer),length(analysis) from questions where id=1767694').fetchone()
    print('pk',r[0],'txt_bad',r[1],'cond_bad',r[2],'len stem/anl',r[3],r[4],r[5])
    for x in c.execute('select flag,sev,detail,source,active from quality_flags where qid=1767694').fetchall(): print('  flag',tuple(x))
