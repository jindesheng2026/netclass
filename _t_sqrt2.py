import sqlite3, csv, random
DB=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(DB,timeout=120)
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\sqrt_lost_out_dry_20261212.csv",encoding="utf-8-sig")))
print("总",len(rows))
k2=[r for r in rows if r["hit"]=="K2解析"]
k13=[r for r in rows if r["hit"] in ("K1语境","K3题干","K1语境|K2解析","K2解析|K3题干")]
print("K2单独",len(k2),"K1/K3",len(k13))
# 选项含 √ 或 IMG 的比例
n_opt=0
for r in rows:
    q=c.execute("select options,images from questions where id=?",(r["qid"],)).fetchone()
    o=q[0] or ""; im=q[1] or ""
    if "√" in o or "IMG" in o or (im not in ("","[]") and '"p' in im): n_opt+=1
print("强档中 options含√/IMG 或 images 非空的:",n_opt, "%.1f%%"%(100*n_opt/len(rows)))
print()
random.seed(7)
print("=== K2 单独抽样 10 ===")
for r in random.sample(k2,10):
    print(r["qid"],r["rid"],"|",r["stem"][:110])
    print("    ana:",r["ana_head"][:70])
print()
print("=== K1/K3 抽样 10 ===")
for r in random.sample(k13,10):
    print(r["qid"],r["rid"],"|",r["stem"][:110])
