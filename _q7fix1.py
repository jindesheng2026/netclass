# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db

U = [
 # 1) #2152498 水位题：截掉吞入的第 11 题，answer 修 0.1
 (2152498, u"""某条河某星期周一至周日的水位变化量(单位:m)分别为+0.1,+0.4,-0.25,-0.1,+0.05,+0.25,-0.1,其中正数表示当天水位比前一天上升了,且上周日的水位是 50 m.
(1)水位哪天最高,哪天最低,分别为多少?
(2)与上周日相比,本周日的水位是上升了还是下降了?上升(下降)了多少?""",
  u'[]',
  u"""解:(1)周二水位最高,周一水位最低,分别为 50.5m 和 50.1m.
(2)0.1+0.4-0.25-0.1+0.05+0.25-0.1=0.35(m),
因此,与上周日相比,本周日的水位上升了,上升了 0.35m.""",
  u'',
  u'[]',
  None),
 # 2) #2107975 辗转：题干字符全丢
 (2107975,
  u"""如图，在Rt△ABC中，∠B=90°，根据尺规作图的痕迹作射线AF交边BC于点G，若BG=1，AC=4，则△ACG的面积为（　）
【IMG:p741543_p3_3.png】""",
  u'["2", "4", "8", "10"]',
  u'A',
  u"""此题考查了尺规作角平分线，角平分线的性质．熟练掌握角平分线的性质是解题的关键；首先根据角平分线的性质得到GH=BG=1，然后三角形面积公式求解即可．
解：由作图痕迹得AG平分∠BAC，∠B=90°，
过G点作GH⊥AC于H点，
∴GH=BG=1，
∵AC=4，
∴△ACG的面积=1/2×AC×GH=1/2×4×1=2．
故选：A．""",
  u'["p741543_p3_3.png"]',
  u'choice'),
 # 3) #2131804 选项全丢
 (2131804,
  u'已知在同一平面内有三条不同的直线a，b，c，下列说法错误的是（　）',
  u'["如果a∥b，a⊥c，那么b⊥c", "如果a∥b，a∥c，那么b∥c", "如果a⊥b，a⊥c，那么b⊥c", "如果a⊥b，a⊥c，那么b∥c"]',
  u'C',
  u"""根据平行公理的推论进行分析判断即可．
解：A．如果a∥b，a⊥c，那么b⊥c，故A正确，不符合题意；
B．如果a∥b，a∥c，那么b∥c，故B正确，不符合题意；
C．如果a⊥b，a⊥c，那么b∥c，而不是b⊥c，故C错误，符合题意；
D．如果a⊥b，a⊥c，那么b∥c，故D正确，不符合题意．
故选：C．
本题主要考查了平行公理及推理，解题关键在于掌握“如果两条直线都和第三条直线平行，那么这两条直线平行”和“垂直于同一条直线的两直线平行”．""",
  u'[]',
  u'choice'),
 # 4) #1865152 上标拍平 + 解析吞第 12 题
 (1865152,
  u'若 3mx^(|2m-1|) − 7 ≥ 9 是关于 x 的一元一次不等式，则 m = ______．',
  u'[]',
  u'1',
  u"""本题考查一元一次不等式的定义，根据一元一次不等式的定义可得|2m-1|=1且m≠0，据此求解即可，掌握一元一次不等式的定义是解题的关键．
解：∵3mx^(|2m-1|)−7≥9是关于x的一元一次不等式，
∴|2m-1|=1且m≠0，
解得m=1，
故答案为：1．""",
  u'[]',
  u'fill'),
 # 5) #2257041 题干/答案/解析全乱
 (2257041,
  u'化简：x − (−2x − 5) = __________．',
  u'[]',
  u'3x + 5',
  u"""解：x − (−2x − 5) = x + 2x + 5 = 3x + 5
故答案为：3x + 5．""",
  u'[]',
  u'fill'),
 # 7) #1784843 全公式图 → 全文本
 (1784843,
  u"""（2021·上海·八年级期中）若关于x的方程 ax²+bx+c=0(a≠0) 满足 a−b+c=0，称此方程为“月亮”方程．已知方程 a²x²−1999ax+1=0(a≠0) 是“月亮”方程，求 a²+1999a+(1999a)/(a²+1) 的值为（　）""",
  u'["0", "2", "1", "−2"]',
  u'D',
  u"""根据“月亮”方程的定义得出 a²+1999a+1=0，变形为 a²+1999a=−1、a²+1=−1999a 代入计算即可．
解：∵方程 a²x²−1999ax+1=0(a≠0) 是“月亮”方程，
∴a²+1999a+1=0
∴a²+1999a=−1，a²+1=−1999a
a²+1999a+(1999a)/(a²+1)=a²+1999a+(1999a)/(−1999a)=−1+(−1)=−2
故选：D．
本题考查了一元二次方程的解：能使一元二次方程左右两边都相等的未知数的值是一元二次方程的解．""",
  u'[]',
  u'choice'),
]

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _q7err2_bak as select * from questions where 0')
    c.execute('delete from _q7err2_bak')
    for qid, *_ in U:
        c.execute('insert into _q7err2_bak select * from questions where id=?', [qid])
    # 6) #2147245 只截尾
    r = c.execute("select stem from questions where id=2147245").fetchone()
    s = r[0]
    cut = s.find(u'三、解答题')
    new_s = s[:cut].rstrip(u'\n ') if cut > 0 else s
    c.execute('update questions set stem=? where id=2147245', [new_s])

    for qid, stem, opts, ans, anl, imgs, qtype in U:
        q = 'update questions set stem=?,options=?,answer=?,analysis=?,images=?'
        vals = [stem, opts, ans, anl, imgs]
        if qtype:
            q += ',qtype=?'
            vals.append(qtype)
        q += ' where id=?'
        vals.append(qid)
        c.execute(q, vals)
    c.commit()
    print('done')
    for qid in [2152498, 2107975, 2131804, 1865152, 2257041, 2147245, 1784843]:
        r = c.execute("select id,length(stem),length(options),length(answer),length(analysis),images,qtype,pickable from questions where id=?", [qid]).fetchone()
        print(tuple(r))
