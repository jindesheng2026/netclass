# -*- coding: utf-8 -*-
import sqlite3, os, re, json, shutil, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
def one(s,*a): return con.execute(s,a).fetchone()[0]
print("题:", one("select count(*) from questions"), "卷:", one("select count(*) from resources"),
      "可组卷:", one("select count(*) from questions where pickable=1"))
print("盘 E: 剩余 %.1f GB" % (shutil.disk_usage("E:\\").free/1073741824))
med=r"E:\jin\netclass\data\media"
dirs=set(e.name for e in os.scandir(med) if e.is_dir())
ids=set(str(r[0]) for r in con.execute("select id from resources"))
print("媒体目录:", len(dirs), "孤儿:", len(dirs-ids), "缺目录:", len(ids-dirs))
# 抽样查坏图引用
IMG=re.compile(r'【IMG:([^】]+)】')
miss=0; tot=0; bad=[]
for r in con.execute("select id,resource_id,stem from questions where pickable=1 and instr(stem,'【IMG:')>0 limit 30000"):
    for m in IMG.finditer(r["stem"]):
        tot+=1
        p=os.path.join(med, m.group(1).replace("/", os.sep))
        if not os.path.exists(p):
            miss+=1
            if len(bad)<5: bad.append((r["id"], m.group(1)))
print("抽样 3 万题：图片引用 %d 处，缺失 %d 处" % (tot, miss), bad)
# 上海卷 737012 现状
rows=con.execute("select id,seq,stem,options from questions where resource_id=737012 order by seq").fetchall()
print("737012 卷剩 %d 题" % len(rows))
susp=0
for r in rows:
    st=r["stem"] or ""
    if re.search(r'[+\-]?\s*=\s*[+\-]?\s*[\s，。]|根式', st) or (r["options"] and len(json.loads(r["options"]))!=4 and len(json.loads(r["options"]))>0):
        susp+=1
print("其中疑似公式残缺:", susp)
# 其他学科体检情况
for r in con.execute("""select r.subject, count(*) n, sum(q.pickable) p from questions q join resources r
     on q.resource_id=r.id group by r.subject order by n desc"""):
    print("  %-4s 总 %6d 池 %6d" % (r[0], r[1], r[2]))
