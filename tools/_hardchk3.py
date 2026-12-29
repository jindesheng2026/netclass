# -*- coding: utf-8 -*-
import os, csv, sqlite3
for rid in ["17226","17227"]:
    d = r"E:\jin\netclass\data\media\%s" % rid
    if os.path.isdir(d):
        ns = os.listdir(d)
        print(rid, "文件数", len(ns), "前缀样本", ns[:5])
        for fn in ["p17226_002.png","p17226_003.png","p17226_174.png","p17226_199.png"]:
            print("   ", fn, os.path.exists(os.path.join(d,fn)))
    else:
        print(rid, "目录不存在")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in ["17226","17227"]:
    r = c.execute("select id,name,subject,size,question_count,parse_status,dup_of,quality from resources where id=?", (rid,)).fetchone()
    print(rid, r)
