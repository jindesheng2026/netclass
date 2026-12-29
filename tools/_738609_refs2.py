# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for t, col in [('answers','question_id'), ('manual_block','qid'), ('question_fp','qid'), ('question_clean_archive','question_id')]:
    try:
        k = c.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN (SELECT id FROM questions WHERE resource_id=738609)").fetchone()[0]
        print(f"  {t}.{col} 引用: {k}")
    except Exception as e:
        print(f"  {t} 查询失败: {e}")
cols = [x[1] for x in c.execute("PRAGMA table_info(paper_drafts)")]
print("\npaper_drafts 列:", cols)
for r in c.execute("SELECT * FROM paper_drafts LIMIT 10"):
    print("  ", dict(zip(cols, r)) if len(str(r)) < 400 else str(r)[:300])
for t in ('make_papers','exams'):
    cols2 = [x[1] for x in c.execute(f"PRAGMA table_info({t})")]
    print(f"\n{t} 列:", cols2[:14])
