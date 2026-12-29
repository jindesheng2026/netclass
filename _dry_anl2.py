# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
TAIL=re.compile(u'故选|故答案为|故填|故答案|答案[为是]|答[:：]|\\d+\\s*[.．、]|^[一二三四五六]、')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,anl,rid in c.execute("select q.id,q.analysis,q.resource_id from questions q where q.pickable=1"):
        if not anl: continue
        for k in ('分析','解答','解析','详解'):
            tag=u'【%s】'%k
            if anl.count(tag)<2: continue
            pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
            seg=anl[pos[0]:pos[1]]
            if TAIL.search(seg):
                rows.append((qid,rid,k,pos,anl))
            break
    print('候选',len(rows),'题')
    print()
    for qid,rid,k,pos,anl in rows[:12]:
        print('#%d rid%d %s 第2处=%d/%d'%(qid,rid,k,pos[1],len(anl)))
        print('  截点前80:',anl[max(0,pos[1]-80):pos[1]].replace(chr(10),'~'))
        print('  第2处后80:',anl[pos[1]:pos[1]+80].replace(chr(10),'~'))
        print('  末40:',anl[-40:].replace(chr(10),'~'))
