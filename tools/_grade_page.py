# -*- coding: utf-8 -*-
"""页面验证：九年级筛选里是否还有小学卷；单题 1408188 现在显示什么年级"""
import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
tid = c.execute("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()["id"]
cli = A.app.test_client()
with cli.session_transaction() as s:
    s["uid"] = tid
for url in ("/library?grade=九年级&subject=数学", "/library?grade=一年级&subject=数学"):
    r = cli.get(url)
    page = r.get_data(as_text=True)
    hits = re.findall(r"一年级|二年级|三年级|四年级|五年级|六年级", page)
    print(url, r.status_code, "页长", len(page), "小学年级词出现", len(hits))

# 1408188 所在卷现在什么年级
res = c.execute("SELECT id, name, stage, grade, subject FROM resources WHERE id=36059").fetchone()
print("\n卷 36059:", dict(res))
q = c.execute("SELECT id, resource_id, seq, has_answer FROM questions WHERE id=1408188").fetchone()
print("题 1408188:", dict(q))

# 组卷取题：九年级数学不应取到该卷
rows = c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE r.grade='九年级' AND r.subject='数学' AND q.resource_id=36059""").fetchone()[0]
print("九年级数学里该卷题数:", rows)
