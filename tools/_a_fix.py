# -*- coding: utf-8 -*-
"""D223 A 类 + 3 条同类：按源 PDF 原文重建题干（7 题）

原文出处：
 #1873350 卷732698 p3末–p4《知识清单01 二元一次方程组（学生版）》变式1-3
 #1877841 卷732838 p2  例（已知 x²+3x=10）
 #1878241 卷732844 p17 题型7 例7
 #1881939 卷733088 p5  原卷版 题型7 例7
 #1889637 卷734410 p1  第5题 分式化简
 #1927527 卷736796 p1  题型一 第2题
 #1927775 卷736795 p5  第24题 平行四边形旋转
"""
import os, json, time, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in os.sys.argv

FIX = {
    1873350: ("（22-23七年级下·河北唐山·期中）已知 x=1，y=1 是二元一次方程 ax+by=3 的解．"
              "(1)求 a+b 的值；"
              "(2)解是 x=1，y=1 的二元一次方程唯一吗？如果唯一，请直接回答，如果不唯一，请再写出另一个二元一次方程；"
              "(3)你在（2）中写的二元一次方程只有 x=1，y=1 这一个解吗？如果是，直接回答；如果不是，请再写出它的另一个解．",
              "(1) a+b=3；(2) 不唯一，例如 x+y=2（任何以 (1,1) 为解的二元一次方程都可以）；"
              "(3) 不唯一，例如 x+y=2 的另一个解是 x=0，y=2．", ""),
    1877841: ("（2023春·重庆渝中·七年级校考期中）已知 x²+3x=10，则代数式 (x−2)²+x(x+10)−5 = ______．",
              "19", None),
    1878241: ("（2023春·山东菏泽·七年级统考期末）某同学计算一个多项式乘 −3x² 时，因抄错符号，"
              "算成了加上 −3x²，得到的答案是 x² − (1/2)x + 1，那么正确的计算结果是 ______．",
              "−12x⁴ + (3/2)x³ − 3x²", None),
    1881939: ("（2023春·山东菏泽·七年级统考期末）某同学计算一个多项式乘 −3x² 时，因抄错符号，"
              "算成了加上 −3x²，得到的答案是 x² − (1/2)x + 1，那么正确的计算结果是 ______．",
              "−12x⁴ + (3/2)x³ − 3x²", None),
    1889637: ("（2024·湖南·模拟预测）先化简，再求值："
              "(a²+4a+4)/(a²−4) × (a−2)/(a²+2a) − 1/(a²+a)，"
              "然后从 −2，0，1，2 中选一个合适的 a 值代入求解．", "", ""),
    1927527: ("（23-24九年级上·青海西宁·期中）方程 (x−2)² = 9 的解是 ______．", None, None),
    1927775: ("（23-24八年级上·山东泰安·期末）将平行四边形 ABCD（如图）绕点 C 旋转后，"
              "点 D 落在边 BC 上的点 D′，点 A 落到 A′，且点 A′、B、A 在一直线上．"
              "如果 AB=3，AD=13，那么 cos A = ______． 【IMG:p736795_p5_1.png】", "", None),
}

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
chg = []
for qid, (stem, ans, ana) in FIX.items():
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        print("!! 不存在", qid); continue
    rec = {"id": qid, "rid": q["resource_id"], "seq": q["seq"],
           "old": {"stem": q["stem"], "answer": q["answer"], "analysis": q["analysis"],
                   "has_answer": q["has_answer"], "pickable": q["pickable"]},
           "new": {"stem": stem}}
    if ans is not None:
        rec["new"]["answer"] = ans
    if ana is not None:
        rec["new"]["analysis"] = ana
    chg.append(rec)
    print("#%s rid=%s seq=%s\n   旧: %s\n   新: %s%s"
          % (qid, q["resource_id"], q["seq"], (q["stem"] or "")[:46].replace("\n", "⏎"),
             stem[:46], "" if ans is None else "   answer→" + (ans[:20] or "（清空）")))

if not WRITE:
    print("（dry run）"); raise SystemExit
p = r"data/backup/题干重建_20261208_%s.json" % time.strftime("%H%M%S")
json.dump(chg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in chg:
    st = r["new"]["stem"]
    ans = r["new"].get("answer", r["old"]["answer"]) or ""
    ana_set = "analysis" in r["new"]
    has = 1 if ans.strip() else 0
    if ana_set:
        c.execute("UPDATE questions SET stem=?, answer=?, analysis=?, has_answer=?, pickable=? WHERE id=?",
                  (st, ans, r["new"]["analysis"], has, has, r["id"]))
    else:
        c.execute("UPDATE questions SET stem=?, answer=?, has_answer=?, pickable=? WHERE id=?",
                  (st, ans, has, has, r["id"]))
c.commit()
print("落库 %d 条 -> %s" % (len(chg), p))
for r in chg:
    q = c.execute("SELECT seq, stem, answer, has_answer, pickable FROM questions WHERE id=?", (r["id"],)).fetchone()
    print("#%s seq=%s has_answer=%s pickable=%s\n   %s\n   答:%s"
          % (r["id"], q["seq"], q["has_answer"], q["pickable"], q["stem"][:70], q["answer"][:40]))
