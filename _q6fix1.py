# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
NEW={
2130345:{
 'stem':u'我们学过+、−、×、÷这四种运算，现在规定“*”是一种新的运算，a∗b表示：5a−b，如：4∗3=5×4−3=17，那么7∗6∗5=（　）．',
 'options':u'["5","10","15","20"]',
 'answer':u'B',
 'analysis':u'【分析】本题主要考查了有理数的四则混合计算，新定义，根据新定义先计算出6∗5=25，再计算出7∗25的结果即可．\n【详解】解：6∗5=5×6−5=30−5=25，\n∴7∗6∗5=7∗25=5×7−25=10，\n故选：B．'},
2255742:{
 'stem':u'如果(x²−a)x+a的展开式中只含有x³这一项，那么a的值为__________',
 'answer':u'1',
 'analysis':u'【解析】(x²−a)x+a\n=x³−ax+a\n=x³−(a−1)x，\n∵(x²−a)x+a的展开式中只含有x³这一项，\n∴a−1=0，\n解得：a=1．\n故答案为：1．'},
1878737:{
 'stem':u'（24-25 七年级下·河南周口·阶段练习）已知x^(5a-3b)×x^(2a+b)×x^(2b)=x^(21)，求(-2^(a))²的值．',
 'analysis':u'本题考查了同底数幂的乘法，利用了同底数幂的乘法，根据同底数幂的乘法，可得同类项，根据同类项是字母相同且相同字母的指数也相同，可得关于a、b的方程，解方程，可得答案．\n解：x^(5a-3b)×x^(2a+b)×x^(2b)=x^(21)\n∵x^(5a-3b+2a+b+2b)=x^(21)，\n∴5a-3b+2a+b+2b=21，\n∴7a=21，\n∴a=3，\n∴(-2^(a))²=(-2³)²=(-8)²=64，\n故答案为：64．\n【IMG:p732818_p35_2.png】'},
2213010:{
 'stem':u'已知关于 x 的不等式组\n5x-3(a-1)>2(x-1) ①\n2x-1≤7 ②\n的所有整数解的和为 7，求 a 的取值范围．\n以下是小明的解法：\n第一步：求 x 的解集　第二步：建立 a 的不等式（组）　第三步：求 a 的取值范围\n解不等式①得：x > (a-3)/2\n解不等式②得：x ≤ 4\n∴此不等式组的解集为：(a-3)/2 < x ≤ 4\n∵所有整数解的和为 7，\n∴这两个整数解一定是 3 和 4，\n∴2 ≤ (a-3)/2 < 3\n∴_____ ≤ a < _____\n(1) 将第三步的答案补全；\n(2) 老师说“小明的想法很好，但是在第二步的分析过程中，只列出了其中一种方案，还不够全面，可以借助数轴分析一下”．请将剩下的方案补全，并求出 a 的取值范围．',
 'answer':u'（1）7，9',
 'analysis':u'【分析】本题主要考查根据不等式组整数解的和求参数取值范围，关键是考虑整数解的所有可能组合情况，通过解不等式组求解．\n【详解】（1）解：解不等式组 2 ≤ (a-3)/2 < 3，\n去分母，得 4 ≤ a-3 < 6，\n解得 7 ≤ a < 9，故答案为：7，9；\n（2）整数解的和为 7，除了 3 和 4 这种组合，还有-2,-1,0,1,2,3,4 这种组合，【IMG:p740292_p17_1.png】如图，\n针对新组合建立不等式，\n此时-3 ≤ (a-3)/2 < -2，\n去分母，得-6 ≤ a-3 < -4，\n移项合并同类项，得-3 ≤ a < -1．'}}
OUT=[2102733,2223440]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _q6err_bak as select * from questions where 0')
    c.execute('delete from _q6err_bak')
    for qid in list(NEW)+OUT:
        c.execute('insert into _q6err_bak select * from questions where id=?',[qid])
    for qid,f in NEW.items():
        c.execute('update questions set stem=?,analysis=? where id=?',[f['stem'],f['analysis'],qid])
        if 'answer' in f: c.execute('update questions set answer=? where id=?',[f['answer'],qid])
        if 'options' in f: c.execute('update questions set options=? where id=?',[f['options'],qid])
        print('修 #%d'%qid)
    for qid in OUT:
        c.execute("update questions set pickable=0,txt_bad='题干为上一题答案残片',txt_reason='279，+图，实为23题答案尾巴' where id=?",[qid])
        print('出池 #%d'%qid)
    c.commit()
    print('done')
