# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
IDS = [1872964, 1872967, 1872968, 1872969, 1872970]
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("create table if not exists _q187_bak as select * from questions where 0")
    for qid in IDS:
        c.execute("insert into _q187_bak select * from questions where id=? and id not in (select id from _q187_bak)", (qid,))
    if a.apply:
        for qid in IDS:
            c.execute("update questions set pickable=0 where id=?", (qid,))
        c.commit()
        print("APPLIED 出池", len(IDS))
    else:
        print("DRY: 待出池", len(IDS))
    n = c.execute("select count(*) from _q187_bak").fetchone()[0]
    print("bak 行:", n)
