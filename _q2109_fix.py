# -*- coding: utf-8 -*-
"""#2109740 stem 尾混卷名 + answer 是题干 + analysis 重复断头与版权声明
   #2145111 上标丢失"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_q2109_bak'

NEW_2109740_STEM = (
u'【初步感知】\n'
u'（1）如图 1，已知△ABC 为等边三角形，点 D 为边 BC 上一动点（点 D 不与点 B，点 C 重合）．以 AD 为边向右侧作等边△ADE，连接 CE．\n'
u'求证：△ABD≌△ACE；\n'
u'【IMG:p742728_p6_1.png】\n'
u'【类比探究】\n'
u'（2）如图 2，若点 D 在边 BC 的延长线上，随着动点 D 的运动位置不同，猜想并证明：①AB 与 CE 的位置关系为：______；②线段 EC、AC、CD 之间的数量关系为：______；\n'
u'【拓展应用】\n'
u'（3）如图 3，在等边△ABC 中，AB＝3，点 P 是边 AC 上一定点且 AP＝1，若点 D 为射线 BC 上动点，以 DP 为边向右侧作等边△DPE，连接 CE、BE．请问：PE+BE 是否有最小值？若有，请直接写出其最小值；若没有，请说明理由．'
)

NEW_2109740_ANS = (
u'（1）证明：∵△ABC 和△ADE 是等边三角形，∴AB＝AC，AD＝AE，∠BAC＝∠DAE＝60°，'
u'∵∠BAC＝∠DAE，∴∠BAC﹣∠DAC＝∠DAE﹣∠DAC，即∠BAD＝∠CAE，'
u'在△ABD 和△ACE 中，AB＝AC，∠BAD＝∠CAE，AD＝AE，∴△ABD≌△ACE（SAS）．\n'
u'（2）①平行；②EC＝AC+CD．\n'
u'（3）有最小值，最小值为 5．'
)

NEW_2109740_ANL = (
u'【分析】\n'
u'（1）由△ABC 和△ADE 是等边三角形，推出 AB＝AC，AD＝AE，∠BAC＝∠DAE＝60°，又因为∠BAC＝∠DAE，则∠BAC﹣∠DAC＝∠DAE﹣∠DAC，即∠BAD＝∠CAE，利用 SAS 证明△ABD≌△ACE 即可；\n'
u'（2）由（1）得△ABD≌△ACE（SAS），得出∠B＝∠ACE＝60°，CE＝BD，则∠BAC＝∠ACE，则 AB∥CE，因为 CE＝BD，AC＝BC，则 CE＝BD＝BC+CD＝AC+CD；\n'
u'（3）在 AC 上截取 DM＝PC，连接 EM，易证△EPC≌△EDM（SAS），则 EC＝EM，∠CEM＝∠PED＝60°，得出△CEM 是等边三角形，则∠CED＝60°，即点 E 在∠ACD 角平分线上运动，作点 P 关于 CE 对称点 P′，连接 BP′与 CE 交于点 C，此时点 E 与点 C 重合，则 BE+PE≥BC+PC＝5．\n\n'
u'【解答】\n'
u'（1）证明：∵△ABC 和△ADE 是等边三角形，\n'
u'∴AB＝AC，AD＝AE，\n'
u'∠BAC＝∠DAE＝60°，\n'
u'∵∠BAC＝∠DAE，\n'
u'∴∠BAC﹣∠DAC＝∠DAE﹣∠DAC\n'
u'即∠BAD＝∠CAE\n'
u'在△ABD 和△ACE 中，\n'
u'AB＝AC，∠BAD＝∠CAE，AD＝AE，\n'
u'∴△ABD≌△ACE（SAS）；\n'
u'（2）平行，EC＝AC+CD，\n'
u'由（1）得△ABD≌△ACE（SAS），\n'
u'∴∠B＝∠ACE＝60°，CE＝BD，\n'
u'∴∠BAC＝∠ACE，\n'
u'∴AB∥CE，\n'
u'∵CE＝BD，AC＝BC，\n'
u'∴CE＝BD＝BC+CD＝AC+CD；\n'
u'（3）有最小值，\n'
u'在 AC 上截取 PC＝DM，连接 EM，\n'
u'在△EPC 和△EDM 中，PE＝ED，∠EPC＝∠EDM，PC＝DM，\n'
u'△EPC≌△EDM（SAS），\n'
u'∴EC＝EM，∠CEM＝∠PED＝60°，\n'
u'∴△CEM 是等边三角形，\n'
u'∴∠CED＝60°，\n'
u'即点 E 在∠ACD 角平分线上运动，\n'
u'作点 P 关于 CE 对称点 P′，\n'
u'连接 BP′与 CE 交于点 C，\n'
u'此时点 E 与点 C 重合，\n'
u'BE+PE≥BC+PC＝5，\n'
u'∴最小值为 5．\n\n'
u'【点评】本题考查三角形综合，全等三角形的判定，掌握相关知识是解题的关键．'
)

NEW_2145111_STEM = u'已知 x − y ＝ 2，则 2^(x) ÷ 2^(y) ＝ ______．'

NEW_2145111_ANL = (
u'【分析】根据同底数幂的除法法则对 2^(x) ÷ 2^(y) 进行变形，代入 x − y ＝ 2 求解即可．\n'
u'【详解】解：2^(x) ÷ 2^(y) ＝ 2^(x−y) ＝ 2^(2) ＝ 4，\n'
u'故答案为：4．\n'
u'【点睛】本题考查了同底数幂的除法法则，a^(m) ÷ a^(n) ＝ a^(m−n)，熟练掌握运算法则是解题的关键．'
)

TASKS = [
    (2109740, {'stem': NEW_2109740_STEM, 'answer': NEW_2109740_ANS, 'analysis': NEW_2109740_ANL}),
    (2145111, {'stem': NEW_2145111_STEM, 'analysis': NEW_2145111_ANL}),
]

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid, K in TASKS:
        cur = c.execute('select stem,answer,analysis from questions where id=?', (qid,)).fetchone()
        print('=' * 80)
        print('#%s' % qid)
        for k, v in K.items():
            old = tuple(cur)[{'stem': 0, 'answer': 1, 'analysis': 2}[k]]
            print('\n[%s] 旧 %d 字 → 新 %d 字' % (k, len(old or ''), len(v)))
            print('  旧:', (old or '').replace('\n', ' ⏎ ')[:150])
            print('  新:', v.replace('\n', ' ⏎ ')[:150])

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for qid, K in TASKS:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
            for k, v in K.items():
                c.execute('update questions set %s=? where id=?' % k, (v, qid))
        c.commit()
        print('\n[apply] 备份 %s' % BAK)
        for qid, K in TASKS:
            r = c.execute('select id,stem,answer,analysis,images,has_answer from questions where id=?', (qid,)).fetchone()
            t = tuple(r)
            print('#%s stem %d 字 / answer %d 字 / analysis %d 字 / images %s / has_answer %s'
                  % (t[0], len(t[1] or ''), len(t[2] or ''), len(t[3] or ''), t[4], t[5]))
    else:
        print('\n[dry]')
