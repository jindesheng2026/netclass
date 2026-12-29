# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
APPLY="--apply" in sys.argv
PAGE = re.compile(r"（(学生版|解析版)）")
STOP = "\n。．；：）)】]"
def cut_tail(t):
    m=PAGE.search(t)
    if not m: return None
    start=max(0, m.start()-44)
    seg=t[start:m.start()]
    ks=[seg.rfind(ch) for ch in STOP]
    k=max(ks) if ks else -1
    body=t[start+k+1:m.start()]        # 卷名候选
    if len(body)>34: return None       # 卷名太长，不敢切
    if re.search(r"[（(]", body): return None   # 卷名里带括号，可能切到题干
    new=(t[:start+k+1]+t[m.end():]).rstrip()
    new=re.sub(r"\s*页\s*$","",new).rstrip()
    return new if len(new)>12 else None
rows=db.qall("select id,resource_id,stem from questions where pickable=1")
plan=[]
for r in rows:
    t=(r["stem"] or "").rstrip()
    if len(t)<14: continue
    m=PAGE.search(t)
    if not m or m.end()<len(t)-2: continue
    n=cut_tail(t)
    if n: plan.append((r["id"],r["resource_id"],t[-44:],n[-44:]))
print("可截断 %d 题"%len(plan))
for p in plan[:8]: print("  #%d\n     …%s\n     →…%s"%(p[0],p[2].replace("\n","⏎"),p[3].replace("\n","⏎")))
if APPLY and plan:
    import csv
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        ids=",".join(str(p[0]) for p in plan)
        conn.execute("drop table if exists _f7_bak")
        conn.execute("create table _f7_bak as select id,stem from questions where id in (%s)"%ids)
        n=0
        for qid,rid,_,_ in plan:
            t=db.q1("select stem from questions where id=?",(qid,))["stem"].rstrip()
            nn=cut_tail(t)
            if nn: conn.execute("UPDATE questions SET stem=? WHERE id=?",(nn,qid)); n+=1
        conn.commit(); print("已截断 %d 题，备份 _f7_bak"%n)
        f=open(r"E:\jin\netclass\data\export\题干页脚截断_20261214.csv","w",newline="",encoding="utf-8-sig")
        w=csv.writer(f); w.writerow(["题号","卷ID","原尾部","截后尾部"])
        for p in plan: w.writerow(p)
        f.close(); print("清单已出")
else: print("dry")
