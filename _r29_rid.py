# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")

r = c.execute("SELECT id,name,subject,grade,stage,internal_only,dup_of,quality FROM resources WHERE id=734493").fetchone()
print("资源 734493:", r)

pb = c.execute("SELECT rid,active FROM pool_block WHERE rid=734493").fetchall()
print("pool_block:", pb)

# 模拟组卷候选 where（QUERY_WHERE 核心），看本题是否被排除
row = c.execute("""SELECT q.id, q.pickable, q.opts_bad, q.cond_bad, q.has_answer, q.is_final,
  r.internal_only, r.dup_of, r.quality,
  (SELECT COUNT(*) FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1) blocked
  FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=2184979""").fetchone()
print("\n本题组卷闸:", row)

# 同卷其他题在池情况
print("\n卷 734493 题数 / pickable=1 / opts_bad=1:")
print(c.execute("SELECT COUNT(*), SUM(pickable=1), SUM(COALESCE(opts_bad,0)=1) FROM questions WHERE resource_id=734493").fetchone())
c.close()
