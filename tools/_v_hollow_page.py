# -*- coding: utf-8 -*-
import os, re, sqlite3, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

def page(qid):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"role": "teacher", "id": 1, "username": "teacher", "name": "金老师"},
                                 q=q, r=r, opts=[], sibs=[], hide_ans=False)
    txt = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", txt)

t = page(714025)
print("== 空心公式题 q714025，页面是否出现提示 ==")
print("含「公式残缺」:", "公式残缺" in t)
print("含「停止参与组卷」:", "停止参与组卷" in t)
i = t.find("公式残缺")
print("片段:", t[max(0, i - 120):i + 160])
print()
y = page(1927688)
print("== 已修好的 q1927688（不该有提示）==")
print("含「公式残缺」:", "公式残缺" in y, "| 含坏题卡:", "题干被判坏" in y)
