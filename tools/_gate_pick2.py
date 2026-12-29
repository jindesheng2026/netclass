# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.row_factory = sqlite3.Row
print("== 无答案 docx 候选（最小的几份）==")
for r in conn.execute("""SELECT id,name,question_count,quality,size FROM resources
  WHERE parse_status='noanswer' AND dup_of IS NULL AND ext='.docx'
  AND question_count BETWEEN 5 AND 30 AND stage IN ('初中')
  ORDER BY size ASC LIMIT 6"""):
    pk = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1", (r['id'],)).fetchone()[0]
    print(f"  {r['id']}  题{r['question_count']:>3} 池{pk:>3} 质{r['quality']} {r['size']//1024}KB  {r['name'][:46]}")
print()
print("== 6192 现状 ==")
r = conn.execute("SELECT * FROM resources WHERE id=6192").fetchone()
print("  ", r['name'])
print("   题", r['question_count'], "答案", r['answer_count'], "质", r['quality'], "|", r['parse_msg'])
for q in conn.execute("SELECT seq,src_seq,qtype,substr(stem,1,28) s,has_answer FROM questions WHERE resource_id=6192 ORDER BY seq"):
    print(f"   {q['seq']:>2} src{q['src_seq']:>3} {q['qtype']:<6} {'答' if q['has_answer'] else '—'} {q['s']}")
