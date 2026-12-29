import sys, re, json, difflib
sys.path.insert(0, r"E:\jin\netclass")
import db
plan=json.load(open(r"E:\jin\netclass\data\export\_r663_plan.json",encoding="utf-8"))
def N(s): return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]","",s or "")
rows=db.qall("select id,seq,stem,answer,pickable,has_answer from questions where resource_id=731663 order by id")
print("旧行",len(rows))
for r in rows:
    nb=N(r["stem"])[:60]
    best=max(plan, key=lambda p: difflib.SequenceMatcher(None, nb, N(p["stem"])[:60]).ratio())
    rt=difflib.SequenceMatcher(None, nb, N(best["stem"])[:60]).ratio()
    print("id=%s seq=%s pick=%s ha=%s 相似%.2f -> S%d-%d | 旧:%s" %
          (r["id"],r["seq"],r["pickable"],r["has_answer"],rt,best["sec"],best["no"], re.sub(r"\s+"," ",r["stem"])[:36]))
    print("     新:%s" % re.sub(r"\s+"," ",best["stem"])[:36])
