# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, difflib
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pairs=[(1964045,2201135),(1964052,2201136),(1964053,2201137),(1964056,2201138),(1964065,2201139)]
    for a,b in pairs:
        sa=tuple(c.execute('select stem,pickable from questions where id=?',[a]).fetchone())
        sb=tuple(c.execute('select stem,pickable from questions where id=?',[b]).fetchone())
        r=difflib.SequenceMatcher(None,sa[0] or '',sb[0] or '').ratio()
        print(a,sa[1],'|',b,sb[1],'相似度 %.2f'%r)
    # 高置信表格：表头为甲乙丙丁
    good=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and (stem like '%甲%')"):
        if not st or '|' in st: continue
        ls=[x.strip() for x in st.split('\n') if x.strip()]
        for i,x in enumerate(ls):
            tk=x.split()
            if len(tk)>=3 and all(t in (u'甲',u'乙',u'丙',u'丁',u'A',u'B',u'C',u'D') for t in tk):
                n=len(tk); ok=0
                for y in ls[i+1:i+4]:
                    ty=y.split()
                    nums=sum(1 for t in ty if re.match(r'^\d+(\.\d+)?$',t))
                    if nums>=n-1: ok+=1
                if ok>=1:
                    good.append((qid,x,ls[i+1:i+3]))
                    break
    print('高置信表头族',len(good))
    for g in good[:6]: print(' ',g[0],'|',g[1],'|',g[2])
