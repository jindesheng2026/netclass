# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.row_factory = sqlite3.Row
conn.execute("PRAGMA busy_timeout=10000")
print("== 无答案卷候选 ==")
rows = conn.execute("""SELECT id,name,question_count,quality FROM resources
  WHERE parse_status='noanswer' AND dup_of IS NULL AND question_count BETWEEN 8 AND 40
  ORDER BY question_count ASC LIMIT 8""").fetchall()
for r in rows:
    pk = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1", (r['id'],)).fetchone()[0]
    print(f"  {r['id']}  题{r['question_count']:>3} 池{pk:>3} 质{r['quality']}  {r['name'][:50]}")
print()
print("== 有答案卷候选 ==")
for r in conn.execute("""SELECT id,name,question_count,quality FROM resources
  WHERE parse_status='parsed' AND dup_of IS NULL AND ext='.docx'
  AND question_count BETWEEN 6 AND 20 ORDER BY quality DESC LIMIT 5"""):
    print(f"  {r['id']}  题{r['question_count']:>3} 质{r['quality']}  {r['name'][:50]}")
