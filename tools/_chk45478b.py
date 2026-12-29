# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in (45478, 731092):
    tot, bad, noans = c.execute(
        "select count(*), sum(case when stem like ? then 1 else 0 end), sum(case when coalesce(answer,'')='' then 1 else 0 end)"
        " from questions where resource_id=?", (chr(0) + "%", rid)).fetchone()
    tot2 = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    print("rid", rid, "总题", tot, "池内", tot2, "含\\x00", bad, "无答案", noans)
    for qid, seq, stem in c.execute("select id,seq,substr(stem,1,110) from questions where resource_id=? and pickable=1 order by seq limit 3", (rid,)):
        print("   seq%s | %s" % (seq, (stem or "").replace(chr(10), " ⏎ ")))
