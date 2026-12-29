# -*- coding: utf-8 -*-
"""验收：渲染修复后的题"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1258604, 1780070, 1933220, 1176094):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
    t = html.replace("\n", " ")
    print("#%s ans=%-8r 页面长度=%d | 题干出现=%s | 答案出现=%s"
          % (qid, q["answer"], len(t), (q["stem"] or "")[:14] in t, (q["answer"] or "")[:8] in t))
