# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable,has_answer FROM questions""").fetchall()
xk=[]; zxxk=[]; laiyuan=[]
for qid,rid,seq,qt,stem,opts,ans,ana,pk,ha in rows:
    for fld,txt in [("stem",stem),("options",opts),("answer",ans),("analysis",ana)]:
        if not txt: continue
        if "学科网" in txt or "学|科|网" in txt or "学+科+网" in txt:
            xk.append((fld,qid,rid,seq,qt,pk,ha,txt[max(0,txt.find("学科网")-25):txt.find("学科网")+25].replace("\n"," "))); break
        if re.search(r"ZXXK|zxxk|Z\*xx\*k|Z\|X\|X\|K|Z\+X\+X\+K",txt,re.I):
            zxxk.append((fld,qid,rid,seq,qt,pk,ha,txt[:120].replace("\n"," "))); break
        elif "来源" in txt:
            laiyuan.append((fld,qid,rid,seq,qt,pk,ha,txt[:120].replace("\n"," "))); break
print("学科网行内词:",len(xk)," ZXXK导流:",len(zxxk)," 纯来源:",len(laiyuan))
print("\n== 学科网 7 条")
for e in xk: print(" ",e[0],"#",e[1],e[3],e[4],"pk",e[5],"|",e[7])
c.close()
