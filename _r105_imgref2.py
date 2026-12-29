# -*- coding: utf-8 -*-
import sqlite3, re, os, collections
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
d=con.execute("SELECT analysis FROM questions WHERE id='2205610'").fetchone()
print('ana IMG=',re.findall(r'【IMG:([^】]*)】',d['analysis'] or ''))
print('ana 长度',len(d['analysis'] or ''))
m=r'E:\jin\netclass\data\media\739533'
files=os.listdir(m)
bypage=collections.defaultdict(list)
for f in files:
    pg=re.match(r'p739533_p(\d+)_',f)
    if pg: bypage[int(pg.group(1))].append(f)
print('页数分布',dict(sorted(bypage.items())))
# 该卷所有题 seq 与 images 引用
rows=con.execute("SELECT id,seq,images,stem FROM questions WHERE resource_id=739533 ORDER BY seq").fetchall()
print('卷内题数',len(rows))
noimg=sum(1 for r in rows if not (r['images'] or '').strip())
print('images 为空',noimg)
con.close()
