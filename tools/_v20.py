# -*- coding: utf-8 -*-
"""20 条题干断头复核 + 页面渲染验收"""
import os, json, sys, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("UPDATE questions SET answer='x₁=−1，x₂=5' WHERE id=1927527")
c.commit()

d = json.load(open(r"data\_stem_headcut.json", encoding="utf-8"))
bad = 0
for x in d:
    q = c.execute("SELECT id, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    st = q["stem"] or ""
    ok_open = st.startswith("（")
    # 开头的卷源括注必须在本句内闭合
    close_pos = min([p for p in (st.find("）"), st.find(")")) if p >= 0])
    ok_close = 0 <= close_pos <= 40
    ok_line = "\n" not in st[:40]
    ok = ok_open and ok_close and ok_line
    bad += (not ok)
    print("%s #%-8s %s" % ("OK " if ok else "XX ", q["id"], st[:56].replace("\n", " ⏎ ")))
print("20 条里仍有问题 %d 条" % bad)

with A.app.test_request_context('/'):
    for qid in (1873350, 1878241, 1927527):
        q = dict(c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
        r = dict(c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone())
        html = A.render_template('q_view.html', u={'name': '金老师'}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
        print("#%s 页面长度 %d，题干渲染首句:%s" % (qid, len(html), q["stem"][:30]))
        print("     含「（22-23七年级下」:%s 含「（2023春·山东菏泽」:%s 含「（23-24九年级上」:%s"
              % ('（22-23七年级下' in html, '（2023春·山东菏泽' in html, '（23-24九年级上' in html))
