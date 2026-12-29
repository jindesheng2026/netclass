# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rids = [r[0] for r in c.execute("select distinct resource_id from questions where pickable=1 and (stem like ? or stem like ?)", ("%𝑥𝑥%", "%𝑐𝑐%"))]
for rid in rids:
    n = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    bad = c.execute("select count(*) from questions where resource_id=? and pickable=1 and (stem like ? or stem like ? or stem like ?)",
                    (rid, "%𝑥𝑥%", "%𝑐𝑐%", "%√%")).fetchone()[0]
    nm = c.execute("select name from resources where id=?", (rid,)).fetchone()[0]
    print("rid %-7d 池内%3d 题  乱码%3d  %s" % (rid, n, bad, nm[:52]))
