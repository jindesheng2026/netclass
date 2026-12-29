# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass\tools")
from _chem_sub import classify

c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
r = c.execute("SELECT parse_status,question_count,answer_count,quality FROM resources WHERE id=738609").fetchone()
print("卷状态:", dict(r))
print("\n按题型/子类统计:")
for row in c.execute("""SELECT qtype, COALESCE(sub,'-') sub, COUNT(*) n, SUM(has_answer) ans, SUM(pickable) pk
                        FROM questions WHERE resource_id=738609 GROUP BY qtype, sub ORDER BY n DESC"""):
    print(f"   {row['qtype']:<6} {row['sub']:<8} 共{row['n']:>3} 有答案{row['ans'] or 0:>3} 可抽{row['pk'] or 0:>3}")

# 只给这一卷的 solve 重新打 sub
rows = c.execute("SELECT id, stem FROM questions WHERE resource_id=738609 AND qtype='solve'").fetchall()
upd = 0
for row in rows:
    sub = classify(row['stem'] or '')
    c.execute("UPDATE questions SET sub=? WHERE id=?", (sub, row['id']))
    upd += 1
c.commit()
print(f"\n已对 {upd} 道解答题重跑细分打标")
from collections import Counter
cnt = Counter()
for row in c.execute("SELECT sub, COUNT(*) n, SUM(has_answer) a, SUM(pickable) p FROM questions WHERE resource_id=738609 AND qtype='solve' GROUP BY sub"):
    print(f"   {row['sub'] or '未分':<8} {row['n']:>3} 条 有答案{row['a'] or 0:>3} 可抽{row['p'] or 0:>3}")
