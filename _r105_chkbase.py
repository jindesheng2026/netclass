# -*- coding: utf-8 -*-
import sqlite3, os
DB=r'E:\jin\netclass\data\app.db'
print('db exists', os.path.exists(DB), os.path.getsize(DB) if os.path.exists(DB) else 0)
c=sqlite3.connect(DB)
for label,sql in [("total","SELECT COUNT(*) FROM questions"),
                   ("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),
                   ("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label, c.execute(sql).fetchone()[0])
c.close()
