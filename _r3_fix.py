# -*- coding: utf-8 -*-
"""三题按原卷重写：#2227065 / #2229589 / #1874443"""
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db

APPLY = "--apply" in sys.argv
N = "\u3000"  # 全角空格

FIX = {
    2227065: dict(
        stem=("为了了解我校七年级 1020 名学生的数学成绩，从中随机抽取了 130 名学生的数学成绩进行统计分析，"
              "这个问题中的样本容量是" + N + "．"),
        analysis=("主要考查了样本容量的定义，样本容量是指样本中个体的数目，不带单位。题中，从总体 1020 名学生中"
                  "随机抽取了 130 名学生的数学成绩作为样本，因此样本容量是 130。\n"
                  "解：由题意得，样本容量为 130，故答案为：130。"),
    ),
    2229589: dict(
        stem="已知关于 x 的分式方程 x/(x−3)=2+k/(x−3) 无解，则 k 的值为" + N + "．",
        answer="3",
        analysis=("本题考查了分式方程的解，根据题意，解分式方程可得 x=6−k，因为方程无解，即 x−3=0，x=3，"
                  "即 6−k=3，求出 k=3，据此解答。\n"
                  "【详解】解：x/(x−3)=2+k/(x−3)，去分母得：x=2(x−3)+k，解得 x=6−k，因为方程无解，即 x−3=0，"
                  "解得 x=3，即 6−k=3，得：k=3。故答案为：3。"),
    ),
    1874443: dict(
        stem=("（23-24 七年级下·河北邢台·期末）对于两个互不相等的数 a，b，我们用符号来表示其中较大的数和较"
              "小的数．规定 min{a,b} 和 max{a,b} 分别表示这两个数中较小的数和较大的数，例如：min{−1，1}=−1，"
              "max{2，3}=3．若关于 x 的不等式组 max{9x−1,t}=9x−1，min{4x，12}=4x，恰有三个整数解，"
              "则满足条件的整数 t 有" + N + "个．"),
        analysis=("【知识点】由不等式组解集的情况求参数\n"
                  "本题考查了新定义，根据不等式组解的情况求参数的取值范围，根据新定义得 9x−1>t 且 4x<12，"
                  "从而 (t+1)/9<x<3，根据恰有 3 个整数解得 −1≤(t+1)/9<0，求出 t 的取值范围即可求解。\n"
                  "解：由题意可得：9x−1>t，4x<12，解得 (t+1)/9<x<3，∵恰有 3 个整数解，∴整数解为：2、1、0，"
                  "∴−1≤(t+1)/9<0，解得 −10≤t<−1，则整数 t 有：−10、−9、−8、−7、−6、−5、−4、−3、−2，共 9 个。\n"
                  "故答案为：9。"),
    ),
}

bak_ok = True
for qid, f in FIX.items():
    old = db.q1("select stem,options,answer,analysis from questions where id=?", (qid,))
    print("\n" + "=" * 60)
    print("#%s" % qid)
    for k in ("stem", "answer", "analysis"):
        if k in f:
            print("  [%s] 修前:" % k, (old[k] or "").replace("\n", " ⏎ ")[:150])
            print("  [%s] 修后:" % k, f[k].replace("\n", " ⏎ ")[:150])
    if qid == 1874443:
        print("  [说明] analysis 内两张图：p41_1 全白(147×138)、p42_2 是整段解析截图(2045×1028，与文字重复) → 一并移除")

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _r3_bak")
        conn.execute("create table _r3_bak as select id,stem,options,answer,analysis from questions where id in (2227065,2229589,1874443)")
        for qid, f in FIX.items():
            sets, vals = [], []
            for k, v in f.items():
                sets.append("%s=?" % k); vals.append(v)
            conn.execute("UPDATE questions SET " + ",".join(sets) + " WHERE id=?", vals + [qid])
        conn.commit()
        print("\n已写库 3 题，备份 _r3_bak")
        for qid in FIX:
            r = conn.execute("select stem,analysis from questions where id=?", (qid,)).fetchone()
            print("  #%s 残留 IMG:%d  残留 ì/ï/í/î:%d" % (qid, r[0].count("【IMG:") + r[1].count("【IMG:"),
                                                        sum(r[0].count(c) + r[1].count(c) for c in "ìïíî")))
else:
    print("\ndry（加 --apply 执行）")
