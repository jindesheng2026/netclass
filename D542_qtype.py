# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for rid in (737664,738443,737808,738416):
    rows=c.execute('SELECT qtype,count(*) n FROM questions WHERE resource_id=? GROUP BY qtype',(rid,)).fetchall()
    print(rid,[(r['qtype'],r['n']) for r in rows])
# 6729 同卷 seq 附近题
print('---737664 seq8-10---')
for r in c.execute("SELECT id,seq,qtype,substr(stem,1,30) s FROM questions WHERE resource_id=737664 AND seq BETWEEN 8 AND 10 ORDER BY seq"):
    print(r['id'],r['seq'],r['qtype'],r['s'])
c.close()
