import sqlite3, json, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
P=re.compile(r'\d\s*[oO]$')
n=0; ex=[]
for qid,o in cur.execute("select id,options from questions where pickable=1 and qtype='choice'"):
    try: a=json.loads(o or '[]')
    except Exception: continue
    if any(P.search(x.strip()) for x in a):
        n+=1
        if len(ex)<5: ex.append((qid,o[:50]))
print('选项仍以数字o结尾', n, ex)
