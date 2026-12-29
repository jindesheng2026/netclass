# -*- coding: utf-8 -*-
# D520-A 549 子集残留子类量化
import sqlite3, os, sys, re, json, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=qa.IMG_RE
TAIL=re.compile(r'巩固训练|课堂练习|专项训练|随堂练习|课后作业|变式训练|知识要点|要点梳理|例题讲解|基础过关|能力提升练?|拓展延伸|题组[一二三四五六七八九十\d]|题型[一二三四五六七八九十\d]|例题')
EMOJI=re.compile(r'[👉➡️✅❌⭐️🔑📌💡🔍🗒️📝️➜➡]')
CJK=re.compile(r'[一-鿿]')
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
def resid(s): return bool(qa._OPT_RESID_B.search(s) or qa._OPT_RESID_D.search(s))
cats={"干净":0,"emoji尾":0,"页尾":0,"主体塌陷":0,"尾图":0}
clean=[]; hit_total=0
for r in rows:
    o=opts(r["options"])
    if not o: continue
    ans=qa._nz(r["answer"])
    if not re.fullmatch(r'[A-D]{1,4}',ans): continue
    bad=False; clean_opt=True; touched=False; new_o=list(o)
    for i,t in enumerate(o):
        t=str(t or "")
        if not TAIL.search(t): continue
        touched=True
        body=IMG.sub("",t); m=TAIL.search(body)
        pre=body[:m.start()].strip()
        if len(pre)<2 or TAIL.search(pre) or resid(pre): bad=True; break
        mw=TAIL.search(t); new=t[:mw.start()].rstrip(); nb=IMG.sub("",new).strip()
        if not nb: bad=True; break
        if EMOJI.search(nb): cats["emoji尾"]+=1; clean_opt=False
        elif re.search(r'页$',nb): cats["页尾"]+=1; clean_opt=False
        elif len(CJK.findall(nb))<2 and not IMG.search(nb): cats["主体塌陷"]+=1; clean_opt=False
        elif IMG.search(new): cats["尾图"]+=1; clean_opt=False
        new_o[i]=new
    if not touched or bad: continue
    hit_total+=1
    if clean_opt: cats["干净"]+=1; clean.append((r,new_o))
print("命中题(有答案字母):",hit_total,cats)
random.seed(3)
for r,new_o in random.sample(clean,min(15,len(clean))):
    print("\n#%d 答:[%s] 干:%s"%(r["id"],qa._nz(r["answer"]),(r["stem"] or "").replace("\n"," ")[:26]))
    print("  ",json.dumps(new_o,ensure_ascii=False)[:95])
con.close()
