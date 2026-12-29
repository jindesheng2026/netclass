# -*- coding: utf-8 -*-
"""回填后页面渲染抽检：随机 5 题走 app.render_q，查裸标记与 img 标签"""
import os, sys, json, random, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
random.seed(11)
pick = random.sample(recs, 5)
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
with A.app.test_request_context("/"):
    for r in pick:
        q = c.execute("SELECT * FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not q:
            print(r["qid"], "缺题"); continue
        ans = q["answer"] or ""
        html = A.render_q(ans, q["resource_id"])
        bare = html.count("【IMG:")
        imgs = html.count("<img")
        print("题%-8s %-4s 规则%-4s 答案<%s> 裸标记%d img%d len%d" % (
            r["qid"], r["subject"], r["rule"], r["answer"][:30], bare, imgs, len(html)))
