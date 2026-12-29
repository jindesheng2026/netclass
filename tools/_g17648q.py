# -*- coding: utf-8 -*-
import sqlite3, json, os, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
BAD = ["g17648_p2_11.png","g17648_p3_13.png","g17648_p4_14.png","g17648_p4_15.png","g17648_p5_17.png","g17648_p5_18.png","g17648_p5_19.png"]
rows = c.execute("select id,seq,qtype,stem,images from questions where resource_id=17648 order by seq").fetchall()
for qid, seq, qt, stem, imgs in rows:
    try: arr = json.loads(imgs or '[]')
    except Exception: arr = []
    if any(f in BAD for f in arr):
        s = re.sub(r'【IMG:([^】]+)】', '[IMG>\\1]', stem or '')
        s = s.replace('\n',' ')
        print("qid", qid, "seq", seq, qt, "| 图:", arr)
        print("   题干:", s[:260])
        print()
