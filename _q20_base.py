import sqlite3, os, hashlib
# app.py 指纹（引擎代码未改）
p = r"E:\jin\netclass\app.py"
h = hashlib.md5(open(p,"rb").read()).hexdigest()[:12]
print("app.py md5:", h, "mtime:", os.path.getmtime(p))
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900)
cur=c.cursor()
print("全库:",cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("pickable=1:",cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("is_final=1:",cur.execute("SELECT COUNT(*) FROM questions WHERE is_final=1").fetchone()[0])
print("opts_bad:",cur.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
print("备份行数:",cur.execute("SELECT COUNT(*) FROM _q05_bak").fetchone()[0])
c.close()
