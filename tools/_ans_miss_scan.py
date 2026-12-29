# -*- coding: utf-8 -*-
import sys, sqlite3, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
q = lambda s, a=(): c.execute(s, a).fetchall()

print("=== 全库：卷名带「解析版/含答案/答案」但题全无答案的卷")
rows = q("""SELECT r.id, r.subject, r.question_count, r.parse_status, substr(r.name,1,46)
            FROM resources r
            WHERE (r.name LIKE '%解析版%' OR r.name LIKE '%含答案%' OR r.name LIKE '%答案%' OR r.name LIKE '%详解%')
              AND r.question_count >= 10
              AND NOT EXISTS (SELECT 1 FROM questions q WHERE q.resource_id=r.id AND q.has_answer=1)
            ORDER BY r.question_count DESC LIMIT 15""")
print("  命中", len(rows), "份（仅列前 15）")
for r in rows:
    print(f"   {r['id']} {r['subject']} {r['question_count']}题 {r['parse_status']} | {r['name']}")

print("\n=== 738609 详情")
r = q("SELECT id,name,parse_status,question_count,answer_count,quality FROM resources WHERE id=738609")[0]
print("  ", dict(r))
print("  答案分布:", q("SELECT has_answer, COUNT(*) FROM questions WHERE resource_id=738609 GROUP BY 1"))

print("\n=== 13511 / 13513 同目录文件（找答案版）")
for rid in (13511,13513):
    p = q("SELECT path FROM resources WHERE id=?", (rid,))[0][0]
    d = os.path.dirname(p)
    print("  ", rid, os.path.basename(p))
    try:
        for f in os.listdir(d):
            if "答案" in f or "解析" in f:
                print("     同目录答案:", f)
    except Exception as e:
        print("     目录不可读", e)
