# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0, r"E:\jin\netclass")
import db
PAT = re.compile(r"故选[：:]\s*([A-H])")
rows = db.qall("select id,resource_id,answer,analysis from questions where pickable=1 and qtype='choice' and analysis like '%故选%'")
tot=0; bad=[]; rids=set()
for r in rows:
    a=(r["answer"] or "").strip().upper()
    if len(a)!=1 or a not in "ABCDEFGH": continue
    ms=PAT.findall(r["analysis"] or "")
    if not ms: continue
    tot+=1
    if ms[-1]!=a:
        bad.append((r["id"],r["resource_id"],a,ms[-1]))
        rids.add(r["resource_id"])
print("可判定单选题 %d，末句「故选」与答案不符 %d 题，涉 %d 卷"%(tot,len(bad),len(rids)))
for b in bad[:12]: print("  #%d rid%d 答案=%s 解析末句=%s"%b)
