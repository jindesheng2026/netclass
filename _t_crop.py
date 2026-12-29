import sqlite3, os, sys
sys.path.insert(0,".")
import review_kit as RK
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=60); c.row_factory=sqlite3.Row
q=dict(c.execute("select * from questions where id=1943475").fetchone())
rid=q["resource_id"]
out=RK.render_crop(rid,q,dpi=170)
print("render_crop ->",out)
if out: print("abs:", os.path.join(RK.CACHE,out))
else:
    for p in range(1,6):
        f=RK.render_page(rid,p)
        print("page",p,f)
