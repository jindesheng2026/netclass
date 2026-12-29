# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
SHELL=qa._ANSWER_SHELL_LBL; PAIR=re.compile(r"[（(]\s*0*([0-9]+)\s*[）)]")
shell_empty=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_has_ans" and "空壳占位" in detail:
            an=r["answer"] or ""; nums=sorted(set(int(x) for x in PAIR.findall(an)))
            consec=nums==list(range(1,len(nums)+1))
            if consec and not (r["analysis"] or "").strip():
                shell_empty.append(r)
print("解析空+答案空壳:",len(shell_empty))
random.seed(53)
for r in random.sample(shell_empty,30):
    st=r["stem"] or ""; opts=r["options"] or ""
    print("#%d [%s/%s] 干长%d 选项长%d 图%d | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),len(st),len(opts),st.count("【IMG:"),st.replace("\n"," ")[:38]))
con.close()
