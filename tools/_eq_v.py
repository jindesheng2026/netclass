# -*- coding: utf-8 -*-
"""D230 验收：页面渲染 + 池判定"""
import os, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import sqlite3
import app as A
import pick_rules

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1152301, 446316):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=== #%s rid=%s seq=%s" % (qid, q["resource_id"], q["seq"]))
    print("  stem:", q["stem"])
    print("  answer:", q["answer"], "| txt_bad:", q["txt_bad"], "| reason:", q["txt_reason"], "| pickable:", q["pickable"])
    ok, why = pick_rules.ok_one(q) if hasattr(pick_rules, "ok_one") else (None, None)
    print("  规则判定:", ok, why)
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r,
                                 opts=[], sibs=[], hide_ans=False)
    txt = html.replace("\n", " ")
    import re
    if q["txt_bad"]:
        m = re.search(r"(公式残缺|缺图待补|公式整段切图)", txt)
        print("  页面坏题提示:", m.group(1) if m else "未命中!")
    print("  页面含题干:", q["stem"][:20] in txt or (q["stem"].replace("　", " ") in txt), "| 长度", len(txt))
