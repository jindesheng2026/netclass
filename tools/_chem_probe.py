# -*- coding: utf-8 -*-
import sys, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("化学 qtype 分布:", c.execute("SELECT qtype, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("化学 solve 按学段:", c.execute("SELECT r.stage, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1").fetchall())
print("化学 solve 按年级:", c.execute("SELECT r.grade, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("现有 sub 分布(化学):", c.execute("SELECT q.sub, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1").fetchall())
print("\n化学 solve 题干样本:")
for q in c.execute("SELECT q.id, q.score, q.stem FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' LIMIT 6"):
    print(f"  [{q['id']}] {q['score']}分 {(q['stem'] or '')[:120]}")
