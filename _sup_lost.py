import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
PAT=re.compile(r"(?<![0-9a-zA-Z])[0-9]*x([234])(?![0-9])")
# 只在 options 扫：选项里出现 x2/x4 裸写
rows=db.qall("select id,resource_id,options,answer from questions where pickable=1 and (options like '%x2%' or options like '%x4%')")
hit=[]
for r in rows:
    try: o=json.loads(r["options"] or "[]")
    except Exception: continue
    for t in o:
        if PAT.search(t or ""): hit.append((r["id"],r["resource_id"],t)); break
print("池内 options 含 x²/x⁴ 裸写", len(hit), "/ 候选", len(rows))
for h in hit[:6]: print("  ",h)
print()
s=db.qall("select id,resource_id,stem from questions where pickable=1 and (stem like '%x2%' or stem like '%x4%')")
sh=[(r["id"],r["resource_id"]) for r in s if PAT.search(r["stem"] or "")]
print("池内 stem 含裸写", len(sh), "/ 候选", len(s))
for h in sh[:5]: print("  ",h)
