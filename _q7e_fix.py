# -*- coding: utf-8 -*-
"""§154：用户报的 7 道解析错误，逐题回原卷核对后重建。"""
import sys, json, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db

APPLY = '--apply' in sys.argv

NEW = {}

NEW[2147018] = dict(
    stem=u'如图，直线AB和CD交于O点，OD平分∠BOF，OE⊥CD于点O，∠AOC＝30°，则\n∠EOF＝______．\n【IMG:p743283_p53_2.png】',
    answer=u'120°',
    analysis=u'本题考查相交线对顶角性质，角平分线定义，垂直定义，掌握对顶角性质，角平分线定义，垂直定义是解题关键．\n'
             u'根据对顶角性质可得∠BOD＝∠AOC＝30°．根据OD平分∠BOF，可得∠DOF＝∠BOD＝30°，根据OE⊥CD，得出∠EOD＝90°，利用两角和得出∠EOF＝∠EOD＋∠DOF＝120°即可．\n'
             u'解：∵AB、CD相交于点O，\n'
             u'∴∠BOD＝∠AOC＝30°．\n'
             u'∵OD平分∠BOF，\n'
             u'∴∠DOF＝∠BOD＝30°，\n'
             u'∵OE⊥CD，\n'
             u'∴∠EOD＝90°，\n'
             u'∴∠EOF＝∠EOD＋∠DOF＝120°．\n'
             u'故答案为：120°．',
)

NEW[2123908] = dict(
    stem=u'（24-25 七年级·浙江宁波·期末）如图，在一单位长度为1cm的方格纸上，依如所示的规律，设定点A₁、A₂、A₃、A₄、A₅、A₆、A₇、⋯ Aₙ，连接点O、A₁、A₂组成三角形，记为Δ₁，连接O、A₂、A₃组成三角形，记为Δ₂⋯，连O、Aₙ、Aₙ₊₁组成三角形，记为Δₙ（n为正整数），请你推断，当n为50时，Δₙ的面积＝（）cm²\n【IMG:p739315_p23_1.png】',
    options=[u'1275', u'2500', u'1225', u'1250'],
    answer=u'A',
    analysis=u'【分析】根据图形计算发现：第一个三角形的面积是1/2×1×2＝1，第二个三角形的面积是1/2×2×3＝3，第三个图形的面积是1/2×3×4＝6，即第n个图形的面积是1/2 n(n＋1)，即可求得，Δₙ的面积．\n'
             u'【详解】由题意可得规律：第n个图形的面积是1/2 n(n＋1)，\n'
             u'所以当n为50时，\n'
             u'Δₙ的面积＝1/2×50×(50＋1)＝1275．\n'
             u'故选：A．\n'
             u'【点睛】此题主要考查了点的坐标变化规律，通过计算前面几个具体图形的面积发现规律是解题关键．',
)

NEW[2127613] = dict(
    stem=u'对于任意实数，通常用[x]表示不超过x的最大整数，如：[π]＝3，[2]＝2，[-2.1]＝-3，给出如下结论：①[-x]＝-x；②若[x]＝n，则x的取值范围是n≤x<n+1；③当-1<x<1时，[1+x]+[1-x]的值为1或2；④若[x+1/2]＝3且[3-2x]＝-4，则x的取值范围为5/2≤x<7/2．其中正确的结论有（）个',
    options=[u'1', u'2', u'3', u'4'],
    answer=u'B',
    analysis=u'【分析】根据所学知识逐项判断即可．①可举反例；②可根据题意中的规定判断；③当-1<x<0，x＝0，0<x<1时，分类讨论得结论；④根据x的取值范围，求出方程的解后判断．\n'
             u'【详解】解：①、因为[x]表示不大于x的最大整数，\n'
             u'∴当x＝-π时，-x＝π\n'
             u'[-x]＝[π]＝3≠π\n'
             u'∴①不正确；\n'
             u'②、若[x]＝n，则x的取值范围是n≤x<n+1，故②是正确的；\n'
             u'③、当-1<x<0时，[1+x]+[1-x]＝0+1＝1，\n'
             u'当x＝0时，[1+x]+[1-x]＝1+1＝2，\n'
             u'当0<x<1时，[1+x]+[1-x]＝1+0＝1，综上③是正确的；\n'
             u'④、∵[x+1/2]＝3，\n'
             u'∴3≤x+1/2<4，\n'
             u'解得：5/2≤x<7/2．\n'
             u'∵[3-2x]＝-4\n'
             u'∴-4≤3-2x<-3，\n'
             u'解得：3≤x<7/2\n'
             u'∴x的取值范围为3≤x<7/2\n'
             u'故④是错误的．\n'
             u'故正确的是：②③，共两个．\n'
             u'故选：B．\n'
             u'【点睛】本题考查了不等式组．题目难度较大．理解题意和学会分类讨论是解决本题的关键．',
)

NEW[2138433] = dict(
    stem=u'如图，OC平分∠AOB，OD、OE三等分∠AOB，已知∠COE＝15°，求∠AOB的度数．\n【IMG:p741432_p11_2.png】',
    answer=u'90°',
    analysis=u'本题考查了角平分线及三等分线的定义，角的和差，由角平分线及三等分线的定义可得∠COE＝∠AOE－∠AOC＝2/3∠AOB－1/2∠AOB＝1/6∠AOB＝15°，据此即可求解，掌握角平分线及三等分线的定义是解题的关键．\n'
             u'解：∵OC平分∠AOB，\n'
             u'∴∠AOC＝1/2∠AOB，\n'
             u'又∵OD、OE三等分∠AOB，\n'
             u'∴∠AOD＝∠DOE＝∠EOB＝1/3∠AOB，\n'
             u'∴∠AOE＝2/3∠AOB，\n'
             u'∴∠COE＝∠AOE－∠AOC＝2/3∠AOB－1/2∠AOB＝1/6∠AOB＝15°，\n'
             u'∴∠AOB＝90°．',
)

NEW[2127308] = dict(
    stem=u'（24-25 七年级下·江苏泰州·阶段练习）【概念学习】\n'
         u'一个含有多个字母的代数式中，任意交换其中两个字母的位置，当字母的取值均不相等，且都不为0时，代数式的值不变，这样的式子叫作对称式．\n'
         u'【特例感知】\n'
         u'代数式m＋n＋p中任意两个字母交换位置，可得到代数式n＋m＋p，p＋n＋m，m＋p＋n，因为n＋m＋p＝p＋n＋m＝m＋p＋n，所以m＋n＋p是对称式．而交换式子m－n中字母m，n的位置，得到代数式n－m，因为m－n≠n－m，所以m－n不是对称式．\n'
         u'【问题解决】阅读以上材料，解答下面的问题：\n'
         u'(1)下列代数式中是对称式的有_____（填序号）\n'
         u'①2^(m)·2^(n)·2^(p)；②m²＋n²；③m²－n²；④(m－n)²\n'
         u'(2)直接写出一个系数为－2，只含有字母a，b且次数为4的单项式，使该单项式是对称式；\n'
         u'(3)若关于m，n的代数式k(m－n)²＋km²－n²为对称式，求k的值；\n'
         u'(4)在（3）的条件下，已知上述对称式k(m－n)²＋km²－n²＝－10，且mn＝1，求(m－n)²的值．',
    images=[],
    answer=u'(1)①②④\n(2)－2a²b²\n(3)－1\n(4)4',
    analysis=u'【分析】本题是新定义问题，主要考查的是整式的运算和完全平方公式的知识，掌握以上知识是解题的关键；\n'
             u'（1）根据对称式的含义即可做出判断；\n'
             u'（2）根据对称式的含义即可求解；\n'
             u'（3）根据对称式的含义即可求解；\n'
             u'（4）由（2）k＝－1可得(m－n)²＋m²＋n²＝10，再根据mn＝1，通过m²＋n²－2mn＝(m－n)²，即可求解得到(m－n)²的值；\n'
             u'【详解】（1）解：①2^(m)·2^(n)·2^(p)，\n'
             u'∵2^(m)×2^(n)×2^(p)＝2^(m)×2^(p)×2^(n)＝2^(p)×2^(m)×2^(n)，\n'
             u'∴2^(m)·2^(n)·2^(p)是对称式；\n'
             u'②m²＋n²，\n'
             u'∵m²＋n²＝n²＋m²，\n'
             u'∴m²＋n²是对称式；\n'
             u'③m²－n²，\n'
             u'∵m²－n²≠n²－m²，\n'
             u'∴m²－n²不是对称式；\n'
             u'④(m－n)²，\n'
             u'∵(m－n)²＝(n－m)²，\n'
             u'∴(m－n)²是对称式；\n'
             u'综上所述：对称式有①②④，\n'
             u'故答案为：①②④；\n'
             u'（2）解：由题意得：－2a²b²＝－2b²a²，\n'
             u'故－2a²b²是对称式；\n'
             u'（3）解：∵k(m－n)²＋km²－n²是对称式，\n'
             u'∴k(m－n)²＋km²－n²＝k(n－m)²＋kn²－m²，m≠n，\n'
             u'即km²－n²＝kn²－m²，\n'
             u'解得：k＝－1，\n'
             u'故答案为：－1；\n'
             u'（4）解：由（2）得k＝－1，即k(m－n)²＋km²－n²＝－10可化简为：－(m－n)²－m²－n²＝－10，\n'
             u'即(m－n)²＋m²＋n²＝10，\n'
             u'∵mn＝1，\n'
             u'∴(m－n)²＋m²＋n²－2mn＝10－2，\n'
             u'∴(m－n)²＋(m－n)²＝8，\n'
             u'解得：(m－n)²＝4；',
)

NEW[2257184] = dict(
    qtype=u'choice',
    stem=u'1/3与绝对值等于2/3的数的和等于（　）',
    options=[u'1/3', u'1', u'-1', u'-1/3 和 1'],
    answer=u'D',
    analysis=u'【分析】先求出绝对值是2/3的数，再求1/3与绝对值等于2/3的数的和．\n'
             u'【解答】解：设绝对值等于2/3的数为a，则有|a|＝2/3，所以a＝±2/3．\n'
             u'当a＝2/3时，1/3＋2/3＝1；\n'
             u'当a＝-2/3时，1/3＋（-2/3）＝-1/3．\n'
             u'故选：D．\n'
             u'【点评】注意已知一个数的绝对值要求这个数，有两种情况，因为互为相反数的两个数的绝对值相等．',
)

NEW[1274362] = dict(
    stem=u'（2020·内蒙古固阳初二期末）函数y＝√(x+2)/(x-1)中，自变量x的取值范围是__________．',
    answer=u'x≥-2且x≠1',
    analysis=u'解：由题意可得\n'
             u'x＋2≥0且x－1≠0\n'
             u'解得：x≥-2且x≠1\n'
             u'故答案为：x≥-2且x≠1．',
)


def main():
    with app.app.test_request_context('/'):
        with db.db() as c:
            c.execute('PRAGMA busy_timeout=900000')
            total = 0
            if APPLY:
                c.execute('create table if not exists _q7err3_bak as select * from questions where 0')
                for qid in NEW:
                    c.execute('insert into _q7err3_bak select * from questions where id=? and id not in (select id from _q7err3_bak)', (qid,))
                c.commit()
                print('已备份 %d 行到 _q7err3_bak' % c.execute('select count(*) from _q7err3_bak').fetchone()[0])
            for qid, d in sorted(NEW.items()):
                r = c.execute('select id,resource_id,seq,qtype,stem,options,answer,analysis,images from questions where id=?', (qid,)).fetchone()
                if not r:
                    print('#' + str(qid), '不在库，跳过')
                    continue
                print('=' * 96)
                print('#%d rid=%d seq=%d 旧qtype=%s' % (r[0], r[1], r[2], r[3]))
                newstem = d.get('stem', r[4])
                newanl = d.get('analysis', r[7])
                newans = d.get('answer', r[6])
                newopts = d.get('options', json.loads(r[5] or '[]'))
                newqtype = d.get('qtype', r[3])
                newimgs = d.get('images', json.loads(r[8] or '[]'))
                for fn in newimgs:
                    fp = os.path.join(r'E:\jin\netclass\data\media', str(r[1]), fn)
                    if not os.path.isfile(fp):
                        print('  !! 图缺失', fn)
                print('  stem:', newstem.replace('\n', ' ⏎ ')[:260])
                print('  opts:', newopts)
                print('  ans :', newans.replace('\n', ' ⏎ ')[:120])
                print('  anl :', newanl.replace('\n', ' ⏎ ')[:200])
                hs = app.render_q(newstem, r[1], opt=False)
                ha = app.render_q(newanl, r[1], opt=False)
                print('  render stem: img=%d table=%d imgbad=%d' % (hs.count('<img'), hs.count('table'), len(app.IMGBAD_RE.findall(hs))))
                print('  render anl : img=%d table=%d imgbad=%d' % (ha.count('<img'), ha.count('table'), len(app.IMGBAD_RE.findall(ha))))
                if APPLY:
                    c.execute('''update questions set stem=?,options=?,answer=?,analysis=?,qtype=?,images=? where id=?''',
                              (newstem, json.dumps(newopts, ensure_ascii=False), newans, newanl,
                               newqtype, json.dumps(newimgs, ensure_ascii=False), qid))
                    total += 1
            if APPLY:
                c.commit()
                print('\n已提交 %d 题，备份 _q7err3_bak = %d 行' % (total, c.execute('select count(*) from _q7err3_bak').fetchone()[0]))


if __name__ == '__main__':
    main()
