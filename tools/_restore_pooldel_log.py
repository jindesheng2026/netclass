# -*- coding: utf-8 -*-
"""为本轮删除的 413 条补 q_review_log purge 留痕（code POOLDEL），从 _pool_del_bak_full 取。"""
import sqlite3, datetime
con = sqlite3.connect("E:/jin/netclass/data/app.db", timeout=120)
con.execute("PRAGMA busy_timeout=300000")

rows = con.execute("SELECT qid,rid,src,at FROM _pool_del_bak_full").fetchall()
exist = {(r[0], r[1]) for r in con.execute("SELECT qid,code FROM q_review_log WHERE code='POOLDEL'")}
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ins = 0
for qid, rid, src, at in rows:
    if (qid, "POOLDEL") in exist: continue
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (qid, rid, "POOLDEL", "purge", f"在池复判物理删除：{src}", 2, at or now))
    ins += 1
con.commit()
print("补 POOLDEL 留痕", ins)
print("POOLDEL 现有", con.execute("SELECT count(*) FROM q_review_log WHERE code='POOLDEL'").fetchone()[0])

q1 = lambda s: con.execute(s).fetchone()[0]
print("总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))
con.close()
