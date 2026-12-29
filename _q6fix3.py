# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _q6_bak select * from questions where id=?',[1283123])
    s=u'若√(x+2)＝3，则 x+1 的立方根是 ______．'
    anl=u'''∵√(x+2)＝3，∴x+2＝9，∴x＝7，
则 x+1＝8，8 的立方根为 2．
故答案为：2．
【点评】此题考查了立方根，以及算术平方根，熟练掌握各自的定义是解本题的关键．'''
    c.execute('update questions set stem=?,analysis=? where id=?',[s,anl,1283123])
    c.commit()
    print('备份累计',c.execute('select count(*) from _q6_bak').fetchone()[0])
    r=c.execute('select stem,answer from questions where id=?',[1283123]).fetchone()
    print(r[0]); print('ANS',repr(r[1]))
