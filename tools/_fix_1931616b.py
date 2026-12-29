# -*- coding: utf-8 -*-
"""#1931616 按 PDF 原文重写题干/解析 + 同类「答案抓成 k」修正
PDF 依据：卷 736948 第 3 页（题干 11 题）、第 16~17 页（解析）
"""
import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

NEW = {}
NEW[1931616] = dict(
    stem=("如图所示，A，B 是反比例函数 y = 6/x 图象上的两个点，分别过 A，B 作 x 轴、y 轴的垂线，构"
          "成图中的三个相邻且不重叠的小矩形 S₁,S₂,S₃．已知 S₂ = 2，则 S₁ + S₃ 的值是 ．\n"
          "【IMG:p736948_p3_3.png】"),
    analysis=("本题主要考查了反比例函数的几何意义，熟练掌握在反比例函数 y = k/x (k ≠ 0) 图象上任取一"
              "点，过这个点分别向两坐标轴作垂线段，这两条垂线段与坐标轴围成的矩形的面积是定值 |k| 是解题"
              "的关键．\n"
              "根据 A，B 是反比例函数 y = 6/x 图象上的两点，可得 S₁ + S₂ = 6, S₃ + S₂ = 6，从而得到 "
              "S₁ + S₃ + 2S₂ = 12，即可求解．\n"
              "解：∵A，B 是反比例函数 y = 6/x 图象上的两点，\n"
              "∴S₁ + S₂ = 6, S₃ + S₂ = 6，\n"
              "∴S₁ + S₃ + 2S₂ = 12，\n"
              "∵S₂ = 2，\n"
              "∴S₁ + S₃ = 12 - 2×2 = 8，故答案为：8．"),
)

# 同类：answer 抓成解析里的变量 k，按解析「故答案为」覆盖（解析自洽的才改）
ANS = {1895631: "4", 1910387: "-6", 1933442: "-6", 1961788: "-1"}

bak = []
for qid, f in NEW.items():
    q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    for k, v in f.items():
        bak.append({"qid": qid, "field": k, "old": q[k], "new": v})
for qid, a in ANS.items():
    q = c.execute("SELECT answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    print("q%d 旧答案 %r → %s | 解析末尾: %s" % (qid, q["answer"], a, (q["analysis"] or "").strip()[-40:].replace("\n", "⏎")))
    bak.append({"qid": qid, "field": "answer", "old": q["answer"], "new": a})

ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
path = r"data\backup\答案与题干修正_%s.json" % ts
json.dump(bak, open(path, "w", encoding="utf-8"), ensure_ascii=False)

with c:
    for qid, f in NEW.items():
        for k, v in f.items():
            c.execute("UPDATE questions SET %s=? WHERE id=?" % k, (v, qid))
    for qid, a in ANS.items():
        c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (a, qid))
bad = 0
for r in bak:
    v = c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0]
    bad += (v != r["new"])
print("写库", len(bak), "字段，复核不一致", bad, "备份", path)
