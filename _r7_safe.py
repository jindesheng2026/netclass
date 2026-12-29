# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
PAT = re.compile(r"\s*[^\s　]{0,40}（(学生版|解析版)）\s*$|\s*第\s*\d+\s*页\s*共?\s*\d*\s*页\s*$|\s*微信公众号[：:][^　]{0,20}\s*$")
rows = db.qall("select id,resource_id,stem from questions where pickable=1")
safe=[]; rids=set()
for r in rows:
    t=(r["stem"] or "").rstrip()
    if len(t)<12: continue
    m=PAT.search(t[-60:])
    if m and m.end()>=len(t)-2:
        safe.append((r["id"],r["resource_id"],m.group(0).strip()[-22:]))
        rids.add(r["resource_id"])
print("末位即页脚、可机械截断: %d 题 / %d 卷"%(len(safe),len(rids)))
for s in safe[:8]: print("  #%d rid%d ← 截掉「%s」"%s)
