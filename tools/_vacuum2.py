# -*- coding: utf-8 -*-
import sqlite3, time
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.isolation_level = None
t = time.time(); con.execute("VACUUM"); print("VACUUM %.0fs" % (time.time()-t))
con.close()
