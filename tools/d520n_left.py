# -*- coding: utf-8 -*-
import sqlite3, os, re, json, csv
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
flagged={int(r["qid"]) for r in csv.DictReader(open(os.path.join(ROOT,"data","export","d520n_shell.csv"),encoding="utf-8-sig"))}
for reason in ("整段是教辅注记","题干为答案段","配图文件缺失"):
    sub=[r for r in con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>''") if reason in (r["cond_reason"] or "")]
    nf=[r for r in sub if r["id"] not in flagged]
    print("\n[%s] 共%d 未挂标%d"%(reason,len(sub),len(nf)))
    for r in nf[:12]:
        ae="答案空" if not (r["answer"] or "").strip() else "答案有"
        xae="解析空" if not (r["analysis"] or "").strip() else "析有"
        try: opts=json.loads(r["options"] or "[]")
        except: opts=[]
        print("  #%d [%s] %s/%s 选%d | %s"%(r["id"],r["qtype"],ae,xae,len(opts),(r["stem"] or "").replace("\n"," ")[:36]))
con.close()
