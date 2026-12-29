import sqlite3, json
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=60); c.row_factory=sqlite3.Row
qid=1286136
q=c.execute("select * from questions where id=?", (qid,)).fetchone()
if not q: print("NOT FOUND"); raise SystemExit
r=c.execute("select id,name,subject,grade,path,question_count,answer_count,is_answer_key,parse_status,quality from resources where id=?", (q["resource_id"],)).fetchone()
print("== questions ==")
for k in q.keys():
    v=q[k]
    if v is None: continue
    s=str(v); 
    if len(s)>900: s=s[:900]+"…"
    print(f"{k}: {s}")
print("== flags ==")
for f in c.execute("select flag,sev,detail,source,active from quality_flags where qid=?",(qid,)): print(dict(f))
print("== resource =="); print(dict(r))
print("== 同卷图片引用 ==")
for s in c.execute("select id,seq,qtype,images,substr(stem,1,70) st from questions where resource_id=? order by seq",(q["resource_id"],)):
    print(dict(s))
