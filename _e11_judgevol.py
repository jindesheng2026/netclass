# -*- coding: utf-8 -*-
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rs = c.execute("SELECT resource_id,count(*) c FROM questions WHERE qtype='judge' AND answer!='' "
                   "GROUP BY resource_id ORDER BY c DESC LIMIT 6").fetchall()
    for r in rs:
        print(r[0], r[1])
