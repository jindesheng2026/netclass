# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db

BAK = '_q6err4_bak'
APPLY = '--apply' in sys.argv

NEW = {}

NEW[1946009] = dict(
    stem=u'已知 m＝√3+1，n＝√3-1，求代数式 m²+mn 的值．',
    answer=u'6+2√3',
    analysis=u'本题考查了二次根式的化简求值，解题的关键是对代数式进行因式分解后再代入计算．\n'
             u'解：m²+mn＝m(m+n)，\n'
             u'∵m＝√3+1，n＝√3-1，∴m+n＝(√3+1)+(√3-1)＝2√3，\n'
             u'∴原式＝(√3+1)·2√3＝2√3·√3+2√3＝6+2√3．')

NEW[1873596] = dict(
    stem=u'（24-25 七年级下·河北邢台·阶段练习）若 (1)/(2)x+□＝0 是二元一次方程，则“W”可以是（　　）',
    options=json.dumps([u'2', u'(1)/(4)x', u'(1)/(4)y', u'(1)/(4)xy'], ensure_ascii=False))

NEW[1850643] = dict(
    stem=u'如果单项式 ﹣xy^(b) 与 (1)/(2)x^(a)y^(3) 是同类项，那么关于 x 的方程 ax+b＝0 的解为（　　）',
    analysis=u'本题考查同类项的定义与一元一次方程的解法．\n'
             u'∵单项式 ﹣xy^(b) 与 (1)/(2)x^(a)y^(3) 是同类项，∴x 的指数相同、y 的指数相同，即 a＝1，b＝3．\n'
             u'∴关于 x 的方程 ax+b＝0 为 x+3＝0，解得 x＝﹣3．\n'
             u'故选：D．')

NEW[2153349] = dict(
    options=json.dumps([u'- 【IMG:p741690_019.png】', u'【IMG:p741690_020.png】',
                        u'- 【IMG:p741690_021.png】', u'【IMG:p741690_022.png】'], ensure_ascii=False))

NEW[2133733] = dict(
    stem=u'已知关于 x、y 的方程组 {2x+y＝5，ax+3y＝-1} 与 {x-y＝1，4x+by＝11} 有相同的解，则 a 和 b 的值为__________．',
    analysis=u'本题考查的是同解方程组，熟练的利用同解方程组是含义建立新的方程组是解本题的关键．\n'
             u'由条件方程组的含义可得 {2x+y＝5①，x-y＝1②}，可得 {x＝2，y＝1}，再代入建立方程组 {2a+3＝-1，4×2+b＝11}，即可得到答案．\n'
             u'解：∵关于 x，y 的方程组 {2x+y＝5，ax+3y＝-1} 和 {x-y＝1，4x+by＝11} 的解相同，\n'
             u'∴{2x+y＝5①，x-y＝1②}，\n'
             u'①+②得：3x＝6，解得：x＝2，\n'
             u'把 x＝2 代入②得：y＝1，\n'
             u'∴{x＝2，y＝1}，\n'
             u'∴{2a+3＝-1，4×2+b＝11}，\n'
             u'解得 a＝-2，b＝3．故答案为：-2，3．')

NEW[2132140] = dict(
    stem=u'把下列各数的序号填入它所属的集合内：\n'
         u'①5.2 ②0 ③(π)/(2) ④(22)/(7) ⑤+(-4) ⑥-|-(2+1/3)| ⑦-(-3) ⑧0.25555… ⑨-0.030030003… ⑩-1^(2)\n'
         u'分数集合：{________________________}；\n'
         u'非负整数集合：{________________________}，\n'
         u'有理数集合：{________________________}；\n'
         u'正数集合：{________________________}．',
    analysis=u'本题考查了有理数的分类，绝对值，化简多重符号，乘方，掌握相关运算法则以及定义是解题关键．先化简各数，再利用有理数的定义及分类解答即可．\n'
             u'解：+(-4)＝-4，-|-(2+1/3)|＝-7/3，-(-3)＝3，-1^(2)＝-1，\n'
             u'分数集合：{①④⑥⑧}；\n'
             u'非负整数集合：{②⑦}，\n'
             u'有理数集合：{①②④⑤⑥⑦⑧⑩}；\n'
             u'正数集合：{①③④⑦⑧}．')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
    for qid, d in NEW.items():
        old = c.execute('select id,stem,options,answer,analysis from questions where id=?', (qid,)).fetchone()
        print('\n' + '=' * 74)
        print('#%d' % qid)
        for k in ('stem', 'options', 'answer', 'analysis'):
            if k in d:
                o = old[{'stem': 1, 'options': 2, 'answer': 3, 'analysis': 4}[k]]
                print('  [%s] 旧: %s' % (k, (o or '').replace('\n', ' ⏎ ')[:150]))
                print('  [%s] 新: %s' % (k, d[k].replace('\n', ' ⏎ ')[:150]))
        if APPLY:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
            sets, vals = [], []
            for k, v in d.items():
                sets.append('%s=?' % k); vals.append(v)
            vals.append(qid)
            c.execute('update questions set %s where id=?' % ','.join(sets), vals)
    if APPLY:
        c.commit()
        print('\n[apply] 修 %d 题，备份 %s 共 %d 行' % (len(NEW), BAK, c.execute('select count(*) from %s' % BAK).fetchone()[0]))
    else:
        print('\n[dry] 未写库')
