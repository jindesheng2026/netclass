import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
pat=re.compile(r"(?:[A-Za-z] ){3,}")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select id,stem from questions where pickable=1 and length(stem)>60").fetchall()
hit=[r["id"] for r in rows if pat.search(r["stem"] or "")]
print("stem 含≥3个连续单字母（图标被拆字符）:",len(hit),"of",len(rows))
json.dump(hit,open(r"E:\jin\netclass\data\export\图标字符化_20261214.json","w"),ensure_ascii=False)
for r in rows:
    if pat.search(r["stem"] or ""):
        print(" ",r["id"],(r["stem"] or "")[:70].replace("\n"," "))
        if len(hit)>4 and rows.index(r)>4000: break
