# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
B=re.compile(u'\\[\\s*解析\\s*\\]|\\[\\s*答案\\s*\\]|\\[\\s*分\\s*析\\s*\\]|【\\s*(?:技巧方法|方法归纳|方法总结|解题思路|思路点拨|知识要点|知识点梳理|规律总结|点睛|基础知识)\\s*】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st,rid,rname,src,qt,ans,anl in c.execute("select q.id,q.stem,q.resource_id,r.name,q.src_seq,q.qtype,q.answer,q.analysis from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        if not st or not B.search(st): continue
        m=B.search(st)
        rows.append((qid,rid,rname or '',m.start(),len(st),qt,(ans or '')[:24],st))
    print('池内',len(rows),'题')
    print('标记位置: 0-30字',sum(1 for x in rows if x[3]<=30),'| 31-100',sum(1 for x in rows if 30<x[3]<=100),'| >100',sum(1 for x in rows if x[3]>100))
    print()
    for x in rows[:15]:
        print('#%d rid%d %s'%(x[0],x[1],x[2][:40]))
        print('   mark@%d len%d %s ans=%s'%(x[3],x[4],x[5],x[6]))
        print('   %s'%x[7][:170].replace(chr(10),'~'))
