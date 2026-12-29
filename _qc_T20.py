# -*- coding: utf-8 -*-
"""T20 旧版 FIG 标签 → IMG（图在盘上但 render_q 不认，等于页面丢图）"""
import sys, time
sys.path.insert(0, r"E:\jin\netclass")
import db
import sqlite3

APPLY = "--apply" in sys.argv
COLS = ("stem", "options", "answer", "analysis")
COND = " or ".join("%s like '%%【FIG:%%'" % c for c in COLS)

with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    t0 = time.time()
    rows = conn.execute("select id,resource_id,stem,options,answer,analysis from questions where " + COND).fetchall()
    print("命中 %d 行 / %.0fs" % (len(rows), time.time() - t0))
    per = {c: sum(1 for r in rows if "【FIG:" in (r[i + 2] or "")) for i, c in enumerate(COLS)}
    print("按字段", per)
    if not APPLY:
        print("dry：不写库（加 --apply 执行）")
        for r in rows[:3]:
            print(" ", r[0], (r[2] or "")[-60:].replace("\n", " "))
        sys.exit(0)

    conn.execute("drop table if exists _qc_T20_bak")
    conn.execute("create table _qc_T20_bak as select id,resource_id,stem,options,answer,analysis from questions where " + COND)
    print("备份 _qc_T20_bak =", conn.execute("select count(*) from _qc_T20_bak").fetchone()[0])

    sets, params = [], []
    for c in COLS:
        sets.append("%s=replace(%s,'【FIG:','【IMG:')" % (c, c))
    sql = "update questions set " + ",".join(sets) + " where " + COND
    conn.execute(sql)
    conn.commit()
    left = conn.execute("select count(*) from questions where " + COND).fetchone()[0]
    print("已修，残留 %d" % left)
