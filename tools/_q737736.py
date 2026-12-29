# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid, seq, stem in c.execute("select id,seq,substr(stem,1,150) from questions where resource_id=737736 order by seq limit 8"):
    print("seq%-3s | %s" % (seq, (stem or "").replace(chr(10), " / ")))
print("--- 全池含 √( 的题 ---")
print(c.execute("select count(*) from questions where pickable=1 and stem like '%√(%'").fetchone()[0])
print("--- 全池含 (1)/(3) 这类嵌套分数 ---")
print(c.execute("select count(*) from questions where pickable=1 and stem like '%(1)/(%'").fetchone()[0])
