# -*- coding: utf-8 -*-
import sqlite3, json
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
print('有图题', c.execute("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]'").fetchone()[0])
print('有图且有答案', c.execute("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' AND has_answer=1").fetchone()[0])
print('有图且题干<15字', c.execute("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' AND LENGTH(REPLACE(stem,' ',''))<15").fetchone()[0])
for r in c.execute("SELECT id,stem,images,answer FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' AND has_answer=1 LIMIT 3"):
    print(r['id'], (r['stem'] or '')[:40], r['images'][:120])
