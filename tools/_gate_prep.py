# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("resources 按 parse_status：")
for r in c.execute("""SELECT parse_status, COUNT(*) n, SUM(question_count) q FROM resources GROUP BY 1 ORDER BY 2 DESC"""):
    print(f"   {r['parse_status'] or '-'():<10} {r['n']:>6} 份   题 {r['q'] or 0:>8}")
print()
print("无答案卷(noanswer)的题：")
r = c.execute("""SELECT COUNT(*) n, SUM(q.pickable) pk, SUM(q.has_answer) ha
                 FROM questions q JOIN resources r ON r.id=q.resource_id
                 WHERE r.parse_status='noanswer'""").fetchone()
print(f"   题 {r['n'] or 0}，其中 pickable=1 {r['pk'] or 0}，有答案 {r['ha'] or 0}")
print()
print("整卷 0 答案的已解析卷（parsed 但 answer_count=0，边界情况）：")
r = c.execute("SELECT COUNT(*) FROM resources WHERE parse_status='parsed' AND COALESCE(answer_count,0)=0").fetchone()
print("  ", r[0])
print()
print("questions 表列：")
print("  ", [x[1] for x in c.execute("PRAGMA table_info(questions)")])
