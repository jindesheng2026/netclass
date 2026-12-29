# -*- coding: utf-8 -*-
"""#2089574 题干补全：原卷 p4 第 4 题，题干后半段（解：…+ (1)(2)(3)）被切到了 analysis"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

STEM = u'''先阅读下列材料，再解答下列问题：
材料：(x + y)² + 2(x + y) + 1．
解：将“x + y”看成整体，令 x + y = A，则原式＝A² + 2A + 1＝(A + 1)²；
再将“A”还原，得：原式＝(x + y + 1)²．
上述解题用到的是“整体思想”，整体思想是数学解题中常用的一种思想方法，请你解下列问题：
(1)类比应用，求 9 + 6(x − y) + (x − y)²＝________；
(2)通过计算，证明：不论 n 取何值，总有 (n + 2)(n + 3) 比 (n + 1)(n + 4) 大 2；
(3)若 n 为正整数，判断式子 (n + 1)(n + 2)(n + 3)(n + 4) + 1 的值是否是某一个整数的平方，并说明理由．'''

ANL = u'''【分析】本题考查因式分解与完全平方公式的应用，关键是理解并掌握整体思想与换元思想．
（1）利用整体思想和完全平方公式化简即可；
（2）利用多项式乘多项式的法则分别计算两个式子；
（3）利用乘法的结合律分组，再整体换元、配方．

【详解】（1）解：9 + 6(x − y) + (x − y)²，将 (x − y) 看成整体，令 x − y = A，
则原式＝A² + 6A + 9＝(A + 3)²，
再将“A”还原，可得原式＝(x − y + 3)²，故答案为：(x − y + 3)²．
（2）证明：∵(n + 1)(n + 4)＝n² + 5n + 4，(n + 2)(n + 3)＝n² + 5n + 6，
∴(n + 2)(n + 3) − (n + 1)(n + 4)＝(n² + 5n + 6) − (n² + 5n + 4)＝2，
∴不论 n 取何值，总有 (n + 2)(n + 3) 比 (n + 1)(n + 4) 大 2．
（3）解：是，理由如下：
对 (n + 1)(n + 2)(n + 3)(n + 4) + 1 进行分组：[(n + 1)(n + 4)][(n + 2)(n + 3)] + 1，
分别展开可得 (n² + 5n + 4)(n² + 5n + 6) + 1．
令 C＝n² + 5n + 4，则原式可化为 C(C + 2) + 1＝C² + 2C + 1＝(C + 1)²，
再将 C＝n² + 5n + 4 还原，可得 (n² + 5n + 5)²．
因为 n 为正整数，所以 n² + 5n + 5 也是整数，
所以 (n + 1)(n + 2)(n + 3)(n + 4) + 1 的值是某一个整数的平方．'''

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _qinc1_bak as select * from questions where 0')
    c.execute('insert into _qinc1_bak select * from questions where id=2089574 and id not in (select id from _qinc1_bak)')
    c.execute('update questions set stem=?, analysis=? where id=2089574', (STEM, ANL))
    c.commit()
    r = c.execute('select stem,analysis,answer from questions where id=2089574').fetchone()
    print('stem len', len(r[0]), '| analysis len', len(r[1]), '| answer', r[2].replace('\n', ' / '))
    print('\n--- 落库 stem ---')
    print(r[0])
