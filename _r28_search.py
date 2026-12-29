# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")

# 模拟 /search：仅 stem LIKE，不过滤标志
for kw in ("乒乓球拍", "胶皮", "阴影部分", "2184979"):
    like = "%"+kw+"%"
    n = c.execute("SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.stem LIKE ? ESCAPE '\\'", (like,)).fetchone()[0]
    hit = c.execute("SELECT id FROM questions WHERE stem LIKE ? ESCAPE '\\' AND id=2184979", (like,)).fetchone()
    print(f"搜「{kw}」命中 {n} 条；含2184979: {bool(hit)}")

# 6 条 pickable=1 的 D449 题
ids = [r[0] for r in c.execute("SELECT DISTINCT id FROM _p07_bak").fetchall()]
ph = ",".join("?"*len(ids))
print("\nD449 备份里 pickable=1 的题：")
for x in c.execute(f"SELECT id,pickable,is_final,opts_bad,has_answer,qtype,substr(stem,1,30) FROM questions WHERE id IN ({ph}) AND pickable=1", ids).fetchall():
    print(" ", x)

# 589 标坏题当前 pickable 分布
print("\nopts_bad=1 的 589 条 pickable 分布：")
for x in c.execute(f"SELECT pickable,COUNT(*) FROM questions WHERE id IN ({ph}) AND opts_bad=1 GROUP BY pickable", ids).fetchall():
    print("  pickable=", x[0], "n=", x[1])

# 全库 pickable=0 的题是否都还能按题号 /q/<id> 直查（不删库验证）
print("\n全库计数：")
print("  总题", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("  pickable=1", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("  opts_bad=1", c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
c.close()
