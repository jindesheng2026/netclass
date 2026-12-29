# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, pymupdf
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
jobs={
 636713:('三大改造','私有制'),643863:('骑摩托车','头盔'),646376:('社区居民','交通'),
 647368:('征求意见','立法'),648118:('查理','加冕'),653950:('伪造','身份证'),
 761698:('君主权威','集权'),634331:('泡沫状','尿蛋白'),645015:('债务纠纷','重伤'),
 1574682:('硬度比合金','刻画'),1585567:('硫酸铜','变红'),1626082:('涤纶','羊毛'),1985755:('水和过氧化氢','二氧化锰'),
}
for q,(k1,k2) in jobs.items():
    r=db.execute("SELECT resource_id,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    src=db.execute("SELECT path FROM resources WHERE id=?",(r[0],)).fetchone()
    p=src[0]
    if not os.path.exists(p): print(f"#{q} 缺文件"); continue
    doc=pymupdf.open(p); ansline=None
    for pg in doc:
        t=pg.get_text()
        if k1 in t and k2 in t:
            i=t.find(k1); seg=t[i:i+400]
            m=re.search(r'【答案】\s*([ABCD])',seg)
            ansline=m.group(1) if m else '?'
            break
    print(f"#{q} 库内={r[1]!r} 正本答案={ansline} 解析={'有' if r[2] and r[2].strip() else '无'}")
    doc.close()
db.close()
