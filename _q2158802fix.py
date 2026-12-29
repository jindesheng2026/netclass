# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _subx_bak select * from questions where id=?',[2158802])
    st=u'x₁，x₂是一元二次方程x²-2x=0的两个实数根，下列结论错误的是（）'
    op=json.dumps([u'x₁≠x₂',u'x₁²-2x₁=0',u'x₁+x₂=2',u'x₁×x₂=2'],ensure_ascii=False)
    anl=(u'∵x₁，x₂是方程 x²−2x＝0 的两根，∴x₁＝0，x₂＝2．\n'
         u'A．x₁≠x₂ 成立；\n'
         u'B．x₁²−2x₁＝0 成立；\n'
         u'C．x₁+x₂＝2 成立；\n'
         u'D．x₁×x₂＝0≠2，不成立．\n'
         u'故选：D．')
    c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[st,op,'D',anl,2158802])
    c.commit()
    r=c.execute('select stem,options,answer from questions where id=?',[2158802]).fetchone()
    print(r[0]); print(r[1]); print('ANS',r[2])
