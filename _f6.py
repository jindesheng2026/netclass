import sys, os, collections; sys.path.insert(0,r"E:\jin\netclass")
import db
Q=("select q.id,q.stem,r.path from questions q join resources r on r.id=q.resource_id "
   "where q.pickable=1 and q.stem not like '%【IMG:%' and (q.stem like '%折叠%' or q.stem like '%纸片%' or q.stem like '%对折%' or q.stem like '%翻折%') "
   "and r.subject='数学' and r.stage='初中' and length(q.stem)>25")
rows=db.qall(Q)
ext=collections.Counter(os.path.splitext((r["path"] or "").lower())[1] for r in rows)
print("总",len(rows),ext)
# 是否像讲义段（无题号特征：不含「？」「（）」「____」「求」「若」）
import re
lec=[r for r in rows if not re.search(r"[？?（）()]|___|求|若|已知|计算",r["stem"])]
print("像讲义段（无问句特征）", len(lec), "其中pdf", sum(1 for r in lec if (r["path"] or "").lower().endswith(".pdf")))
print()
for r in lec[:5]: print("  ", r["id"], (r["path"] or "")[-40:], "|", r["stem"][:70].replace("\n"," "))
