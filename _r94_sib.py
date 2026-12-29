# -*- coding: utf-8 -*-
import sqlite3, re, os
DB=r"E:\jin\netclass\data\app.db"
IDS=["1271974","1272093","1282443","1292774","1864612","1968495","1288704","1696682"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
def norm(n):
    n=os.path.splitext(n or "")[0]
    for k in ["学生版","原卷版","解析版","教师版","答案版","含答案","参考答案","试卷","试题"]:
        n=n.replace(k,"")
    return re.sub(r"[（）()\s·—\-_]","",n)
for i in IDS:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.analysis,r.name,r.path FROM questions q
        LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    if not r: continue
    base=norm(r["name"])
    sib=cur.execute("SELECT id,name,path FROM resources").fetchall()
    matches=[]
    for s in sib:
        if s["id"]==r["resource_id"]: continue
        if norm(s["name"]) and (norm(s["name"])==base or norm(s["name"]) in base or base in norm(s["name"])):
            nq=cur.execute("SELECT COUNT(*) c, SUM(CASE WHEN analysis IS NOT NULL AND analysis!='' THEN 1 ELSE 0 END) na FROM questions WHERE resource_id=?",(s["id"],)).fetchone()
            matches.append((s["id"],s["name"],nq["c"],nq["na"]))
    print("="*95)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} 本卷解析空={not (r['analysis'] or '').strip()}")
    print(" 源:",r["name"])
    if matches:
        for m in matches: print("  同源副本:",m[0],"题",m[2],"带解析",m[3],"|",m[1])
    else:
        print(" 库内无同源副本")
con.close()
