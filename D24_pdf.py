# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, fitz
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
jobs={
 636713:('三大改造','初步建立'),
 643863:('骑摩托车','头盔'),
 646376:('社区居民','宣传交通'),
 647368:('征求意见','科学立法'),
 648118:('查理','加冕'),
 653950:('伪造','身份证'),
 761698:('君主权威','中央集权'),
 634331:('泡沫状','尿蛋白'),
}
for q,(k1,k2) in jobs.items():
    r=db.execute("SELECT resource_id,stem FROM questions WHERE id=?",(q,)).fetchone()
    src=db.execute("SELECT path FROM resources WHERE id=?",(r[0],)).fetchone()
    p=src[0]
    if not os.path.exists(p):
        print(f"#{q} 缺文件 {p}"); continue
    doc=fitz.open(p); hit=None
    for pg in doc:
        t=pg.get_text()
        if k1 in t and k2 in t: hit=t; break
    print("="*70); print(f"#{q} hit={'Y' if hit else 'N'}")
    if hit:
        i=hit.find(k1); print(hit[max(0,i-60):i+260].replace('\n','|'))
    doc.close()
db.close()
