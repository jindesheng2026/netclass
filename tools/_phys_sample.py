# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.seq, substr(replace(q.stem,char(10),' '),1,150), q.score
from questions q join resources r on q.resource_id=r.id
where r.subject='物理' and q.qtype='solve' order by random() limit 18""").fetchall()
for r in rows: print(r[0], "|", r[1], "|", r[2], "|", r[3])
