# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("parse_status:", c.execute("select parse_status, count(*) from resources group by 1 order by 2 desc limit 8").fetchall())
print("题数>0 卷:", c.execute("select count(*) from resources where question_count>0").fetchone())
print("pickable 卷:", c.execute("select count(distinct resource_id) from questions where pickable=1").fetchone())
