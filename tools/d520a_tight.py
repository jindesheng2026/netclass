# -*- coding: utf-8 -*-
# D520-A 收紧：选项 IMG 分档
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=qa.IMG_RE
CJK=re.compile(r'[一-鿿]')
# 补充栏目残文（既有 _OPT_RESID_D 之外）
TAIL=re.compile(r'巩固训练|课堂练习|专项训练|随堂练习|课后作业|变式训练|知识要点|要点梳理|例题讲解|基础过关|能力提升|拓展延伸|小组讨论|师生互动')
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()

def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []

pure=0; mix=0; split=[]; tail=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    texts=[str(x or "") for x in o]
    if not any(IMG.search(t) for t in texts): continue
    pure_opt=all(not IMG.sub("",t).strip() for t in texts)
    if pure_opt: pure+=1; continue
    mix+=1
    for i,t in enumerate(texts):
        for m in IMG.finditer(t):
            pre=t[:m.start()].rstrip(); post=t[m.end():].lstrip()
            # 打断词：图两侧紧邻中文汉字
            if pre and post and CJK.search(pre[-1:]) and CJK.search(post[:1]):
                split.append((r,i,t)); break
        body=IMG.sub("",t).strip()
        if body and TAIL.search(body):
            tail.append((r,i,t)); break

print("纯图选项(合法):",pure," 图文混排:",mix)
print("图打断中文词 嫌疑:",len(split))
print("选项尾栏目残文:",len(tail))

def show(tag,lst,n=15):
    print("\n==== %s 抽样 %d ===="%(tag,min(n,len(lst))))
    random.seed(7)
    for r,i,t in random.sample(lst,min(n,len(lst))):
        print("\n#%d 选%d 答:[%s]"%(r["id"],i,qa._nz(r["answer"])[:8]))
        print("  干:",(r["stem"] or "").replace("\n"," ")[:34])
        print("  选:",t[:80])
show("打断词",split)
show("尾残文",tail)
con.close()
