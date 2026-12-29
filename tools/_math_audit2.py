# -*- coding: utf-8 -*-
"""数学题文本体检 v2：强判据逐题过筛，命中题标记 txt_bad 并移出组卷池"""
import sqlite3, json, re, time, sys, csv
sys.stdout.reconfigure(encoding="utf-8")
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row

cols=[r[1] for r in con.execute("pragma table_info(questions)")]
if "txt_bad" not in cols:
    con.execute("alter table questions add column txt_bad integer default 0")
if "txt_reason" not in cols:
    con.execute("alter table questions add column txt_reason text")
con.commit(); print("列已就绪")

RE_OP = re.compile(r'([+\-×÷])\s*(=|$|[，。；)）])|(^|[（(，,；;])\s*([+\-×÷=])\s*(?=[=+\-×÷]|$)')
BLEED = ("【思路", "【分析", "【解答", "考点：", "分析：", "解答：", "故选", "思路点拨", "点睛")

t0=time.time(); n=0; hits=[]
for r in con.execute("""select q.id,q.qtype,q.stem,q.options,q.pickable
        from questions q join resources r on q.resource_id=r.id where r.subject='数学'"""):
    n+=1
    stem=r["stem"] or ""
    try: opts=json.loads(r["options"]) if r["options"] else []
    except Exception: opts=[]
    opts=[str(x) for x in opts if isinstance(x,str)]
    optstr=" ".join(opts)
    fl=[]
    if ("根式" in stem or "根号" in stem) and "√" not in stem and "√" not in optstr: fl.append("根式无根号")
    if RE_OP.search(stem) or RE_OP.search(optstr): fl.append("运算符缺项")
    if r["qtype"]=="choice":
        if len(opts)<4: fl.append("选项不足4个")
        elif len(opts)>5: fl.append("选项多于5个")
        if any(len(o)>80 for o in opts) or any(b in optstr for b in BLEED): fl.append("选项粘连解析")
    if fl: hits.append((r["id"], "|".join(sorted(set(fl))), r["pickable"]))
print("数学题 %d，命中 %d，%.0fs" % (n, len(hits), time.time()-t0))
from collections import Counter
c=Counter()
for _,f,_p in hits:
    for x in f.split("|"): c[x]+=1
for k,v in c.most_common(): print("  %s: %d" % (k,v))

# 备份原 pickable 后落库
with open(r"E:\jin\netclass\data\backup\_txtbad_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","flags","old_pickable"]); w.writerows(hits)
con.executemany("update questions set txt_bad=1, txt_reason=?, pickable=0 where id=?", [(f,i) for i,f,_p in hits])
con.commit()
print("已标记并移出池:", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
print("数学可组卷:", con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
   where r.subject='数学' and q.pickable=1""").fetchone()[0])
print("全库可组卷:", con.execute("select count(*) from questions where pickable=1").fetchone()[0])
