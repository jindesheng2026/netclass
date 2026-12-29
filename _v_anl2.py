# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
print('Q19 政策 sev =',[p['sev'] for p in qa.STRUCTURAL if p[0]=='Q19'])
print("anl_swallow in GATE_KEEP :", 'anl_swallow' in qa.GATE_KEEP)
def q(al): return {'id':1,'resource_id':1,'seq':1,'qtype':'solve','stem':'题面','options':'[]','answer':'A','analysis':al,'_grade':'','_subject':'数学'}
good='（1）把 A（1，4）代入 y＝k/x 得 k＝4，\n（2）设平移后直线 y＝﹣x+5﹣n，联立得 x²﹣(5﹣n)x+4＝0，解得 n＝1 或 9．'
for lab,al in [
 ('吞下一题','%s\n【变式 5-2】（2024·山西·中考真题）如图，∠AOB＝72°，'%good),
 ('开头题源标记','（2023·全国·七年级专题练习）本题考查等式性质，故选 A．'),
 ('干净解析',good),
]:
    r=qa.c_anl_swallow(q(al),{})
    print('  %-12s -> %s'%(lab, r if r else 'None'))
print()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
    hit=0
    for qid,rid,seq,st,al in rows:
        qq={'id':qid,'resource_id':rid,'seq':seq,'qtype':'x','stem':st or '','options':'[]','answer':'','analysis':al or '','_grade':'','_subject':''}
        if qa.c_anl_swallow(qq,{}): hit+=1
    print('池内 %d 题，Q19 命中 %d 题'%(len(rows),hit))
