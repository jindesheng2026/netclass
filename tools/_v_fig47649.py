# -*- coding: utf-8 -*-
"""验收：缺图隔离页提示 + 卷 47649 补题后的页面"""
import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
print("库：pickable=0 %s / txt_bad=1 %s / txt_bad=1&pickable=1 %s" % (
    c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0],
    c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0],
    c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1").fetchone()[0]))

with A.app.test_request_context('/'):
    for qid in (2479, 21621):
        q = dict(c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
        r = dict(c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone())
        html = A.render_template('q_view.html', u={'name': '金老师'}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
        print("\n#%s 页面出现「缺图待补」:%s | 「图在抽取时整块丢了」:%s | 有红色 badge:%s"
              % (qid, '缺图待补' in html, '图在抽取时整块丢了' in html, 'badge red' in html))

# 卷 47649 第 3 题（新补）
    q = dict(c.execute("SELECT * FROM questions WHERE resource_id=47649 AND seq=3").fetchone())
    r = dict(c.execute("SELECT * FROM resources WHERE id=47649").fetchone())
    html = A.render_template('q_view.html', u={'name': '金老师'}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
    print("\n卷47649 seq=3 页面含「小明画了一条」:%s 含「卷内第 3 题」:%s 含「C．」:%s"
          % ('小明画了一条' in html, '卷内第 3 题' in html, 'C' in html))
