# -*- coding: utf-8 -*-
"""#1927688（卷 736792 第 11 题）按 PDF 原文重写题干/答案/解析
PDF 依据：第 2 页「11．一个物体重 500N…」
"""
import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=1927688").fetchone()

stem = ("（23-24 八年级下·江苏宿迁·期末）一个物体重 500N，该物体对地面的压强 p(N/m²) 随它与地面的接触面积 "
        "S(m²) 的变化而变化，则 p 与 S 之间的函数表达式为 ．")
answer = "p = 500/S (S > 0)"
analysis = ("此题主要考查了实际问题中的函数关系，解题关键是知道压强与受力面积成反比．根据物理中的压强与接触"
            "面积、物体的重量之间的关系：压强 = 压力 ÷ 受力面积，构造反比例模型，解决实际问题即可．\n"
            "解：∵压强与接触面积成反比例关系，\n"
            "∴根据压强公式得：p = 500/S (S > 0)，\n"
            "故答案为：p = 500/S (S > 0)．")
bak = [{"qid": 1927688, "field": "stem", "old": q["stem"], "new": stem},
       {"qid": 1927688, "field": "answer", "old": q["answer"], "new": answer},
       {"qid": 1927688, "field": "analysis", "old": q["analysis"], "new": analysis}]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(r"data\backup\题干重写_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    c.execute("UPDATE questions SET stem=?, answer=?, analysis=?, has_answer=1 WHERE id=1927688", (stem, answer, analysis))
bad = 0
for r in bak:
    v = c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0]
    bad += (v != r["new"])
print("复核不一致", bad, "备份 题干重写_%s.json" % ts)
print("新 stem:", c.execute("SELECT stem FROM questions WHERE id=1927688").fetchone()[0])
