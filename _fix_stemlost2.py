# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
FIX={
 1682691:u'如图所示的电路【IMG:p728958_p4_4.png】，闭合开关S，两只灯泡都不发光，用导线连接 ab 两点，只有 L₁ 发光，L₂ 不发光。可能的原因是（　）',
 1812205:u'正确戴口罩是预防病毒感染的有效手段之一！小明佩戴的一次性医用口罩，按压金属条后的形状如【IMG:p730081_p2_4.png】所示，可见该金属条的形变______（选填“是”或“不是”）弹性形变；医护人员长时间佩戴口罩，脸部会出现勒痕，这说明力可以改变物体的______。',
}
OUT=[1827032,1834402,1792008,2089551,1323438]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,st in FIX.items():
        c.execute('update questions set stem=?,txt_bad=0 where id=?',[st,qid])
    qs=','.join('?'*len(OUT))
    c.execute('insert into _stemlost_out_bak select * from questions where id in (%s)'%qs,OUT)
    c.execute('update questions set pickable=0 where id in (%s)'%qs,OUT)
    c.commit()
    print('出池',len(OUT))
    for qid in (1682691,1812205):
        print('q%d -> %s'%(qid,fc if False else c.execute('select stem from questions where id=?',[qid]).fetchone()[0][:90]))
    print('池量',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
