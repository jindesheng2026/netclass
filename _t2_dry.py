# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
# t 专用：字母/数字 + t2 + 运算符（系数×t² 固定句型）
PAT=re.compile(u'([0-9a-zA-Z\\u4e00-\\u9fff])t2(＋|\\+|-|－|;|；)')
NEG=re.compile(u'([0-9a-zA-Z\\u4e00-\\u9fff])t2([0-9])')   # t2 后接数字：t22/t23 之类，单独看
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%t2%' or analysis like '%t2%' or answer like '%t2%')").fetchall()
    print('含 t2 的题',len(rows))
    hit=0; occ=0; ev=[]
    for qid,rid,st,an,al in rows:
        for fld,txt in (('stem',st),('ans',an),('analysis',al)):
            if not txt: continue
            m=PAT.findall(txt)
            if m:
                occ+=len(m); 
                if not ev or ev[-1][0]!=qid: 
                    s=PAT.search(txt); ev.append((qid,rid,fld,txt[max(0,s.start()-12):s.end()+10].replace('\n',' ')))
    print('可替换题',len(set(e[0] for e in ev)),' 替换处',occ)
    for e in ev[:25]: print(e[0],e[1],e[2],'|',e[3])
