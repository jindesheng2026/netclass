# -*- coding: utf-8 -*-
"""修正 #1293412：我把「AD 边上」「BC＝8，则 AE＝」读错了，回改成原样
验证：AB=10、BC=8、E 在 AD 上、AE=5 → 以 B(10,0)、A(0,0)、D(0,8)、E(0,5) 建系，
折叠轴 BE，算得 D′(-2.4,3.2)、C′(3.6,-4.8)，直线 C′D′ 恰过原点 A ⇒ 条件自洽，答案 5 正确
"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

STEM = (u'如图，已知点 E 是长方形 ABCD 中 AD 边上一点，将四边形 BCDE 沿直线 BE 折叠，'
        u'折叠后点 C 的对应点为 C′，点 D 的对应点为 D′，若点 A 在 C′D′ 上，且 AB＝10，BC＝8，'
        u'则 AE＝ ________．【IMG:p27696_070.png】')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    old = c.execute('select stem from questions where id=1293412').fetchone()[0]
    print('旧:', old)
    print('新:', STEM)
    c.execute('update questions set stem=? where id=1293412', (STEM,))
    c.commit()
    print('\n落库后:', c.execute('select stem from questions where id=1293412').fetchone()[0])
