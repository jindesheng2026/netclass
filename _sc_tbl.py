# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 738430 全卷 ===')
    for qid,seq,st in c.execute("select id,seq,stem from questions where resource_id=738430 order by seq"):
        s=(st or '').replace('\n',' ⏎ ')
        print(qid,'seq%s'%seq,'|',s[:120])
    print()
    KEY=re.compile(u'如表|下表|下表所示|表格|如下表|统计表')
    hits=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and (stem like '%表%')"):
        if not st: continue
        if '|' in st: continue
        if not KEY.search(st): continue
        ls=[x.strip() for x in st.split('\n') if x.strip()]
        # 至少 2 行是「纯数值/短词 用空格分开」
        numrow=0
        for x in ls:
            toks=x.split()
            if len(toks)>=2 and all(re.match(u'^(?:[\\d.]+|[甲乙丙丁A-D]|\\d*[.．]\\d*)$',t) for t in toks):
                numrow+=1
        if numrow>=2:
            hits.append((qid,numrow,len(ls),ls[:6]))
    print('全库表格被拍平候选',len(hits))
    for h in hits[:6]:
        print(h[0],'数值行%d/总%d'%(h[1],h[2]),'|',[x[:30] for x in h[3]])
