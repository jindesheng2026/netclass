# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("SELECT id,stem,images,answer,analysis FROM questions WHERE resource_id=27548 ORDER BY id").fetchall()
for r in rows:
    imgs=re.findall(r'p27548_([^\]"]+)',r['images'] or '')
    print(r['id'],'imgs',imgs,'| stem:',(r['stem'] or '')[:46].replace('\n',' '))
c.close()
