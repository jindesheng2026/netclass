# -*- coding: utf-8 -*-
"""先确认这些无主目录真的没被任何题引用，再列清单（不删）"""
import sqlite3, os, json, re, sys, time
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
dbids=set(str(r[0]) for r in con.execute("select id from resources"))
root=r"E:\jin\netclass\data\media"
orphan=[e.name for e in os.scandir(root) if e.is_dir() and e.name not in dbids]
print("无主目录:", len(orphan), "样例:", orphan[:5])
for nm in orphan[:2]:
    p=os.path.join(root,nm)
    fs=[f.name for f in os.scandir(p) if f.is_file()][:5]
    print("  内容", nm, fs, "子目录:", [d.name for d in os.scandir(p) if d.is_dir()][:3])
# 全库引用收集
t=time.time(); ref=set()
IMG=re.compile(r'【(?:IMG|FIG):([^】]+)】')
n=0
for r in con.execute("select stem, images, analysis from questions"):
    n+=1
    for col in (r["stem"], r["analysis"]):
        if col:
            for m in IMG.finditer(col):
                ref.add(m.group(1).split("/")[0])
    if r["images"]:
        try:
            for x in json.loads(r["images"]):
                s=x if isinstance(x,str) else (x.get("path") or "")
                if s: ref.add(s.replace("\\","/").split("/")[0])
        except Exception: pass
print("扫描 %d 题，引用目录 %d 个，%.0fs" % (n, len(ref), time.time()-t))
danger=[d for d in orphan if d in ref]
safe=[d for d in orphan if d not in ref]
print("其中被题目引用(不能删):", len(danger), danger[:5])
print("确认可删:", len(safe))
json.dump(safe, open(r"E:\jin\netclass\data\backup\_orphan_media_20261206.json","w"), ensure_ascii=False)
