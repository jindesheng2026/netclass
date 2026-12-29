# -*- coding: utf-8 -*-
"""#1257286（卷 16892 第 17 题）按 PDF 第 12 页原文重写
原题：解分式方程 1/(x-1) = 1/(2x-2)；答案 原方程无解
"""
import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=1257286").fetchone()

stem = "解分式方程： 1/(x-1) = 1/(2x-2) ．"
answer = "原方程无解"
analysis = ("【分析】去分母转化为整式方程，求出整式方程的解得到未知数的值，经检验即可得到分式方程的解．\n"
            "【解答】解：去分母得：2x-2=x-1，\n"
            "解得：x=1，\n"
            "经检验 x=1 是原方程的增根，\n"
            "原方程无解．")
bak = [{"qid": 1257286, "field": "stem", "old": q["stem"], "new": stem},
       {"qid": 1257286, "field": "answer", "old": q["answer"], "new": answer},
       {"qid": 1257286, "field": "analysis", "old": q["analysis"], "new": analysis}]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(r"data\backup\分式方程重建_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    c.execute("UPDATE questions SET stem=?, answer=?, analysis=? WHERE id=1257286", (stem, answer, analysis))
bad = 0
for r in bak:
    v = c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0]
    bad += (v != r["new"])
print("复核不一致", bad, "备份 分式方程重建_%s.json" % ts)
