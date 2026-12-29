# -*- coding: utf-8 -*-
import sqlite3, csv, os
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
OUT1 = r'E:\jin\netclass\data\export\IMG文件名修复台账_20261212.csv'
OUT2 = r'E:\jin\netclass\data\export\跨页串图_处置3条_20261212.csv'
rows = c.execute('select qid,rid,stem_old from _imgname_sup_bak').fetchall()
with open(OUT1, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', '修复后', '修复签到'])
    for qid, rid, stem in rows:
        old = [x for x in (stem or u'').split() if u'_x²_' in x or u'_x³_' in x]
        new = [x.replace(u'²', u'2').replace(u'³', u'3') for x in old]
        w.writerow([qid, rid, ' '.join(new)[:200], ' '.join(old)[:200]])
rows2 = c.execute('select qid,rid,img,stem_old from _img_cross_bak').fetchall()
with open(OUT2, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', '摘掉的图', '摘前题干'])
    for qid, rid, img, stem in rows2:
        w.writerow([qid, rid, img, (stem or u'').replace(u'\n', ' ')[:200]])
print(len(rows), len(rows2), OUT1, OUT2)
