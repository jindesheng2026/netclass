# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
HEAD=re.compile(r"^\s*[一二三四五六七八九十]+[、.．]\s*(选择题|填空题|解答题|计算题|证明题|多选题|判断题|实验题|阅读题)")
SCORING=re.compile(r"本部分共|每小题|共\s*[0-9]+\s*分|答题卡|只有一个|四个选项|将正确")
QPROBE=re.compile(r"已知|如图|若|下列|下列各|计算|化简|解方程|填空|求|设|比较|判断|证明|看图|材料|阅读|诗句|下列说法")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    st=r["stem"] or ""
    if HEAD.search(st) and SCORING.search(st):
        opt=(r["options"] or "").strip()
        has_probe=bool(QPROBE.search(st[len(re.match(HEAD,st).group(0)):])) if HEAD.search(st) else False
        hit.append((r,len(opt),has_probe))
print("大题引导行命中:",len(hit))
noprobe=[x for x in hit if not x[2]]
print("无具体题面 probe:",len(noprobe)," 带 probe:",len(hit)-len(noprobe))
random.seed(101)
for r,ol,hp in random.sample(noprobe,min(25,len(noprobe))):
    print("  #%d [%s/%s] 选项长%d | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),ol,(r["stem"] or "").replace("\n"," ")[:46]))
con.close()
