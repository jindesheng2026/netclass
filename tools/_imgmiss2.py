import sqlite3, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
med=r"E:\jin\netclass\data\media"
miss=0; tot=0; bad=[]; n=0
for r in con.execute("select id,resource_id,stem from questions where pickable=1 and instr(stem,'【IMG:')>0 limit 30000"):
    n+=1
    for m in IMG.finditer(r["stem"]):
        rel=m.group(1).strip()
        p=os.path.join(med, str(r["resource_id"]), rel.replace("/", os.sep)) if "/" not in rel else os.path.join(med, rel.replace("/", os.sep))
        tot+=1
        if not os.path.exists(p):
            miss+=1
            if len(bad)<5: bad.append((r["id"], rel))
print("抽样 %d 题，引用 %d 处，缺失 %d 处 (%.2f%%)" % (n, tot, miss, 100.0*miss/max(tot,1)))
print("样例:", bad)
