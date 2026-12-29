# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
STEM=u'先化简，再求值：2x² - [-3(-(1/3)x² - (2/3)xy) - 2y²] + 2xy ，其中 (x - 1/2)² + |y+1| = 0．'
ANS=u'x² + 2y²，2¼'
ANL=u'''本题考查了整式的加减化简求值，绝对值的非负性，解题的关键是熟练掌握运算法则，正确的进行化简．
首先对已知式子进行去括号、合并同类项，将其化简，然后根据非负数和为0求出x、y的值，最后代入化简后的式子中进行计算即可．
【详解】解：原式= 2x² - (x² + 2xy - 2y²) + 2xy
= 2x² - x² - 2xy + 2y² + 2xy
= x² + 2y²，
∵(x - 1/2)² + |y+1| = 0，
∴x = 1/2，y = -1，
原式= (1/2)² + 2×(-1)² = 1/4 + 2 = 2¼．'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('update questions set stem=?,answer=?,analysis=?,txt_reason=NULL where id=2130766',[STEM,ANS,ANL])
    c.commit()
    print('修 #2130766')
    print()
    print('=== 6 题现状 ===')
    for qid in (2130766,2213010,2130345,1878737,2255742,2102733):
        r=c.execute("select id,seq,qtype,pickable,substr(stem,1,80),substr(answer,1,40),length(analysis) from questions where id=?",[qid]).fetchone()
        print(tuple(r))
