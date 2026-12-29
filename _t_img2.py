import sqlite3, re, os, sys
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=120)
pat=re.compile(r"(p\d+_x)[²³](_)")
tot=0; byf={"stem":0,"options":0,"answer":0,"analysis":0}
for fld in byf:
    for (s,) in c.execute(f"select {fld} from questions where {fld} like '%_x²_%' or {fld} like '%_x³_%'"):
        n=len(pat.findall(s or "")); byf[fld]+=n
print("字段含 x²/x³ 文件名的引用数:", byf)
sys.path.insert(0,".")
import review_kit as RK
for qid in (1286135,1286136):
    row=c.execute("select * from questions where id=?",(qid,)).fetchone()
    cols=[d[1] for d in c.execute("PRAGMA table_info(questions)")]
    q=dict(zip(cols,row))
    f=RK.render_crop(q["resource_id"],q,dpi=170)
    print(qid,"->",f, os.path.join(RK.CACHE,f) if f else None)
