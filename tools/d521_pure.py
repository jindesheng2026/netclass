# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
subj=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); HAN=re.compile(u"[一-龥]"); WORD=re.compile(u"[A-Za-z]{3,}")
# 选项字母串：A 2. C / B 、C 等 后跟数字或序号
OPTSTR=re.compile(u"[A-D][．.、\s]?\d")
# 数字算式：出现两个及以上阿拉伯数字，或 运算符 数字
NUM=re.compile(u"\d")
STRIP=re.compile(u"[\\s_＿．。；,、/：:（）()【】\\-—=＋+×÷°%²³√|0-9A-Za-z.·]")
pure=[]; ansstem=[]; legit=[]
for r in rows:
    s=r["stem"] or ""
    if IMG.search(s) or HAN.search(s) or WORD.search(s): continue
    rest=STRIP.sub("",s)
    if rest: continue
    n_num=len(NUM.findall(s))
    has_opt=bool(OPTSTR.search(s))
    if has_opt or n_num>=2:
        ansstem.append(r); continue
    if n_num==1:
        legit.append(r); continue
    pure.append(r)
print("纯残片(无数字无选项串)",len(pure))
print("  题型",dict(collections.Counter(x["qtype"] for x in pure)))
for x in pure:
    print("  #%d [%s|%s] ans=%s | [%s]"%(x["id"],x["qtype"],subj.get(x["resource_id"],"?"),"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "")[:40]))
print("\n答案串题干(选项字母/多数字)子集",len(ansstem)," 单数字合法算式",len(legit))
con.close()
