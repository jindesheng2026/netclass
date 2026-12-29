# -*- coding: utf-8 -*-
"""卷 47649 现状：题号、题干、答案、解析摘要；并列出 docx 路径"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
r = c.execute("SELECT * FROM resources WHERE id=47649").fetchone()
print("卷名:", r["name"])
print("路径:", r["path"])
print("学段/年级/学科:", r["stage"], r["grade"], r["subject"], "| 状态:", r["parse_status"], r["parse_msg"])
print("题数/答案数:", r["question_count"], r["answer_count"])
print("-" * 90)
for q in c.execute("SELECT * FROM questions WHERE resource_id=47649 ORDER BY seq"):
    st = (q["stem"] or "").replace("\n", " ")
    an = (q["answer"] or "").replace("\n", " ")
    ax = (q["analysis"] or "").replace("\n", " ")
    print("seq=%-2s id=%s %s" % (q["seq"], q["id"], q["qtype"]))
    print("   题:%s" % st[:110])
    print("   答:%s" % an[:90])
    print("   析:%s" % ax[:90])
