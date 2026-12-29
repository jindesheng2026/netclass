import sqlite3,sys
sys.path.insert(0,'.')
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=60)
c.row_factory=sqlite3.Row
qid=1943475
q=c.execute("select * from questions where id=?", (qid,)).fetchone()
if not q:
    print("NOT FOUND"); raise SystemExit
r=c.execute("select id,name,subject,grade,path,is_answer_key,src_noans,answer_count,question_count,parse_status,quality from resources where id=?", (q["resource_id"],)).fetchone()
print("== questions ==")
for k in q.keys():
    v=q[k]
    if v is None: continue
    s=str(v).replace("\n","\\n")
    if len(s)>600: s=s[:600]+"…"
    print(f"{k}: {s}")
print("== flags ==")
for f in c.execute("select flag,sev,detail,source,active,detected_at from quality_flags where qid=?", (qid,)):
    print(dict(f))
print("== resource ==")
print(dict(r) if r else None)
print("== siblings ==")
for s in c.execute("select id,seq,qtype,pickable,has_answer,substr(stem,1,40) st from questions where resource_id=? order by seq limit 30", (q["resource_id"],)):
    print(dict(s))
