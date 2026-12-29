# -*- coding: utf-8 -*-
import sqlite3, sys, re, csv, datetime
sys.path.insert(0, r"E:\jin\netclass")
DB=r"E:\jin\netclass\data\app.db"
OUT=r"E:\jin\netclass\data\export\_r93_同类候选_20261216.csv"
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row

PAT={
 "大括号残文": re.compile(r"[íìîï]"),
 "运算符乱码Ä": re.compile(r"Ä"),
 "题干缺被求数": re.compile(r"[＝=]\s*−\s*时|[＝=]\s*-\s*时"),
 "答案孤立残文": re.compile(r"[0-9]\.[0-9]?[a-z]n?\s*$"),
}
FOOTER=["同步练习","解析版）","学生版）","微信公众号","资料库请加微信","过关测）"]
def hit_footer(t): return any(k in t for k in FOOTER)
rows=c.execute("select id,resource_id rid,seq,qtype,stem,options,answer,analysis from questions").fetchall()
out=[]
for r in rows:
    blob={"stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "","analysis":r["analysis"] or ""}
    for reason,pat in PAT.items():
        for f,txt in blob.items():
            if pat.search(txt):
                snip=txt.replace("\n"," | ")[:80]
                out.append((r["id"],r["rid"],r["seq"],r["qtype"],f,reason,snip))
                break
    for f,txt in blob.items():
        if hit_footer(txt):
            out.append((r["id"],r["rid"],r["seq"],r["qtype"],f,"页脚混入",txt.replace("\n"," | ")[:80]))
            break
with open(OUT,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp)
    w.writerow(["id","rid","seq","qtype","field","reason","snippet"])
    w.writerows(out)

import collections
cnt=collections.Counter(x[5] for x in out)
byq=collections.Counter(x[0] for x in out)
print("候选行:",len(out),"涉及题:",len(byq))
for k,v in cnt.items(): print(" ",k,v)
