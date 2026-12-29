# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
subj=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); HAN=re.compile(u"[一-龥]"); WORD=re.compile(u"[A-Za-z]{3,}")
OPTSTR=re.compile(u"[A-D][．.、\s]?\d"); NUM=re.compile(u"\d")
# 允许残片字符：下划线/横线/括号/√/×/=/./,/；/：/空格/连线/点号
ALLOW=re.compile(u"[\\s_＿．。；;、/：:（）()【】\\-—=＋+×÷°%²³√|.]")
pure=[]
for r in rows:
    s=r["stem"] or ""
    if IMG.search(s) or HAN.search(s) or WORD.search(s): continue
    if OPTSTR.search(s) or NUM.search(s): continue
    rest=ALLOW.sub("",s)
    if rest: continue
    pure.append(r)
print("最纯空壳(剥净后无任何字符) ",len(pure))
print("题型",dict(collections.Counter(x["qtype"] for x in pure)))
for x in pure:
    print("  #%d [%s|%s] ans=%s ana=%s | [%s]"%(x["id"],x["qtype"],subj.get(x["resource_id"],"?"),"有" if (x["answer"] or "").strip() else "空","有" if (x["analysis"] or "").strip() else "空",(x["stem"] or "")[:40]))
con.close()
