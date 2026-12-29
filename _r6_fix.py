# -*- coding: utf-8 -*-
"""五题：#2108654(出池) / #1644948 / #2126685 / #1872969 / #2134696"""
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db

APPLY = "--apply" in sys.argv
N = "\u3000"

OUT = {2108654: "答案卷切题残片（题干只剩「−500．真题 试卷」，答案落在「C．」）；正卷 rid742091 已存在，本题出池"}

FIX = {
    1644948: dict(
        stem=("（2023·全国·九年级专题练习）定义运算：当 a≤b 且 a≠0 时，a∗b=a^b；当 a>b 且 b≠0 时，a∗b=b^a．"
              "则 (2∗1)∗((−3)∗3)=" + N + "．"),
        analysis=("根据新定义的运算法则，进行计算即可．\n"
                  "解：2>1，故 2∗1=1^2=1；−3≤3，故 (−3)∗3=(−3)^3=−27；\n"
                  "又 1>−27，故 (2∗1)∗((−3)∗3)=1∗(−27)=(−27)^1=−27。\n"
                  "本题考查定义新运算．理解并掌握新运算法则，是解题的关键。"),
    ),
    2126685: dict(
        stem=("（21-22 八年级下·福建漳州·期中）阅读下列解题过程：已知 x/(x²+1)=1/2，求 x²/(x⁴+1) 的值。\n"
              "解：由 x/(x²+1)=1/2，知 x≠0，所以 (x²+1)/x=2，即 x+1/x=2，\n"
              "∴ x²/(x⁴+1) = 1/(x²+1/x²) = 1/[(x+1/x)²−2] = 1/(2²−2) = 1/2。\n"
              "以上解法中先将已知等式的两边“取倒数”，然后求出待求式子倒数的值，我们把这种解法叫做“倒数法”，"
              "请你利用“倒数法”解决下面问题：\n"
              "(1) 已知 x/(x²+1)=1/3，求 x²/(x⁴+1) 的值；\n"
              "(2) 已知 x/(x²−x+1)=1/4，求 x²/(x⁴−2x²+1) 的值；\n"
              "(3) 已知 xy/(x+y)=2，yz/(y+z)=4/3，zx/(z+x)=4/3，求 xyz/(xy+yz+zx) 的值．"),
        answer="(1) 1/7；(2) 1/21；(3) 1",
        analysis=("（1）由 x/(x²+1)=1/3 得 x+1/x=3，x²+1/x²=3²−2=7，故 x²/(x⁴+1)=1/7。\n"
                  "（2）由 x/(x²−x+1)=1/4 得 x+1/x=5，x²+1/x²=5²−2=23，"
                  "故 x⁴−2x²+1=x²(x²+1/x²−2)=21x²，x²/(x⁴−2x²+1)=1/21。\n"
                  "（3）三式分别取倒数：1/x+1/y=1/2，1/y+1/z=3/4，1/z+1/x=3/4，"
                  "三式相加得 2(1/x+1/y+1/z)=2，即 1/x+1/y+1/z=1，"
                  "故 xyz/(xy+yz+zx)=1/(1/x+1/y+1/z)=1。"),
    ),
    1872969: dict(
        stem=("（2023·河北·统考模拟预测）已知一个三角形的第一条边长为 3a+b，第二条边长为 2a−b．\n"
              "（1）求第三条边长 m 的取值范围；（用含 a，b 的式子表示）\n"
              "（2）若 a，b 满足 |a−5|+(b−2)²=0，第三条边长 m 为整数，求这个三角形周长的最大值．"),
        answer="(1) a+2b<m<5a；(2) 49",
        analysis=("（1）根据三角形三边关系定理即可得出结论。\n"
                  "解：∵三角形的第一条边长为 3a+b，第二条边长为 2a−b，\n"
                  "∴第三条边长 m 的取值范围是 (3a+b)−(2a−b)<m<(3a+b)+(2a−b)，即 a+2b<m<5a。\n"
                  "（2）∵|a−5|+(b−2)²=0，∴a−5=0，b−2=0，∴a=5，b=2，\n"
                  "∴5+2×2<m<5×5，即 9<m<25，\n"
                  "三角形周长为 (3a+b)+(2a−b)+m=5a+m=25+m，\n"
                  "∵m 为整数，∴m 最大取 24，此时周长最大值为 25+24=49。"),
    ),
    2134696: dict(
        stem=("如果关于 x，y 的单项式 2mx³y^b 与 −5nx^(2a−3)y 的和仍是单项式．\n"
              "（1）求 a 和 b 的值．\n"
              "（2）求 (7a−22)^(2022) 的值．"),
        answer="(1) a=3，b=1；(2) 1",
        analysis=("【分析】（1）根据同类项的定义，得出关于 a、b 的方程，然后求出 a、b 的值即可；"
                  "（2）把 a 的值代入计算即可。\n"
                  "【解答】解；（1）由题意可得：2a−3=3，b=1，∴a=3，b=1；\n"
                  "（2）当 a=3 时，(7a−22)^(2022)=(7×3−22)^(2022)=(21−22)^(2022)=(−1)^(2022)=1。\n"
                  "【点评】本题考查了同类项和合并同类项法则的应用，关键是能根据题意求出 a、b 的值。"),
    ),
}

for qid in OUT:
    r = db.q1("select seq,stem,answer from questions where id=?", (qid,))
    print("\n#%s 出池  stem=%r  answer=%r" % (qid, (r["stem"] or "")[:60], (r["answer"] or "")[:20]))
for qid, f in FIX.items():
    old = db.q1("select stem,answer,analysis from questions where id=?", (qid,))
    print("\n#%s" % qid)
    print("  前 stem:", (old["stem"] or "").replace("\n", " ⏎ ")[:150])
    print("  后 stem:", f["stem"].replace("\n", " ⏎ ")[:150])
    if "answer" in f:
        print("  前 ans:", (old["answer"] or "").replace("\n", " ⏎ ")[:100])
        print("  后 ans:", f["answer"])

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _r6_bak")
        conn.execute("create table _r6_bak as select id,pickable,txt_reason,stem,options,answer,analysis from questions where id in (2108654,1644948,2126685,1872969,2134696)")
        for qid, why in OUT.items():
            conn.execute("UPDATE questions SET pickable=0, txt_reason=? WHERE id=?", (why, qid))
        for qid, f in FIX.items():
            sets, vals = [], []
            for k, v in f.items():
                sets.append("%s=?" % k); vals.append(v)
            conn.execute("UPDATE questions SET " + ",".join(sets) + " WHERE id=?", vals + [qid])
        conn.commit()
        print("\n已写库，备份 _r6_bak")
        print("  池内余:", db.q1("select count(*) c from questions where pickable=1")["c"])
else:
    print("\ndry（加 --apply 执行）")
