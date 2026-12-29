# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("== 难度分布（全库）==")
for r in c.execute("SELECT COALESCE(difficulty,'(空)') d, COUNT(*) n FROM questions GROUP BY 1 ORDER BY 2 DESC"):
    print("  %-6s %8d  %5.1f%%" % (r['d'], r['n'], r['n']*100.0/1040457))
print()
print("== 单卷内是否所有题同难度 ==")
r = c.execute("""SELECT COUNT(*) FROM (
    SELECT resource_id FROM questions GROUP BY resource_id HAVING COUNT(DISTINCT difficulty)>1)""").fetchone()
print("  一题多难度的卷:", r[0], "/ 总卷", c.execute("SELECT COUNT(DISTINCT resource_id) FROM questions").fetchone()[0])
print()
print("== 难度 × 题型（初中）==")
for r in c.execute("""SELECT q.qtype, COALESCE(q.difficulty,'空') d, COUNT(*) n
    FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE r.stage='初中' GROUP BY 1,2 ORDER BY 1,2"""):
    print("  %-6s %-4s %7d" % (r['qtype'], r['d'], r['n']))
print()
print("== 难度 × 卷内序位（初中，按题号分四段）==")
for r in c.execute("""SELECT CASE WHEN q.seq<=5 THEN '1-5' WHEN q.seq<=10 THEN '6-10'
      WHEN q.seq<=15 THEN '11-15' ELSE '16+' END seg, COALESCE(q.difficulty,'空') d, COUNT(*) n
    FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.stage='初中' GROUP BY 1,2 ORDER BY 1,2"""):
    print("  %-6s %-4s %7d" % (r['seg'], r['d'], r['n']))
print()
print("== 题干长度分位（初中 solve）==")
for r in c.execute("""SELECT MIN(l) mn, MAX(l) mx, AVG(l) av FROM (
    SELECT length(stem) l FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE r.stage='初中' AND q.qtype='solve' AND length(stem)>10)"""):
    print("  长度 min %d max %d avg %.0f" % (r['mn'], r['mx'], r['av']))
