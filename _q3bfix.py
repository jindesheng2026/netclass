# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db

A_STEM=(u'轮船沿江从 A 港顺流行驶到 B 港，比从 B 港返回 A 港少用 3h ，若静水时船速为 26km/h ，'
        u'水速为 2km/h ，则 A 港和 B 港相距 ______ km ．')
A_ANL=(u'解：设 A 港和 B 港相距 x km ，根据题意得：\n'
       u'x/(26+2)+3＝x/(26−2) ，\n'
       u'解得：x＝504 ，\n'
       u'则 A 港和 B 港相距 504km ，\n'
       u'故答案为：504 ．')

B_STEM=(u'如下，是某药品说明书的一部分，设每天服用这种药品的剂量为 x g，则 x 的取值范围 ______ ．\n'
        u'用法用量：口服\n'
        u'每次：0.2~0.3g\n'
        u'每天：2~3 次')
B_ANS=u'0.4≤x≤0.9'
B_ANL=(u'【分析】本题主要考查一元一次不等式组的应用．由实际问题中的不等关系列出不等式，理解题意是解题关键．\n'
       u'【详解】解：根据题意知，2×0.2≤x≤3×0.3，即 0.4≤x≤0.9，\n'
       u'故答案为：0.4≤x≤0.9．')

C_STEM=u'若分式 (x−1)/(3x+1) 的值为 0，则 x 的值是（）'
C_ANL=(u'分式的值等于零时，分子等于零，且分母不等于零．\n'
       u'解：依题意得：x−1＝0 且 3x+1≠0，\n'
       u'解得 x＝1．\n'
       u'故选：A．\n'
       u'本题考查了分式的值为零的条件．分式值为零的条件是分子等于零且分母不等于零．')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _q6_bak select * from questions where id=?',[1726639])
    c.execute('update questions set stem=?,analysis=? where id=?',[A_STEM,A_ANL,1726639])
    c.execute('insert into _q6_bak select * from questions where id=?',[1951880])
    c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[B_STEM,B_ANS,B_ANL,1951880])
    c.execute('insert into _q6_bak select * from questions where id=?',[1961671])
    c.execute('update questions set stem=?,analysis=? where id=?',[C_STEM,C_ANL,1961671])
    c.commit()
    for qid in (1726639,1951880,1961671):
        t=tuple(c.execute('select stem,options,answer,analysis from questions where id=?',[qid]).fetchone())
        print('='*60); print(qid); print('STEM:',t[0]); print('ANS:',t[2]); print('ANL:',(t[3] or '')[:150])
