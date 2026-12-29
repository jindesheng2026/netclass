# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa
def q(st): return {'id':1,'resource_id':1,'seq':1,'qtype':'choice','stem':st,'options':'["A","B","C","D"]','answer':'B','analysis':'','_grade':''}
cases=[
 ('正常选择题（无收尾语）','已知抛物线 y=ax2+bx+c 过点（﹣2，0）与（2，3），则对称轴（　）\nA．x＝﹣1　B．y 轴　C．x＝2　D．x＝1',None),
 ('解析收尾混进题干','如图，AB 是⊙O 的直径，AB=8，点 M 在⊙O 上，∠MAB=20°，则△PMN 周长的最小值为（　）\n∴MN′=OM=4，∴△PMN 周长的最小值为 4+1=5．\n故选：B．',True),
 ('填空答案写进题干','（2）若 BD、CD 分别是△ABC 的内角平分线，求∠D 的度数．\n故答案为∠D=90°- 1/2 ∠A.',True),
 ('答题空位（不该拦）','你认为用弹簧测力计好，还是用钩码更好一些？答： ．',None),
 ('短题干','故选：A',None),
]
for lab,st,exp in cases:
    r=qa.c_ans_leak(q(st),{})
    ok='OK' if ((r is None)==(exp is None)) else '!! 不符合预期'
    print('%-24s -> %s  [%s]'%(lab, (r[:56] if r else 'None'), ok))
print()
print('=== 池内回归 ===')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem from questions where pickable=1").fetchall()
    hit=[]
    for qid,rid,seq,st in rows:
        qq={'id':qid,'resource_id':rid,'seq':seq,'qtype':'x','stem':st or '','options':'[]','answer':'','analysis':'','_grade':''}
        if qa.c_ans_leak(qq,{}): hit.append((qid,rid,seq))
    print('池内 %d 题，Q20 命中 %d 题'%(len(rows),len(hit)))
    print('  命中卷分布',__import__('collections').Counter(x[1] for x in hit).most_common(5))
