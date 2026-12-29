# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for r in db.execute("SELECT id,stem,options FROM questions WHERE resource_id=736603 AND (stem LIKE '%𝑥%1%' OR options LIKE '%𝑥1%') LIMIT 6"):
    print('#%d'%r['id'], repr((r['stem'] or '')[:80]))
    print('   OPT',repr((r['options'] or '')[:120]))
db.close()
