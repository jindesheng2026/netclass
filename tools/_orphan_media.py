import sqlite3, os, time, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
dbids=set(str(r[0]) for r in con.execute("select id from resources"))
root=r"E:\jin\netclass\data\media"
t0=time.time(); total=0; nf=0; cnt=0; sample=[]
with os.scandir(root) as it:
    for e in it:
        if not e.is_dir(): continue
        if e.name in dbids: continue
        cnt+=1
        if len(sample)<5: sample.append(e.name)
        for r_,_,fs in os.walk(e.path):
            for f in fs:
                try:
                    total+=os.path.getsize(os.path.join(r_,f)); nf+=1
                except OSError: pass
print("孤儿目录:", cnt, "文件:", nf, "合计 %.1f MB" % (total/1048576), "耗时 %.0fs"%(time.time()-t0))
print("样例:", sample)
