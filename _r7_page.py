# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0, r"E:\jin\netclass")
import db
APPLY="--apply" in sys.argv
PAGE = re.compile(r"（(学生版|解析版)）")
rows = db.qall("select id,resource_id,stem from questions where pickable=1")
plan=[]
for r in rows:
    t=(r["stem"] or "").rstrip()
    if len(t)<12: continue
    m=PAGE.search(t)
    if not m or m.end() < len(t)-2: continue   # 必须落在结尾
    # 向前吃掉卷名：到上一个换行/句末标点为止，最多 40 字
    start=max(0, m.start()-40)
    seg=t[start:m.start()]
    cut=None
    for ch in ("\n","。","．","；","）",")"):
        k=seg.rfind(ch)
        if k>=0: cut=start+k+1
    if cut is None: cut=start
    new=t[:cut].rstrip()
    # 再清掉孤立「页」和尾部空白
    new=re.sub(r"\s*页\s*$","",new).rstrip()
    if len(new)<12 or len(t)-len(new)>60: continue
    if "【IMG:" in new[-30:] and new.count("【IMG:")<1: continue
    plan.append((r["id"],r["resource_id"],t[-40:],new[-40:]))
print("可截断 %d 题"%len(plan))
for p in plan[:6]: print("  #%d  …%s  →  …%s"%(p[0],p[2],p[3]))
if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _f7_bak")
        conn.execute("create table _f7_bak as select id,stem from questions where id in (%s)"%",".join(str(p[0]) for p in plan))
        n=0
        for qid,rid,_,_ in plan:
            r=db.q1("select stem from questions where id=?",(qid,))
            t=(r["stem"] or "").rstrip(); m=PAGE.search(t)
            if not m: continue
            start=max(0,m.start()-40); seg=t[start:m.start()]; cut=None
            for ch in ("\n","。","．","；","）",")"):
                k=seg.rfind(ch)
                if k>=0: cut=start+k+1
            if cut is None: cut=start
            new=re.sub(r"\s*页\s*$","",t[:cut].rstrip()).rstrip()
            if len(new)<12: continue
            conn.execute("UPDATE questions SET stem=? WHERE id=?",(new,qid)); n+=1
        conn.commit(); print("已截断 %d 题，备份 _f7_bak"%n)
        with open(r"E:\jin\netclass\data\export\题干页眉页脚_截断_20261214.csv","w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(["题号","卷ID","截掉的尾部","截后尾部"])
            for p in plan: w.writerow(p)
        print("清单已出")
