# -*- coding: utf-8 -*-
"""D232 验收：43 卷出池量 + 页面渲染"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import csv, app as A

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rids = sorted({int(r["卷id"]) for r in csv.DictReader(open(r"data\export\解析串题_整卷错位卷.csv", encoding="utf-8-sig"))})
qs = c.execute("SELECT id, pickable, cond_bad, cond_reason, analysis, stem, answer FROM questions "
               "WHERE resource_id IN (%s)" % ",".join(map(str, rids))).fetchall()
print("43 卷题数 %d；pickable=1 仍 %d（应为 0）；cond_bad=1 %d；有解析 %d"
      % (len(qs), sum(1 for q in qs if q["pickable"] == 1), sum(1 for q in qs if q["cond_bad"] == 1),
         sum(1 for q in qs if (q["analysis"] or "").strip())))
print("全库 pickable=0：%d；txt_bad=1：%d"
      % (c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0],
         c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0]))

q = c.execute("SELECT * FROM questions WHERE resource_id=5678 AND seq=3").fetchone()
r = c.execute("SELECT * FROM resources WHERE id=5678").fetchone()
with A.app.test_request_context("/"):
    html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
t = html.replace("\n", " ")
for k in ("解析错位", "被判坏的原因", "解析与题目错位", "讲错题"):
    print("  页面含「%s」：%s" % (k, k in t))
print("  页面含题干：", (q["stem"] or "")[:12] in t, "| 长度", len(t))
