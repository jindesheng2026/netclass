# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
SRC=re.compile(r'[（(]\s*20\d\d\s*[·・\.]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,length(analysis),analysis from questions where pickable=1 and length(analysis)>0").fetchall()
    hit=[]
    for qid,rid,seq,L,al in rows:
        m=SRC.search(al or '')
        if not m or m.start()<40: continue
        hit.append((qid,rid,seq,m.start(),L,al))
    print('B族 题源标记吞下一题:',len(hit),'涉及卷',len(set(x[1] for x in hit)))
    print('截断位置分布: 前200字内 %d / 200-1000 %d / >1000 %d'%(
      sum(1 for x in hit if x[3]<200),sum(1 for x in hit if 200<=x[3]<1000),sum(1 for x in hit if x[3]>=1000)))
    print('--- 抽样 8: 截断点前后 ---')
    for qid,rid,seq,pos,L,al in hit[:8]:
        print(' q%d rid%d s%d'%(qid,rid,seq))
        print('   前:', al[max(0,pos-70):pos].replace('\n','⏎'))
        print('   后:', al[pos:pos+70].replace('\n','⏎'))
    print('--- 尾部是否也含其解析/答案(再出现 故选/答案) ---')
    print(sum(1 for x in hit if re.search(r'故选|【答案】|故答案为',x[5][x[3]:])),'/',len(hit))
