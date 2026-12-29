# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
GRP=re.compile(r'(练习\s*[一二三四五六七八九十\d]|巩固训练|能力提升|知识点\s*[一二三四五六七八九十\d]|题型\s*[一二三四五六七八九十\d]|例题[：:]?|变式训练|变式题|拓展提升|课后练习|基础过关|强化训练|专题训练|同步练习)')
rows=con.execute("SELECT id,resource_id,seq,analysis,stem,answer FROM questions WHERE pickable=1").fetchall()
hard=[]; leaf=[]
for r in rows:
    an=nz(r["analysis"])
    if len(an)<50: continue
    hits=[m.start() for m in GRP.finditer(an)]
    if not hits: continue
    last=max(hits)
    if last<=len(an)*0.4: continue
    after=an[last:].strip()
    after_body=re.sub(r'[\s【】IMG:p\d+_\d+\.png一二三四五六七八九十\d题型练习巩固能力提升知识点例题变式拓展课后基础强化专题同步]','',after)
    if len(after_body)>=50:
        hard.append((r["id"],r["resource_id"],len(an),len(after_body),nz(r["stem"])[:28].replace("\n"," ")))
    else:
        leaf.append((r["id"],r["resource_id"],len(an),after[:40].replace("\n"," ")))
print("强坏(标题后带≥50字正文):",len(hard),"  残片(仅标题/题号):",len(leaf))
random.seed(11)
print("\n-- 强坏随机抽样 14 --")
for x in random.sample(hard,min(14,len(hard))):
    r=con.execute("SELECT analysis FROM questions WHERE id=?",(x[0],)).fetchone()
    print("  #%d after=%d :: %s"%(x[0],x[3],nz(r["analysis"])[-120:].replace("\n"," ")))
con.close()
