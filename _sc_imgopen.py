# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]*)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
    tot=0; byf=collections.Counter(); samples=[]
    for qid,rid,seq,st,al in rows:
        for fld,txt in (('stem',st),('analysis',al),('opt',None)):
            pass
        st=st or ''; al=al or ''
        open_st=st.count('【IMG:')-len(IMG.findall(st))
        open_al=al.count('【IMG:')-len(IMG.findall(al))
        if open_st>0 or open_al>0:
            tot+=1
            if open_st>0: byf['stem']+=1
            if open_al>0: byf['analysis']+=1
            if len(samples)<8:
                bad=[x for x in IMG.findall(st+al) if '\n' in x][:2]
                samples.append((qid,rid,seq,open_st,open_al,bad))
print('IMG 标记未闭合（开标记数 > 匹配数）',tot,'题')
print('  字段分布',dict(byf))
print('--- 抽样 ---')
for x in samples: print('  q%d rid%d s%d stem开%d anl开%d 坏名%s'%x)
