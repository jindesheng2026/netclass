# -*- coding: utf-8 -*-
# D520-A 选项字段粘图扫描：options 含【IMG:】标记
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r"【IMG:[^】]*】")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    op=r["options"] or ""
    if IMG.search(op): hit.append(r)
print("在池 options 含 IMG:",len(hit))
# 题型分布
stat=collections.Counter(r["qtype"] for r in hit)
print("题型:",dict(stat))
# 选项解析：尝试 JSON 解析，看 IMG 在第几个选项
import json
def parse_opts(op):
    try:
        o=json.loads(op)
        return o if isinstance(o,list) else []
    except Exception:
        return []
img_only=0; text_mix=0; badjson=0
for r in hit:
    o=parse_opts(r["options"])
    if not o: badjson+=1; continue
    has_text=any(re.sub(r"【IMG:[^】]*】","",str(x)).strip() for x in o)
    if has_text: text_mix+=1
    else: img_only+=1
print("纯图选项:",img_only," 图文混排:",text_mix," 非JSON:",badjson)
random.seed(3)
print("\n-- 抽样 18 --")
for r in random.sample(hit,min(18,len(hit))):
    o=parse_opts(r["options"])
    print("\n#%d [%s] 答:[%s]"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:36])
    print("  选:",str(o)[:90] if o else (r["options"] or "")[:90])
con.close()
