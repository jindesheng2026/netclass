import sqlite3,json,re
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
pat=re.compile(r"\([^()]{1,12}\)\s*/\s*\([^()]{1,12}\)")
seen=[]
for r in con.execute("select id,options,analysis from questions where pickable=1 and options is not null and options<>'[]' limit 60000"):
    try: o=json.loads(r["options"])
    except Exception: continue
    for v in o:
        if isinstance(v,str) and pat.search(v) and len(pat.search(v).group(0))>6:
            seen.append((r["id"], v[:80])); break
    if len(seen)>=5: break
for x in seen: print(x)
