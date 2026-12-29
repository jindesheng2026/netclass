# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")

# 备份表结构
for t in ("_p07_bak","_o26_bak","_q05_bak"):
    cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})").fetchall()]
    print(t, cols)

# #2184979 quality_flags
print("\n#2184979 flags:")
for x in c.execute("SELECT flag,sev,detail,source,active FROM quality_flags WHERE qid=2184979").fetchall():
    print(" ", x)

# D449 备份涉及的题当前状态
print("\n=== _p07_bak 涉及题当前状态 ===")
ids = [r[0] for r in c.execute("SELECT DISTINCT id FROM _p07_bak").fetchall()]
print("备份题数:", len(ids))
ph = ",".join("?"*len(ids))
stat = c.execute(f"""SELECT
  COUNT(*) n,
  SUM(pickable=1) pick,
  SUM(is_final=1) final,
  SUM(COALESCE(opts_bad,0)=1) bad,
  SUM(COALESCE(cond_bad,0)=1) cond,
  SUM(COALESCE(txt_bad,0)=1) txt,
  SUM(has_answer=1) ans
  FROM questions WHERE id IN ({ph})""", ids).fetchone()
print("n/pick/final/opts_bad/cond_bad/txt_bad/ans:", stat)

# 这些题里挂 active quality_flags 的数量
fl = c.execute(f"SELECT COUNT(DISTINCT qid) FROM quality_flags WHERE active=1 AND qid IN ({ph})", ids).fetchone()[0]
print("挂 active flag 的题数:", fl)
c.close()
