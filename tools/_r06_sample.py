# -*- coding: utf-8 -*-
import sqlite3, json, random
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,stem,options,answer,images FROM questions "
                 "WHERE images IS NOT NULL AND images<>'' AND images<>'[]' AND has_answer=1 "
                 "AND LENGTH(REPLACE(stem,' ',''))<15").fetchall()
print('池 %d' % len(rows))
random.seed(1)
for r in random.sample(rows, 6):
    ims = json.loads(r['images']) if r['images'] else []
    print('---#%d rid=%d' % (r['id'], r['resource_id']))
    print('stem:', (r['stem'] or '').replace('\n', ' ')[:60])
    print('ans:', (r['answer'] or '')[:40])
    for im in ims[:2]:
        print('IMG:', r'E:\jin\netclass\data\media\%d\%s' % (r['resource_id'], im))
