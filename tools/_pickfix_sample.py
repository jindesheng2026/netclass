# -*- coding: utf-8 -*-
import sys, sqlite3, glob, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
bak = sorted(glob.glob(r"E:\jin\netclass\data\backup\_app_before_pickfix_*.db"))[-1]
print("对比备份:", os.path.basename(bak))
c.execute("ATTACH DATABASE ? AS old", (bak,))
n = c.execute("""SELECT COUNT(*) FROM questions q JOIN old.questions o ON o.id=q.id
                 WHERE q.pickable=1 AND COALESCE(o.pickable,0)=0""").fetchone()[0]
print("新回池的题数:", n)
print("\n按学科/题型：")
for r in c.execute("""SELECT r.subject, q.qtype, COUNT(*) n FROM questions q
                      JOIN old.questions o ON o.id=q.id
                      JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1 AND COALESCE(o.pickable,0)=0
                      GROUP BY 1,2 ORDER BY 3 DESC LIMIT 12"""):
    print(f"   {r['subject']:<5} {r['qtype']:<6} {r['n']:>6}")
print("\n随机抽 15 条看真假：")
for r in c.execute("""SELECT q.id, r.subject, q.qtype, length(q.stem) L, substr(q.stem,1,90) s
                      FROM questions q JOIN old.questions o ON o.id=q.id
                      JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1 AND COALESCE(o.pickable,0)=0
                      ORDER BY RANDOM() LIMIT 15"""):
    print(f"   #{r['id']} {r['subject']}/{r['qtype']} {r['L']}字 | {r['s']}".replace(chr(10),' '))
print("\n新回池里带讲义话术的（知识梳理/考点归纳/例题精讲/方法点拨）：")
for kw in ('知识梳理','考点归纳','例题精讲','方法点拨','典型例题'):
    k = c.execute(f"""SELECT COUNT(*) FROM questions q JOIN old.questions o ON o.id=q.id
                      WHERE q.pickable=1 AND COALESCE(o.pickable,0)=0 AND q.stem LIKE '%{kw}%'""").fetchone()[0]
    print(f"   {kw}: {k}")
