# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
cand=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,q.images,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1
    stem=r['stem'] or ""
    if ("升幂" not in stem and "降幂" not in stem): continue
    # 公式残缺判据：题干缺字母 x/y/a/b（多项式主元），或残留裸数字与负号碎片
    has_var=bool(re.search(r'[xyab]\^?[0-9²³]?',stem))
    frag=bool(re.search(r'[−-]\s*[0-9]',stem)) and not has_var
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    if frag or (not has_var and len(re.sub(r'[升幂降排列多项式按的为．。，、()（）\s]','',stem))<6):
        cand.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],"在池":int(inpool),
          "题干":stem.replace("\n"," ")[:40],"挂图":r['images'][:30],"卷名":(r['name'] or "")[:26]})
print("扫描",n,"排列题候选",len(cand),"在池",sum(x['在池'] for x in cand))
with open(r"data\export\多项式排列公式残缺候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    if cand:
        w=csv.DictWriter(f,fieldnames=list(cand[0].keys())); w.writeheader(); w.writerows(cand)
    else:
        f.write("题id,卷id,题号,题型,在池,题干,挂图,卷名\n")
c.close()
