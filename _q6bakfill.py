# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
STEM=u'先化简，再求值：2x² - -3 ((- 1 x² - 2 xy))-2y² +2xy ，其中 ((x - 1)) 2 + y +1 = 0．\n3 3 2'
ANS=u'x² + 2y²,2'
ANL=u'''本题考查了整式的加减化简求值，绝对值的非负性，解题的关键是熟练掌握运算法则，正
确的进行化简．
首先对已知式子进行去括号、合并同类项，将其化简，然后根据非负数和为 0 求出 x、y 的值，最
后代入化简后的式子中进行计算即可．
解：原式= 2x² -(x² + 2xy -2y²)+ 2xy
= 2x² - x² -2xy+ 2y² + 2xy
= x² + 2y² ，
∵Q ((x - 1)) 2 + | y +1|= 0 ，
∴x = ,y = -1，
原式= ((1)) 2 + 2×(-1)² = 1 + 2= 2 1 ．
2 4 4'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("insert into _q6err_bak (id,resource_id,seq,stem,answer,analysis,pickable) values (?,?,?,?,?,?,?)",[2130766,740103,18,STEM,ANS,ANL,1])
    c.commit()
    print('备份表行数:',c.execute('select count(*) from _q6err_bak').fetchone()[0])
    for r in c.execute('select id,resource_id,seq,length(stem),length(answer),length(analysis),pickable from _q6err_bak'):
        print(tuple(r))
