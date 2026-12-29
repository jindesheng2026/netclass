# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, app
STEM=u'下列图形中，∠1与∠2互为对顶角的是（　）\nA．【IMG:p739557_p2_7.png】　B．【IMG:p739557_p2_6.png】　C．【IMG:p739557_p2_5.png】　D．【IMG:p739557_p2_4.png】'
ANL=u'''本题主要考查了对顶角的定义，熟练掌握对顶角的定义（两个角有一个公共顶点，并且一个角的两边分别是另一个角的两边的反向延长线，具有这种位置关系的两个角，互为对顶角）是解题的关键．
根据对顶角的定义逐项判断即可．
解：A、∠1与∠2没有公共顶点，不互为对顶角，故此选项不符合题意；
B、∠1与∠2不互为对顶角，故此选项不符合题意；
C、∠1与∠2互为对顶角，故此选项符合题意；
D、∠1与∠2不互为对顶角，故此选项不符合题意．
故选：C．'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _qopt4_bak as select * from questions where 0')
    c.execute('delete from _qopt4_bak')
    c.execute('insert into _qopt4_bak select * from questions where id=2127121')
    c.execute('update questions set stem=?,analysis=?,qtype=?,images=?,pickable=1,txt_bad=NULL where id=2127121',
              [STEM,ANL,u'choice',u'["p739557_p2_7.png","p739557_p2_6.png","p739557_p2_5.png","p739557_p2_4.png"]'])
    c.commit()
    print('修 #2127121')
    r=c.execute("select stem,images,qtype from questions where id=2127121").fetchone()
with app.app.test_request_context('/'):
    h=str(app.render_q(r[0], 739557, opt=False))
print('渲染:'); print(h)
