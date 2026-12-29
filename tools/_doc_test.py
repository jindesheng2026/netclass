# -*- coding: utf-8 -*-
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db
import textkit

rows = db.qall("SELECT id,name,path,ext FROM resources WHERE parse_status='failed' AND ext='.doc' ORDER BY id LIMIT 3")
for r in rows:
    print(r["id"], (r["name"] or "")[:44], "文件在" if os.path.exists(r["path"]) else "文件缺")
    t = time.time()
    try:
        lines = textkit.extract_text_lines(r["path"])[0]
        print("   行数 %d 用时 %.1fs" % (len(lines), time.time() - t))
        for x in lines[:6]:
            print("   |", re.sub(r"【IMG:[^】]*】", "[图]", x)[:80])
    except Exception as e:
        print("   读取失败", type(e).__name__, e)
