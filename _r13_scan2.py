import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
pat=re.compile(r"(?:[A-Za-z] ){3,}")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select q.id,q.stem,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and length(q.stem)>60 and (r.subject is null or r.subject not like '%英语%')").fetchall()
hit=[]
for r in rows:
    s=r["stem"] or ""
    if pat.search(s) and "【IMG:" not in s[:120]:
        hit.append(r["id"])
print("非英语卷 且 stem 前段有≥3连续单字母、无图:",len(hit))
json.dump(hit,open(r"E:\jin\netclass\data\export\图标字符化_20261214.json","w"),ensure_ascii=False)
for r in rows[:0]: pass
cnt=0
for r in rows:
    if r["id"] in hit[:8]:
        print(" ",r["id"],(r["stem"] or "")[:80].replace("\n"," "))
