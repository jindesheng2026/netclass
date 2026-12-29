# -*- coding: utf-8 -*-
import sqlite3, csv, os, gzip, json, shutil, sys, time
sys.stdout.reconfigure(encoding="utf-8")
DB=r"E:\jin\netclass\data\app.db"
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\高疑卷42_20261206.csv",encoding="utf-8-sig")))
keep={737615,730523,35619,35988}
rids=[int(r["卷号"]) for r in rows if int(r["卷号"]) not in keep]
print("下架卷:", len(rids))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=time.strftime("%Y%m%d_%H%M%S")
q=",".join("?"*len(rids))
# 备份 questions
bk=r"E:\jin\netclass\data\backup\_hi42_del_%s.jsonl.gz" % ts
qs=cur.execute("select * from questions where resource_id in (%s)" % q, rids).fetchall()
with gzip.open(bk,"wt",encoding="utf-8") as f:
    for r in qs: f.write(json.dumps(dict(r),ensure_ascii=False)+"\n")
# 备份 resources
bk2=r"E:\jin\netclass\data\backup\_hi42_res_%s.jsonl" % ts
rs=cur.execute("select * from resources where id in (%s)" % q, rids).fetchall()
with open(bk2,"w",encoding="utf-8") as f:
    for r in rs: f.write(json.dumps(dict(r),ensure_ascii=False)+"\n")
print("备份 题 %d 行 %.1f MB / 卷 %d 行" % (len(qs), os.path.getsize(bk)/1048576, len(rs)))
# 删除
cur.execute("create temp table _d(rid integer primary key)")
cur.executemany("insert into _d values(?)",[(r,) for r in rids])
cur.execute("create temp table _q(id integer primary key)")
cur.execute("insert into _q select id from questions where resource_id in (select rid from _d)")
nq=cur.execute("select count(*) from _q").fetchone()[0]
cur.execute("delete from manual_block where qid in (select id from _q)")
cur.execute("delete from question_fp where qid in (select id from _q)")
cur.execute("delete from questions where id in (select id from _q)")
cur.execute("delete from pool_block where rid in (select rid from _d)")
cur.execute("delete from resources where id in (select rid from _d)")
con.commit()
print("已删 题 %d 卷 %d" % (nq, len(rids)))
# 媒体
med=r"E:\jin\netclass\data\media"; size=0; nf=0; nd=0
for r in rids:
    p=os.path.join(med,str(r))
    if os.path.isdir(p):
        for root,_,fs in os.walk(p):
            for fn in fs:
                try: size+=os.path.getsize(os.path.join(root,fn)); nf+=1
                except: pass
        shutil.rmtree(p, ignore_errors=True); nd+=1
print("媒体目录 %d 个 / %d 文件 / %.1f MB" % (nd,nf,size/1048576))
# 核验
print("库: 题 %d 卷 %d 可组卷 %d 空卷 %d 孤儿 %d" % (
 cur.execute("select count(*) from questions").fetchone()[0],
 cur.execute("select count(*) from resources").fetchone()[0],
 cur.execute("select count(*) from questions where pickable=1").fetchone()[0],
 cur.execute("select count(*) from resources where question_count=0").fetchone()[0],
 cur.execute("select count(*) from questions where resource_id not in (select id from resources)").fetchone()[0]))
print("残留 fp 孤儿:", cur.execute("select count(*) from question_fp where qid not in (select id from questions)").fetchone()[0])
print("媒体目录数:", len(os.listdir(med)))
con.close()
