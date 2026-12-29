import sys, os, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select id,resource_id,answer,stem,options from questions where pickable=1 and answer is not null and length(answer)<=3").fetchall()
print("短答案(pickable=1, len<=3) 总数:",len(rows))
import collections
c=collections.Counter()
bad=[]
for r in rows:
    a=(r[2] or "").strip().replace(" ","")
    if a and not re.search(r"[0-9A-Za-z\u4e00-\u9fa5+\-/√]", a):
        bad.append(r); c[a]+=1
print("纯标点答案:",len(bad),"分布:",c.most_common(8))
# 分类：options 含图堆
noimg=0
for r in bad:
    if "【IMG:" not in (r[4] or ""): noimg+=1
print("其中 options 无图(更可能是纯抽取丢字):",noimg)
for r in bad[:12]:
    print(r[0],repr(r[2]),"|",(r[3] or "")[:60].replace("\n"," "),"| opt",(r[4] or "")[:50])
json.dump([b[0] for b in bad],open(r"E:\jin\netclass\data\export\答案为标点_20261214.json","w"),ensure_ascii=False)
print("清单已存 答案为标点_20261214.json")
