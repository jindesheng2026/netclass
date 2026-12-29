# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,options,answer,stem FROM questions WHERE pickable=1").fetchall()
bad_json=[]; ans_oor=[]; empty_opt=0; noopt_choice=0
for r in rows:
    if r["qtype"] in ("choice","multi"):
        o=r["options"]
        if not o or o.strip() in ("[]",""):
            noopt_choice+=1; continue
        try:
            v=json.loads(o)
            if not isinstance(v,list) or len(v)<2: bad_json.append((r["id"],"选项非列表/过短",o[:30]))
        except Exception:
            bad_json.append((r["id"],"JSON解析失败",o[:30])); continue
        # 答案字母越界
        if r["answer"]:
            letters=re.sub(u"[^A-D]","",r["answer"] or "")
            n=len(v)
            if letters and not set(letters)<=set(chr(65+k) for k in range(n)):
                ans_oor.append((r["id"],r["answer"],n,(r["stem"] or "")[:24]))
print("choice/multi 无选项",noopt_choice)
print("options JSON 坏",len(bad_json))
for x in bad_json[:10]: print("  ",x)
print("答案字母越界",len(ans_oor))
for x in ans_oor[:10]: print("  #%d 答:%s 选项%d | %s"%(x[0],x[1],x[2],x[3]))
con.close()
