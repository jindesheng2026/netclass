# -*- coding: utf-8 -*-
import sys, re, json, collections
sys.path.insert(0, r"E:\jin\netclass")
import db
PAT = re.compile(r"[A-Za-z][0-9]+")
def bad(t):
    if not t: return []
    out=[]
    for m in PAT.finditer(t):
        s,e=m.span()
        nxt = t[e:e+1]
        # 排除普通算术：数字后紧跟字母（如 2x）、或前面已经是数字（3x2y 的 3x 不算）
        if nxt and nxt.isalpha():      # x2y → 是上标
            out.append(m.group(0))
        elif nxt in ("＝","=","）",")","与","　"," ") or e==len(t):
            out.append(m.group(0))
    return out
rows = db.qall("select id,resource_id,stem,options,analysis from questions where pickable=1")
cnt=collections.Counter(); qids=set(); rids=set(); exam=[]
for r in rows:
    hs=[]
    for f in ("stem","options","analysis"):
        h=bad(r[f])
        if h:
            cnt[f]+=len(h); hs+= [(f,x) for x in h]
    if hs:
        qids.add(r["id"]); rids.add(r["resource_id"])
        if len(exam)<12: exam.append((r["id"],r["resource_id"],hs[:4],(r["stem"] or "")[:44]))
print("池内题 %d，命中题 %d，命中卷 %d"%(len(rows),len(qids),len(rids)))
print("按字段:",dict(cnt))
print("合计处:",sum(cnt.values()))
for e in exam: print("  ",e)
