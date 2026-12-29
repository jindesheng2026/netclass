# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
new_stem='已知 x − y = 2，1/x − 1/y = 1，求 x²y − xy² 的值．'
new_anl=('根据已知求出 xy=-2，再将所求式子变形为 xy(x − y)，代入计算即可．\n'
 '解：∵ x − y = 2，\n'
 '∴ 1/x − 1/y = (y − x)/xy = (−2)/xy = 1，\n'
 '∴ xy = −2，\n'
 '∴ x²y − xy² = xy(x − y) = (−2)×2 = −4．\n'
 '本题考查了代数式求值，解题的关键是掌握分式的运算法则和因式分解的应用．')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_x2y_bak'").fetchone()[0]:
        c.execute('create table _x2y_bak as select * from questions where 0')
    c.execute('insert into _x2y_bak select * from questions where id=2091863')
    c.execute('update questions set stem=?,analysis=? where id=2091863',[new_stem,new_anl])
    c.commit()
    r=c.execute('select stem,analysis,answer from questions where id=2091863').fetchone()
    print('stem:',r[0])
    print('ans:',r[2])
    print('anl:',r[1][:200])
