# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PURE=re.compile(r'^=\s*[\d.]+\s*[．。；;]?\s*$')
SUB=re.compile(u'^[(（]\\s*\\d+\\s*[)）]')
WITHBLANK=re.compile(u'_{2,}|＿＿|横线')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hits=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%=%'"):
        if not st: continue
        ls=[x.rstrip() for x in st.split('\n')]
        for i,ln in enumerate(ls[:-1]):
            s=ln.strip()
            if not PURE.match(s): continue
            prev=ls[i-1].strip() if i>0 else ''
            nxt=ls[i+1].strip()
            # 上一行是子问（带横线/以；结尾），下一行是下一个子问
            if (prev and (WITHBLANK.search(prev) or prev.endswith(u'；') or prev.endswith(';')) and SUB.match(nxt)):
                hits.append((qid,prev[:60],s,nxt[:50]))
                break
    print('A类严格判据',len(hits))
    for h in hits: print(h[0],'|',h[1],'||',h[2],'||',h[3])
