# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
UND=re.compile(r'([A-Za-z])_(\d{1,2})(?!\d)')
UNDB=re.compile(r'([A-Za-z])_\{(\d{1,2})\}')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,subject_placeholder from (select id,resource_id,'x' as subject_placeholder from questions where pickable=1)").fetchall() if False else c.execute("select id,resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    hits=[]; pats=collections.Counter(); where=collections.Counter()
    for qid,rid,st,op,an,al in rows:
        found=[]
        for label,txt in (('stem',st),('opt',op),('ans',an),('anl',al)):
            for m in UND.finditer(txt or ''):
                found.append((label,m.group(0))); pats[m.group(0)]+=1; where[label]+=1
            for m in UNDB.finditer(txt or ''):
                found.append((label,m.group(0))); pats[m.group(1)+'_{'+m.group(2)+'}']+=1; where[label]+=1
        if found: hits.append((qid,rid,found[:4]))
    print('下标字面族 命中题',len(hits),'| 出现处',sum(pats.values()))
    print('字段分布',dict(where))
    print('常见形态 top12:')
    for k,n in pats.most_common(12): print('  ',k,n)
    print('--- 抽样 8 ---')
    for qid,rid,f in hits[:8]:
        print('  q',qid,'rid',rid,f)
