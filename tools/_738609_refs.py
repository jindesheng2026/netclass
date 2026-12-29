# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("含 question 的表:", [t for t in tabs if 'quest' in t or 'paper' in t or 'exam' in t])
for t in tabs:
    cols = [x[1] for x in c.execute(f"PRAGMA table_info({t})")]
    if any(k in cols for k in ('question_id','qid','qids')):
        print(f"  {t}: {[x for x in cols if 'q' in x.lower()]}")
print()
# 该卷题是否被引用
n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=738609").fetchone()[0]
print("738609 题数:", n)
for t, col in [('exam_paper_questions','question_id'), ('paper_questions','question_id')]:
    if t in tabs:
        k = c.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN (SELECT id FROM questions WHERE resource_id=738609)").fetchone()[0]
        print(f"  被 {t} 引用: {k}")
# 草稿里是否含 qids
if 'paper_drafts' in tabs:
    rows = c.execute("SELECT id,name,substr(COALESCE(qids,''),1,60) FROM paper_drafts").fetchall()
    print("  草稿:", rows)
