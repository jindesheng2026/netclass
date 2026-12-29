# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
APPLY = "--apply" in sys.argv

NEW = {}

NEW[2084357] = dict(
stem=u"（23-24 七年级下·河南周口·期中）若规定符号 【IMG:q2084357_def.png】 的意义是：【IMG:q2084357_def.png】＝ad−bc，则当 x^(3)+5x+6＝0 时，【IMG:q2084357_expr.png】 的值为______．",
answer=u"−8",
analysis=u"【分析】本题主要考查多项式的乘法和代数式的求值．根据定义的新运算的运算法则，得出【IMG:q2084357_expr.png】的值，然后进行化简，最后再整体代入即可求值．\n【详解】解：【IMG:q2084357_expr.png】＝x^(2)(x−3)−(x+2)(1−3x)\n＝x^(3)−3x^(2)−(−3x^(2)−5x+2)\n＝x^(3)−3x^(2)+3x^(2)+5x−2\n＝x^(3)+5x−2，\n∵x^(3)+5x+6＝0，\n∴x^(3)+5x＝−6，\n∴原式＝−6−2＝−8．\n故答案为：−8．",
images=u'["q2084357_def.png", "q2084357_expr.png"]')

NEW[2147843] = dict(
stem=u"【变式 15-3】下面是对整式 x^(3)+y^(3) 因式分解的部分过程．\n解：原式＝x^(3)+x^(2)y−x^(2)y+y^(3)（第一步）\n＝（x^(3)+x^(2)y）−（x^(2)y−y^(3)）（第二步）\n＝x^(2)(x+y)−y(x^(2)−y^(2))（第三步）\n＝______．（第四步）\n＝______．（第五步）\n阅读以上解题过程，解答下列问题：\n(1)在上述的因式分解过程中，用到因式分解的方法有______．（至少写出两种方法）\n(2)在横线上继续完成对本题的因式分解．\n(3)请你尝试用以上方法对整式 8x^(3)−1 进行因式分解．",
answer=u"(1)提公因式法，公式法，分组分解法；(2)见解析；(3)(2x−1)(4x^(2)+2x+1)",
analysis=u"【分析】本题主要考查了分解因式，熟知分解因式的方法是解题的关键．\n（1）根据所给因式分解过程即可得到答案；\n（2）先利用平方差公式把第二次式子分解因式，再利用提公因式法分解因式即可；\n（3）先把原式变形为 (2x)^(3)−(2x)^(2)+(2x)^(2)−1，再分组得到 [(2x)^(3)−(2x)^(2)]+[(2x)^(2)−1]，据此分解因式即可．\n【详解】（1）解：第二步用了分组分解法，第三步用了提公因式法，第四步运用公式法；\n（2）解：原式＝x^(2)(x+y)−y(x+y)(x−y)（第四步）\n＝(x+y)(x^(2)−xy+y^(2))（第五步）\n（3）解：8x^(3)−1\n＝(2x)^(3)−1\n＝(2x)^(3)−(2x)^(2)+(2x)^(2)−1\n＝[(2x)^(3)−(2x)^(2)]+[(2x)^(2)−1]\n＝(2x)^(2)(2x−1)+(2x+1)(2x−1)\n＝(2x−1)[(2x)^(2)+2x+1]\n＝(2x−1)(4x^(2)+2x+1)．",
images=u"[]")

NEW[2147194] = dict(
stem=u"(−1/2025)^(0)＝（　　）",
answer=u"B",
options=u'["0", "1", "-2025", "1/2025"]',
analysis=u"【分析】本题考查了零次幂的运算，根据 a^(0)＝1（a≠0）进行计算，即可作答．\n【详解】解：(−1/2025)^(0)＝1，\n故选：B",
images=u"[]")

NEW[2145091] = dict(
stem=u"已知|m|＝4，|n|＝1，且|m−n|＝n−m，则 5m−3n＝______．",
answer=u"-17或-23")

NEW[1648137] = dict(
stem=u"【变式1-1】（吴江区期中）若|x|＝﹣（﹣8），则 x＝______．",
analysis=u"【分析】根据绝对值的性质解答可得．\n【解答】解：∵|x|＝﹣（﹣8），\n∴x＝±8．\n故答案为：±8．\n【点评】本题主要考查绝对值，掌握绝对值的性质是解题的关键．")

OUT_IDS = [2114407]

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("create table if not exists _q6err5_bak as select * from questions where 0")
    c.execute("create table if not exists _q6out5_bak as select * from questions where 0")
    for qid in list(NEW.keys()) + OUT_IDS:
        c.execute("insert into _q6err5_bak select * from questions where id=? and id not in (select id from _q6err5_bak)", (qid,))
    if APPLY:
        for qid, d in NEW.items():
            cols, vals = [], []
            for k, v in d.items():
                cols.append(k); vals.append(v)
            c.execute("update questions set %s where id=?" % ", ".join("%s=?" % x for x in cols), vals + [qid])
        for qid in OUT_IDS:
            c.execute("insert into _q6out5_bak select * from questions where id=? and id not in (select id from _q6out5_bak)", (qid,))
            c.execute("update questions set pickable=0 where id=?", (qid,))
        c.commit()
        print("[apply] 修 %d 题，出池 %d 题" % (len(NEW), len(OUT_IDS)))
        print("备份 _q6err5_bak=%d  _q6out5_bak=%d" % (
            c.execute("select count(*) from _q6err5_bak").fetchone()[0],
            c.execute("select count(*) from _q6out5_bak").fetchone()[0]))
        print("池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    else:
        print("[dry] 待修 %d，待出池 %d" % (len(NEW), len(OUT_IDS)))
