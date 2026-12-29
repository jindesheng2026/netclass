# -*- coding: utf-8 -*-
import sqlite3, datetime
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
n = c.execute("select count(*) from questions where resource_id=? and pickable=1", (45478,)).fetchone()[0]
c.execute("update questions set pickable=0 where resource_id=?", (45478,))
c.execute("insert or replace into pool_block(rid,level,reason,added,note,active) values(?,?,?,?,?,1)",
          (45478, "C", "答案卷：题干公式全为字体映射乱码，无有效答案",
           datetime.date.today().isoformat(), "#1951532 排查时发现"))
c.commit()
print("45478 出池", n, "题；池内剩",
      c.execute("select count(*) from questions where pickable=1").fetchone()[0])
