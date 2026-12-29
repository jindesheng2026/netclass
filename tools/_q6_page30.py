# -*- coding: utf-8 -*-
"""D239 放量后 30 题页面复验。"""
import os, sys, re, json, random, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

bk = json.load(open(r"data\backup\解析混入后续题_截断_20261208_131320.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
random.seed(23)
samp = random.sample(bk, 30)
ok = err = 0
bad_tail = []
for s in samp:
    q = dict(c.execute("SELECT * FROM questions WHERE id=?", (s["qid"],)).fetchone())
    r = dict(c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone())
    opts = A.json_loads(q.get("options") or "[]", [])
    q["tag_list"] = A.json_loads(q.get("points") or "[]", [])
    if q["analysis"] != s["new"]:
        print("#%d 库里 analysis 与计划不一致" % s["qid"]); err += 1; continue
    try:
        with A.app.test_request_context("/"):
            html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r,
                                     opts=opts, sibs=[], hide_ans=False)
    except Exception as e:
        print("#%d 渲染异常 %s" % (s["qid"], e)); err += 1; continue
    ok += 1
    tail = q["analysis"].rstrip()
    if re.search(r"(题型\s*[一二三四五六七八九十]+|【考点|【题型)?\s*$", tail) and "题型" in tail[-12:]:
        bad_tail.append(s["qid"])
    if len(html) < 2000:
        print("#%d 页面过短 %d" % (s["qid"], len(html)))
print("渲染成功 %d / 30，异常 %d" % (ok, err))
print("解析尾残留题型标题:", bad_tail)
a = c.execute("SELECT AVG(LENGTH(analysis)) FROM questions WHERE id IN (%s)" %
              ",".join(str(x["qid"]) for x in samp)).fetchone()[0]
print("样本 analysis 平均长度 %.0f" % a)
c.close()
