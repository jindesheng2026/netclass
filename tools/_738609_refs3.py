# -*- coding: utf-8 -*-
import sys, sqlite3, json
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
ids = set(r[0] for r in c.execute("SELECT id FROM questions WHERE resource_id=738609"))
print("题 id 数:", len(ids))
for r in c.execute("SELECT id,title,question_ids FROM paper_drafts"):
    qs = json.loads(r[2] or '[]')
    hit = len(set(qs) & ids)
    if hit:
        print(f"  草稿 {r[0]} {r[1]} 命中 {hit}/{len(qs)}")
for r in c.execute("SELECT id,user_id,title,question_ids FROM exams"):
    qs = json.loads(r[3] or '[]')
    hit = len(set(qs) & ids)
    if hit:
        print(f"  考试 {r[0]} 用户{r[1]} {r[2]} 命中 {hit}/{len(qs)}")
for r in c.execute("SELECT id,batch_id,title,question_ids FROM make_papers"):
    qs = json.loads(r[3] or '[]')
    hit = len(set(qs) & ids)
    if hit:
        print(f"  成卷 {r[0]} {r[2]} 命中 {hit}")
print("检查完成")
