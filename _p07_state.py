# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

# opts_bad old/new 取值分布
print("=== opts_bad old/new 分布 ===")
for r in c.execute("SELECT old,new,COUNT(*) n FROM _p07_bak WHERE field='opts_bad' GROUP BY old,new"):
    print(f"  old={r['old']!r} new={r['new']!r}: {r['n']}")

print("\n=== txt_reason old/new 样本 ===")
for r in c.execute("SELECT old,new,COUNT(*) n FROM _p07_bak WHERE field='txt_reason' GROUP BY old,new ORDER BY n DESC LIMIT 10"):
    print(f"  n={r['n']} old={str(r['old'])[:30]!r} new={str(r['new'])[:60]!r}")

# 这批 589 题当前状态
ids=[r['id'] for r in c.execute("SELECT DISTINCT id FROM _p07_bak WHERE field='opts_bad'")]
print("\nopts_bad 批次题数:",len(ids))
ph=",".join("?"*len(ids))
cur=c.execute(f"""SELECT
  COUNT(*) total,
  SUM(CASE WHEN COALESCE(opts_bad,0)<>0 THEN 1 ELSE 0 END) bad_now,
  SUM(CASE WHEN pickable=1 THEN 1 ELSE 0 END) pk,
  SUM(CASE WHEN is_final=1 THEN 1 ELSE 0 END) fin,
  SUM(CASE WHEN has_answer=1 THEN 1 ELSE 0 END) ha,
  SUM(CASE WHEN pickable=1 AND is_final=1 AND has_answer=1 AND COALESCE(opts_bad,0)=0 THEN 1 ELSE 0 END) inpool
  FROM questions WHERE id IN ({ph})""",ids).fetchone()
print("当前状态: total",cur['total'],"| opts_bad≠0:",cur['bad_now'],"| pickable:",cur['pk'],"| is_final:",cur['fin'],"| has_answer:",cur['ha'],"| 可组卷在池:",cur['inpool'])

# qtype 分布
print("\n=== qtype 分布（当前库）===")
for r in c.execute(f"SELECT qtype,COUNT(*) n FROM questions WHERE id IN ({ph}) GROUP BY qtype ORDER BY n DESC",ids):
    print(f"  {r['qtype']}: {r['n']}")
c.close()
