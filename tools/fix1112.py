# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.execute("update resources set dup_of=NULL where id=1112")
c.execute("update resources set dup_of='1112' where id=17143")
c.commit()
for r in c.execute("select id,dup_of from resources where id in (1112,1597,17143)"):
    print(r)
c.close()
