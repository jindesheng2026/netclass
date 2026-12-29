# -*- coding: utf-8 -*-
import csv, os, sqlite3, re, json
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
ids=['1859734','1860115','1860117','1860124','1859732','2175710']
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
for q in ids:
    r=con.execute("SELECT id,resource_id,stem,images FROM questions WHERE id=?",(q,)).fetchone()
    if not r: continue
    d=os.path.join(MEDIA,str(r['resource_id']))
    imgs=re.findall(r'【IMG:([^】]*)】',(r['stem'] or '')+(r['images'] or ''))
    names=os.listdir(d) if os.path.isdir(d) else []
    print(f"\n#{r['id']} rid{r['resource_id']} 目录图 {len(names)}")
    print('  题干图引用:',imgs)
    print('  目录:',[n for n in names][:8])
con.close()
