# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa
def q(al,rid=1): return {'id':1,'resource_id':rid,'seq':1,'qtype':'solve','stem':'题面','options':'[]','answer':'A','analysis':al,'_grade':'','_subject':'数学'}
good='（1）把 A（1，4）代入 y＝k/x 得 k＝4，\n把 A（1，4）代入 y＝mx+5 得 m＝﹣1，\n∴双曲线的表达式是 y＝4/x，直线的表达式是 y＝﹣x+5；\n（2）设平移后直线的表达式为 y＝﹣x+5﹣n，'
cases=[
 ('吞下一题（中段题源标记）', q(good+'联立得 x²﹣(5﹣n)x+4＝0，解得 n＝1 或 9．\n【变式 5-2】（2024·山西·中考真题）如图，已知 ∠AOB＝72°，\nA．30°  B．40°')),
 ('开头就是题源标记（不该动）', q('（2023·全国·七年级专题练习）本题考查等式的性质，\n等式两边同时减去同一个数结果不变，故选 A．')),
 ('尾巴是结构行', q(good+'故答案为＞．\n【题组训练】\n1．')),
 ('截断后不足 40 字（不该动）', q('（1）解：由题意得 m＞n，故填＞．\n（2022·北京·中考真题）下列说法正确的是（　）')),
]
for lab,c in cases:
    r=qa.c_anl_swallow(c,{})
    if r is None: print('%-26s -> None（不动）'%lab)
    else:
        print('%-26s -> %s'%(lab,r['detail']))
        print('   截断后尾:',repr(r['patch']['analysis'][-60:]))
print()
print('=== 现库回归：池内已截断的题不应再命中 ===')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hit=[]; n=0
    for qid,rid,st,al in c.execute("select id,resource_id,stem,analysis from questions where pickable=1"):
        n+=1
        qq={'id':qid,'resource_id':rid,'seq':0,'qtype':'x','stem':st or '','options':'[]','answer':'','analysis':al or '','_grade':'','_subject':''}
        r=qa.c_anl_swallow(qq,{})
        if r: hit.append((qid,r['detail']))
    print('池内 %d 题，仍命中 %d 题'%(n,len(hit)))
    for h in hit[:8]: print('  q%d %s'%h)
