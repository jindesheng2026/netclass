# -*- coding: utf-8 -*-
import sys, sqlite3, json, os
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (366240, 1587515, 1427778):
    q = dict(c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
    r = dict(c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone())
    opts = A.json_loads(q.get("options") or "[]", [])
    q["tag_list"] = A.json_loads(q.get("points") or "[]", [])
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r,
                                 opts=opts, sibs=[], hide_ans=False)
    print("#%d 分%.1f 星%s 页面%d字节 知识点块=%s" %
          (qid, q["diff_score"], q["diff_star"], len(html), "知识点" in html))
row = c.execute("SELECT value FROM settings WHERE key='diff_thr'").fetchone()
print("settings 阈值:", row[0] if row else None)
print("未算星题:", c.execute("SELECT COUNT(*) FROM questions WHERE diff_star IS NULL").fetchone()[0])
c.close()
