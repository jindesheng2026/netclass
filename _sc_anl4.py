# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
CLOSE=re.compile(u'故选|故答案为|故填|故选\\s*[：:]?\\s*[A-D]|答案[为是][：:]?')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,anl,rid,st,seq in c.execute("select q.id,q.analysis,q.resource_id,q.stem,q.seq from questions q where q.pickable=1"):
        if not anl: continue
        for k in ('分析','解答','解析','详解'):
            tag=u'【%s】'%k
            if anl.count(tag)<2: continue
            pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
            head=anl[max(0,pos[1]-30):pos[1]]
            if CLOSE.search(head):
                rows.append((qid,rid,seq,k,pos,anl,st))
            break
    print('第二个标记前30字内有闭题语',len(rows),'题')
    print()
    for qid,rid,seq,k,pos,anl,st in rows[:10]:
        print('#%d rid%d seq%d %s 第2处%d/%d'%(qid,rid,seq,k,pos[1],len(anl)))
        print('  前30:',head if False else anl[max(0,pos[1]-30):pos[1]].replace(chr(10),'~'))
        print('  2处后60:',anl[pos[1]:pos[1]+60].replace(chr(10),'~'))
