# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
miss=[('13401','p13401_003.png','qr'),('18421','p18423_414.png','qr'),('18423','p18423_414.png','qr'),
('57347','p57347_062.png','qr'),('729242','p729242_p20_2.png','qr'),('730408','p730408_328.png','qr'),
('733234','p733234_692.png','qr'),('733234','p733234_776.png','qr'),('733234','p733234_779.png','qr'),
('733471','p733471_267.png','qr'),('733897','p733897_3100.png','qr'),('733897','p733897_3190.png','qr'),
('733897','p733897_3193.png','qr'),('733953','p733953_3100.png','qr'),('733953','p733953_3190.png','qr'),
('733953','p733953_3193.png','qr'),('733967','p733967_1381.png','qr'),('734645','p734645_x23_2_54.png','qr'),
('734780','p734780_p22_2.png','band'),('736876','p736876_p3_2.png','qr'),('737190','p737190_873.png','qr'),
('737190','p737190_876.png','qr'),('738166','p738166_p7_5.png','qr')]
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ref=collections.defaultdict(list)
for r in c.execute('SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>""'):
    for fn in re.findall(r'[^\s"\[\],]+\.png',r['images'] or ''): ref[fn].append(r['id'])
for rid,f,cl in miss:
    qs=ref.get(f,[])
    print(cl,rid,f,'qids=',qs)
c.close()
