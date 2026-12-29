# -*- coding: utf-8 -*-
import sqlite3, collections
con = sqlite3.connect("file:E:/jin/netclass/data/app.db?mode=ro", uri=True)
rows = con.execute("""SELECT code, action, count(*) FROM q_review_log
    WHERE NOT EXISTS (SELECT 1 FROM questions q WHERE q.id=q_review_log.qid)
    GROUP BY code, action ORDER BY 3 DESC""").fetchall()
tot = 0
for code, act, n in rows:
    print(f"  {code} / {act}: {n}"); tot += n
print("孤儿合计", tot)
# 本次备份表是否有对应
bak = con.execute("SELECT count(*) FROM _pool_del_bak_full").fetchone()[0]
print("本次备份表", bak)
con.close()
