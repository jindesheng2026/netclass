# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("pickable=1 总数:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0], "（回填前 723,088）")
print("738609 可抽:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=738609 AND pickable=1").fetchone()[0], "/ 85")
print()
BASE = """FROM questions q JOIN resources r ON r.id=q.resource_id
          WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub=?
          AND q.has_answer=1 AND q.pickable=1
          AND COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')=''
          AND NOT EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)"""
print("化学可用池（对比之前）：")
for sub, old in (('工艺流程',138), ('科普阅读',205), ('综合计算',356), ('实验探究',747)):
    n = c.execute("SELECT COUNT(*) " + BASE, (sub,)).fetchone()[0]
    print(f"   {sub}: {old} -> {n}  ({n-old:+d})")
n = c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                 WHERE r.subject='物理' AND q.qtype='solve' AND r.stage='初中' AND q.sub='综合计算'
                 AND q.has_answer=1 AND q.pickable=1""").fetchone()[0]
print(f"   [参考] 物理综合计算: {n}")
print()
print("738609 现在各子类可抽：")
for row in c.execute("""SELECT COALESCE(sub,'-') sub, COUNT(*) n, SUM(pickable) pk FROM questions
                        WHERE resource_id=738609 AND qtype='solve' GROUP BY sub"""):
    print(f"   {row['sub']:<8} {row['n']:>3} 条 可抽{row['pk'] or 0:>3}")
